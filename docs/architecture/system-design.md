# Nexus System Design

## Overview

Nexus is a multi-agent research platform. A single user query triggers a
pipeline that spans an orchestrator agent, parallel specialist agents, a RAG
retrieval layer, and a synthesis step — all streamed in real time to the UI.

## Component Responsibilities

### OrchestratorAgent
- Accepts raw user query
- Calls `create_research_plan` tool (Claude with tool_choice=any) to decompose into subtasks
- Fans out researcher and analyst tasks (researcher tasks run in parallel via asyncio.gather)
- Gathers all sub-agent results and calls Claude again for final synthesis
- Streams the synthesis via SSE

### ResearcherAgent
- Receives a focused subtask + context
- Runs the tool loop: web_search → fetch_url → arxiv_search → rag_retrieve → task_complete
- Loops until Claude returns stop_reason=end_turn or calls task_complete
- All tool schemas registered in tools/registry.py, execution in tools/executor.py

### AnalystAgent
- Receives research results as context
- Runs code via run_python tool for quantitative analysis
- Also has access to rag_retrieve and fetch_url for supplementary lookups

### RAG Pipeline
- **Ingestion**: documents chunked (512 tokens, 64 overlap) → embedded (all-MiniLM-L6-v2) → upserted to ChromaDB
- **Retrieval**: dense cosine similarity → BM25 keyword boost → top-k returned
- **Integration**: agents call rag_retrieve tool; results injected into agent messages

### Memory
- Per-session history stored in Redis (or in-process dict for dev)
- Sliding window: keep last 20 turns verbatim
- Compression: when history > 30 turns, Claude summarizes older turns (compressor.py)

## Data Flow

```
User → POST /api/research
  → OrchestratorAgent.run()
    → _create_plan() [Claude tool use]
    → asyncio.gather(ResearcherAgent.run() × N)
      → _run_tool_loop() → tool calls → tool results → loop
    → AnalystAgent.run() if analysis tasks exist
    → final synthesis [Claude streaming]
  → SSE stream back to browser
```

## Claude API Features Used

| Feature | Where | Why |
|---------|-------|-----|
| Tool use | All agents | Agentic behavior: web search, code, RAG, etc. |
| tool_choice=any | Orchestrator planning | Force plan creation on first call |
| Streaming | Synthesis step | Real-time UX |
| cache_control: ephemeral | All system prompts | Reduce input token cost on repeated calls |
| Multi-turn messages | Tool loop | Append tool results and continue |

## Scaling Considerations

- Researcher subtasks run in parallel (asyncio.gather) — latency scales with slowest task, not sum
- ChromaDB can be replaced with any VectorStore subclass (same interface)
- Redis session store allows horizontal scaling of the FastAPI backend
- Orchestrator and specialist models are configurable — use Haiku for cheaper/faster runs
