# Nexus — Claude Code Project Context

## Project Overview

**Nexus** is a multi-agent research intelligence platform built on the Anthropic Claude API.
It demonstrates tool use, RAG (Retrieval Augmented Generation), and agentic orchestration in a production-ready architecture.

## Architecture

```
backend/app/
├── agents/        ← Multi-agent orchestration (orchestrator + specialists)
├── rag/           ← ChromaDB vector store + retrieval pipeline
├── tools/         ← Tool definitions registered with Claude API
├── memory/        ← Session memory + token-budget compression
└── api/           ← FastAPI routes + Pydantic models
```

## Development Commands

```bash
# Start backend (from /backend)
uvicorn app.main:app --reload --port 8000

# Start frontend (from /frontend)
npm run dev

# Run tests (from /backend)
pytest tests/ -v

# Seed RAG with sample documents
python scripts/seed_vectorstore.py

# Ingest custom documents
python scripts/ingest_docs.py --path ./my_docs/

# Full stack via Docker
docker-compose up --build
```

## Key Files

| File | Purpose |
|------|---------|
| `backend/app/agents/orchestrator.py` | Task decomposition, sub-agent delegation |
| `backend/app/agents/researcher.py` | Web search + document specialist |
| `backend/app/agents/analyst.py` | Code execution + synthesis specialist |
| `backend/app/rag/retriever.py` | Hybrid dense+sparse retrieval |
| `backend/app/tools/registry.py` | All Claude tool schemas in one place |
| `backend/app/memory/session.py` | Per-session sliding window memory |
| `frontend/src/components/ResearchPanel.tsx` | Main streaming UI component |

## Environment

Required in `.env`:
- `ANTHROPIC_API_KEY` — Claude API key
- `BRAVE_SEARCH_API_KEY` — Optional, for web search

## Claude API Usage

- **Models**: Orchestrator uses `claude-opus-4-5`, specialists use `claude-sonnet-4-5`
- **Features used**: Tool use, streaming, prompt caching (`cache_control: ephemeral`)
- **Tool loop**: Agents iterate tool calls until `stop_reason == "end_turn"` or `task_complete` tool is invoked

## Code Conventions

- Python: Black formatter, type hints everywhere, async/await throughout
- TypeScript: strict mode, no `any`, named exports
- All Claude API calls go through `backend/app/agents/base.py` — never call `client.messages.create` directly elsewhere
- Tool results are always validated against Pydantic models before being appended to messages

## Testing

- `pytest tests/` — unit + integration tests
- Mock Claude responses live in `tests/fixtures/claude_responses/`
- RAG tests use an in-memory ChromaDB instance (no disk writes)

## Common Tasks

**Add a new tool:**
1. Create `backend/app/tools/<tool_name>.py` implementing `async def execute(params) -> ToolResult`
2. Register schema in `backend/app/tools/registry.py`
3. Add to the tool list in the relevant agent (`researcher.py` or `analyst.py`)

**Add a new document collection to RAG:**
1. Drop files in `data/docs/<collection_name>/`
2. Run `python scripts/ingest_docs.py --collection <collection_name>`

**Adjust agent behavior:**
Edit system prompts in `.claude/agents/<agent_name>.md`
