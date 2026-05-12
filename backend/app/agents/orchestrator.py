import asyncio
import json
from pathlib import Path
from typing import AsyncGenerator, Any

import anthropic

from app.agents.base import BaseAgent
from app.agents.researcher import ResearcherAgent
from app.agents.analyst import AnalystAgent
from app.api.models import AgentEvent, AgentStatus
from app.config import Settings
from app.rag.vectorstore import VectorStore
from app.memory.session import SessionMemory


_SYSTEM_PROMPT = (Path(__file__).parent.parent.parent.parent / ".claude" / "agents" / "orchestrator.md").read_text()

PLANNING_TOOLS = [
    {
        "name": "create_research_plan",
        "description": "Decompose the user query into parallel subtasks for specialist agents.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tasks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "agent": {"type": "string", "enum": ["researcher", "analyst"]},
                            "query": {"type": "string"},
                            "context": {"type": "string"},
                        },
                        "required": ["id", "agent", "query", "context"],
                    },
                },
                "synthesis_instructions": {"type": "string"},
            },
            "required": ["tasks", "synthesis_instructions"],
        },
    }
]


class OrchestratorAgent:
    def __init__(self, settings: Settings, vectorstore: VectorStore, session_id: str):
        self.settings = settings
        self.vectorstore = vectorstore
        self.session_id = session_id
        self.memory = SessionMemory(
            redis_url=settings.redis_url, session_id=session_id
        )
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    async def run(self, query: str, use_rag: bool = True) -> AsyncGenerator[dict, None]:
        yield {"type": "status", "data": {"agent": "orchestrator", "status": AgentStatus.PLANNING, "message": "Decomposing research query..."}}

        # Step 1: create research plan
        plan = await self._create_plan(query)
        yield {"type": "plan", "data": {"tasks": plan["tasks"]}}

        # Step 2: run specialist agents (researcher tasks first, then analyst)
        researcher_tasks = [t for t in plan["tasks"] if t["agent"] == "researcher"]
        analyst_tasks = [t for t in plan["tasks"] if t["agent"] == "analyst"]

        results: dict[str, Any] = {}

        # Researcher tasks can run in parallel
        if researcher_tasks:
            yield {"type": "status", "data": {"agent": "orchestrator", "status": AgentStatus.RESEARCHING, "message": f"Running {len(researcher_tasks)} research task(s) in parallel..."}}

            async def run_researcher(task):
                agent = ResearcherAgent(self.settings, self.vectorstore)
                events = []
                result_text = ""
                async for event in agent.run(task["query"], context=task.get("context", "")):
                    events.append(event)
                    if event.event_type == "token":
                        result_text += event.content or ""
                results[task["id"]] = result_text
                return events

            all_events_lists = await asyncio.gather(*[run_researcher(t) for t in researcher_tasks])
            for events_list in all_events_lists:
                for event in events_list:
                    yield {"type": "agent_event", "data": event.model_dump()}

        # Analyst tasks run after researcher tasks complete (they consume researcher output)
        if analyst_tasks:
            yield {"type": "status", "data": {"agent": "orchestrator", "status": AgentStatus.ANALYZING, "message": "Running analysis..."}}

            research_context = "\n\n".join(
                f"### Research Result [{tid}]\n{text}"
                for tid, text in results.items()
            )

            for task in analyst_tasks:
                agent = AnalystAgent(self.settings)
                async for event in agent.run(task["query"], context=research_context):
                    yield {"type": "agent_event", "data": event.model_dump()}
                    if event.event_type == "token":
                        results[task["id"]] = results.get(task["id"], "") + (event.content or "")

        # Step 3: synthesize final report
        yield {"type": "status", "data": {"agent": "orchestrator", "status": AgentStatus.SYNTHESIZING, "message": "Synthesizing final report..."}}

        combined = "\n\n".join(
            f"## Subtask: {tid}\n{text}" for tid, text in results.items()
        )
        synthesis_prompt = (
            f"{plan['synthesis_instructions']}\n\n"
            f"Here are the results from all sub-agents:\n\n{combined}\n\n"
            f"Write a comprehensive, well-structured research report answering: {query}"
        )

        final_report = ""
        with self._client.messages.stream(
            model=self.settings.claude_orchestrator_model,
            max_tokens=4096,
            system=[{"type": "text", "text": _SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": synthesis_prompt}],
        ) as stream:
            for text in stream.text_stream:
                final_report += text
                yield {"type": "report_token", "data": {"text": text}}

        await self.memory.append_turn(query, final_report)

        yield {
            "type": "complete",
            "data": {
                "agent": "orchestrator",
                "status": AgentStatus.COMPLETE,
                "report": final_report,
            },
        }

    async def _create_plan(self, query: str) -> dict:
        response = self._client.messages.create(
            model=self.settings.claude_orchestrator_model,
            max_tokens=1024,
            system=[{"type": "text", "text": _SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
            tools=PLANNING_TOOLS,
            tool_choice={"type": "any"},
            messages=[{"role": "user", "content": f"Create a research plan for: {query}"}],
        )

        for block in response.content:
            if block.type == "tool_use" and block.name == "create_research_plan":
                return block.input

        # Fallback: single researcher task
        return {
            "tasks": [{"id": "task_1", "agent": "researcher", "query": query, "context": ""}],
            "synthesis_instructions": "Summarize the research findings.",
        }
