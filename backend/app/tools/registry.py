"""
Single source of truth for all Claude tool schemas.
Add a new entry here, then implement the tool in its own module.
"""

_TOOL_SCHEMAS: dict[str, dict] = {
    "web_search": {
        "name": "web_search",
        "description": "Search the web for current information on a topic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"},
                "max_results": {"type": "integer", "default": 5, "description": "Max results to return"},
            },
            "required": ["query"],
        },
    },
    "fetch_url": {
        "name": "fetch_url",
        "description": "Fetch and extract clean readable text from a URL.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "The URL to fetch"},
                "max_chars": {"type": "integer", "default": 8000, "description": "Max characters to return"},
            },
            "required": ["url"],
        },
    },
    "run_python": {
        "name": "run_python",
        "description": "Execute Python code in a sandboxed environment. numpy, pandas, and matplotlib are available.",
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python code to execute"},
                "timeout": {"type": "integer", "default": 30, "description": "Timeout in seconds"},
            },
            "required": ["code"],
        },
    },
    "arxiv_search": {
        "name": "arxiv_search",
        "description": "Search arXiv for academic papers on a topic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query for papers"},
                "max_papers": {"type": "integer", "default": 5, "description": "Max papers to return"},
                "category": {"type": "string", "description": "arXiv category filter, e.g. cs.AI, stat.ML"},
            },
            "required": ["query"],
        },
    },
    "rag_retrieve": {
        "name": "rag_retrieve",
        "description": "Query the internal knowledge base for relevant context.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Retrieval query"},
                "collection": {"type": "string", "default": "default", "description": "ChromaDB collection name"},
                "n_results": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    "task_complete": {
        "name": "task_complete",
        "description": "Signal that the current task is complete and return structured results.",
        "input_schema": {
            "type": "object",
            "properties": {
                "result": {"type": "string", "description": "Comprehensive markdown summary of findings"},
                "sources": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "url": {"type": "string"},
                            "relevance": {"type": "string"},
                        },
                    },
                },
                "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
            },
            "required": ["result", "confidence"],
        },
    },
}


def get_tool_schemas(tool_names: list[str]) -> list[dict]:
    missing = [t for t in tool_names if t not in _TOOL_SCHEMAS]
    if missing:
        raise ValueError(f"Unknown tools requested: {missing}")
    return [_TOOL_SCHEMAS[name] for name in tool_names]
