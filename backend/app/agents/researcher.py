from pathlib import Path
from typing import AsyncGenerator

from app.agents.base import BaseAgent
from app.api.models import AgentEvent, AgentStatus
from app.config import Settings
from app.rag.vectorstore import VectorStore


_SYSTEM_PROMPT = (Path(__file__).parent.parent.parent.parent / ".claude" / "agents" / "researcher.md").read_text()

RESEARCHER_TOOLS = ["web_search", "fetch_url", "arxiv_search", "rag_retrieve", "task_complete"]


class ResearcherAgent(BaseAgent):
    def __init__(self, settings: Settings, vectorstore: VectorStore):
        super().__init__(settings, agent_name="researcher", tools=RESEARCHER_TOOLS)
        self.vectorstore = vectorstore

    @property
    def model(self) -> str:
        return self.settings.claude_specialist_model

    @property
    def system_prompt(self) -> str:
        return _SYSTEM_PROMPT

    async def run(self, task: str, context: str = "") -> AsyncGenerator[AgentEvent, None]:
        yield AgentEvent(
            event_type="status",
            agent=self.agent_name,
            status=AgentStatus.RESEARCHING,
            content=f"Starting research: {task[:80]}...",
        )

        user_message = task
        if context:
            user_message = f"Context: {context}\n\nTask: {task}"

        initial_messages = [{"role": "user", "content": user_message}]

        async for event in self._run_tool_loop(
            initial_messages=initial_messages,
            max_iterations=self.settings.max_tool_iterations,
        ):
            yield event
