from pathlib import Path
from typing import AsyncGenerator

from app.agents.base import BaseAgent
from app.api.models import AgentEvent, AgentStatus
from app.config import Settings


_SYSTEM_PROMPT = (Path(__file__).parent.parent.parent.parent / ".claude" / "agents" / "analyst.md").read_text()

ANALYST_TOOLS = ["run_python", "rag_retrieve", "fetch_url", "task_complete"]


class AnalystAgent(BaseAgent):
    def __init__(self, settings: Settings):
        super().__init__(settings, agent_name="analyst", tools=ANALYST_TOOLS)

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
            status=AgentStatus.ANALYZING,
            content=f"Starting analysis: {task[:80]}...",
        )

        user_message = task
        if context:
            user_message = (
                f"You have the following research results to work with:\n\n"
                f"{context}\n\n"
                f"Your analysis task: {task}"
            )

        initial_messages = [{"role": "user", "content": user_message}]

        async for event in self._run_tool_loop(
            initial_messages=initial_messages,
            max_iterations=self.settings.max_tool_iterations,
        ):
            yield event
