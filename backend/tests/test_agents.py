import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.api.models import AgentStatus


class TestBaseAgentToolLoop:
    """Tests the tool-use loop logic without hitting the real Claude API."""

    @pytest.mark.asyncio
    async def test_loop_terminates_on_end_turn(self):
        """Agent stops cleanly when Claude returns end_turn."""
        from app.agents.researcher import ResearcherAgent
        from app.config import Settings

        settings = Settings(anthropic_api_key="sk-test")
        mock_vs = MagicMock()
        agent = ResearcherAgent(settings=settings, vectorstore=mock_vs)

        # Simulate a Claude response with stop_reason=end_turn
        mock_block = MagicMock()
        mock_block.type = "text"
        mock_block.text = "Research complete."

        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        mock_response.content = [mock_block]

        with patch.object(agent._client.messages, "create", return_value=mock_response):
            events = []
            async for event in agent.run("What is LLM fine-tuning?"):
                events.append(event)

        assert any(e.event_type == "status" for e in events)
        token_events = [e for e in events if e.event_type == "token"]
        assert any("Research complete" in (e.content or "") for e in token_events)

    @pytest.mark.asyncio
    async def test_loop_executes_tool_and_continues(self):
        """Agent executes a tool call and loops back to Claude."""
        from app.agents.researcher import ResearcherAgent
        from app.config import Settings

        settings = Settings(anthropic_api_key="sk-test")
        mock_vs = MagicMock()
        agent = ResearcherAgent(settings=settings, vectorstore=mock_vs)

        tool_block = MagicMock()
        tool_block.type = "tool_use"
        tool_block.name = "task_complete"
        tool_block.id = "tu_001"
        tool_block.input = {"result": "Found info.", "confidence": "high"}

        first_response = MagicMock()
        first_response.stop_reason = "tool_use"
        first_response.content = [tool_block]

        with patch.object(agent._client.messages, "create", return_value=first_response):
            events = []
            async for event in agent.run("Research test query"):
                events.append(event)

        tool_end_events = [e for e in events if e.event_type == "tool_end"]
        assert len(tool_end_events) == 1
        assert tool_end_events[0].tool_call.tool_name == "task_complete"
