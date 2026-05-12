from abc import ABC, abstractmethod
from typing import AsyncGenerator, Any
import anthropic
import time

from app.config import Settings
from app.tools.registry import get_tool_schemas
from app.api.models import AgentEvent, AgentStatus, ToolCall


class BaseAgent(ABC):
    """
    All Claude-backed agents inherit from this class.
    It owns the single anthropic.Anthropic client reference and enforces
    the tool-use loop pattern used across all specialist agents.
    """

    def __init__(self, settings: Settings, agent_name: str, tools: list[str]):
        self.settings = settings
        self.agent_name = agent_name
        self.tool_schemas = get_tool_schemas(tools)
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self._messages: list[dict[str, Any]] = []

    @property
    @abstractmethod
    def model(self) -> str:
        ...

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        ...

    async def _run_tool_loop(
        self, initial_messages: list[dict], max_iterations: int
    ) -> AsyncGenerator[AgentEvent, None]:
        """
        Core agentic loop: call Claude → execute tool_use blocks →
        append results → repeat until end_turn or task_complete.
        """
        from app.tools.executor import ToolExecutor
        executor = ToolExecutor()

        messages = list(initial_messages)
        iterations = 0

        while iterations < max_iterations:
            iterations += 1

            # Build system with cache_control for prompt caching
            system_with_cache = [
                {
                    "type": "text",
                    "text": self.system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ]

            response = self._client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_with_cache,
                tools=self.tool_schemas,
                messages=messages,
            )

            # Emit thinking/text deltas
            for block in response.content:
                if block.type == "text" and block.text:
                    yield AgentEvent(
                        event_type="token",
                        agent=self.agent_name,
                        status=AgentStatus.RESEARCHING,
                        content=block.text,
                    )

            if response.stop_reason == "end_turn":
                break

            if response.stop_reason != "tool_use":
                break

            # Execute all tool calls in this turn
            tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
            tool_results = []

            for block in tool_use_blocks:
                start = time.monotonic()

                yield AgentEvent(
                    event_type="tool_start",
                    agent=self.agent_name,
                    status=AgentStatus.RESEARCHING,
                    tool_call=ToolCall(tool_name=block.name, input=block.input),
                )

                result = await executor.execute(block.name, block.input)
                duration_ms = int((time.monotonic() - start) * 1000)

                yield AgentEvent(
                    event_type="tool_end",
                    agent=self.agent_name,
                    status=AgentStatus.RESEARCHING,
                    tool_call=ToolCall(
                        tool_name=block.name,
                        input=block.input,
                        output=result,
                        duration_ms=duration_ms,
                    ),
                )

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result),
                })

                # Stop if agent signalled completion
                if block.name == "task_complete":
                    return

            # Append assistant turn + tool results for next iteration
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

    @abstractmethod
    async def run(self, task: str, context: str = "") -> AsyncGenerator[AgentEvent, None]:
        ...
