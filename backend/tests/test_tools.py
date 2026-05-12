import pytest
from unittest.mock import AsyncMock, patch

from app.tools.code_executor import run_python
from app.tools.arxiv_tool import arxiv_search
from app.tools.registry import get_tool_schemas


class TestCodeExecutor:
    @pytest.mark.asyncio
    async def test_basic_execution(self):
        output = await run_python("print(2 + 2)")
        assert "4" in output

    @pytest.mark.asyncio
    async def test_exception_handled(self):
        output = await run_python("raise ValueError('test error')")
        assert "EXECUTION ERROR" in output or "ValueError" in output

    @pytest.mark.asyncio
    async def test_timeout(self):
        output = await run_python("import time; time.sleep(60)", timeout=1)
        assert "TIMEOUT" in output

    @pytest.mark.asyncio
    async def test_numpy_available(self):
        output = await run_python("import numpy as np; print(np.array([1,2,3]).sum())")
        assert "6" in output


class TestToolRegistry:
    def test_valid_tools_returned(self):
        schemas = get_tool_schemas(["web_search", "task_complete"])
        assert len(schemas) == 2
        assert all("name" in s and "input_schema" in s for s in schemas)

    def test_unknown_tool_raises(self):
        with pytest.raises(ValueError, match="Unknown tools"):
            get_tool_schemas(["nonexistent_tool"])

    def test_all_required_tools_exist(self):
        all_tools = ["web_search", "fetch_url", "run_python", "arxiv_search", "rag_retrieve", "task_complete"]
        schemas = get_tool_schemas(all_tools)
        assert len(schemas) == len(all_tools)


class TestArxivSearch:
    @pytest.mark.asyncio
    async def test_returns_list(self):
        with patch("httpx.AsyncClient") as mock_client:
            mock_resp = AsyncMock()
            mock_resp.text = SAMPLE_ARXIV_XML
            mock_resp.raise_for_status = lambda: None
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_resp)

            results = await arxiv_search("transformer attention", max_papers=2)
            # At minimum should not raise
            assert isinstance(results, list)


SAMPLE_ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2106.09685v1</id>
    <title>Sample Paper Title</title>
    <summary>This is a sample paper abstract for testing.</summary>
    <author><name>Test Author</name></author>
    <published>2021-06-17T00:00:00Z</published>
  </entry>
</feed>"""
