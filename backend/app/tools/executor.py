"""
Routes tool_use blocks from Claude to the correct implementation.
"""
from typing import Any


class ToolExecutor:
    async def execute(self, tool_name: str, params: dict[str, Any]) -> Any:
        match tool_name:
            case "web_search":
                from app.tools.web_search import web_search
                return await web_search(**params)
            case "fetch_url":
                from app.tools.document_reader import fetch_url
                return await fetch_url(**params)
            case "run_python":
                from app.tools.code_executor import run_python
                return await run_python(**params)
            case "arxiv_search":
                from app.tools.arxiv_tool import arxiv_search
                return await arxiv_search(**params)
            case "rag_retrieve":
                from app.tools.rag_tool import rag_retrieve
                return await rag_retrieve(**params)
            case "task_complete":
                return params  # orchestrator handles this signal
            case _:
                return f"[ERROR] Unknown tool: {tool_name}"
