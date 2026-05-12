<div align="center">

<br/>

```
███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

### Autonomous Research Intelligence Platform

<p align="center">
  <a href="https://docs.anthropic.com"><img src="https://img.shields.io/badge/Anthropic-Claude_API-7C3AED?style=for-the-badge&logo=anthropic&logoColor=white"/></a>
  <a href="https://www.python.org"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white"/></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white"/></a>
  <a href="https://nextjs.org"><img src="https://img.shields.io/badge/Next.js-14-000000?style=for-the-badge&logo=nextdotjs&logoColor=white"/></a>
</p>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/Redis-Session_Memory-DC382D?style=for-the-badge&logo=redis&logoColor=white"/></a>
  <a href="#"><img src="https://img.shields.io/badge/ChromaDB-Vector_Store-FF6B35?style=for-the-badge&logo=databricks&logoColor=white"/></a>
  <a href="#"><img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white"/></a>
  <a href="#"><img src="https://img.shields.io/badge/TypeScript-Strict-3178C6?style=for-the-badge&logo=typescript&logoColor=white"/></a>
</p>

<br/>

<p align="center">
  <img src="https://img.shields.io/badge/%E2%9C%93%20Tool_Use-6_custom_tools-22c55e?style=flat-square&labelColor=1a1a2e"/>
  <img src="https://img.shields.io/badge/%E2%9C%93%20RAG-hybrid_retrieval-22c55e?style=flat-square&labelColor=1a1a2e"/>
  <img src="https://img.shields.io/badge/%E2%9C%93%20Multi--Agent-parallel_execution-22c55e?style=flat-square&labelColor=1a1a2e"/>
  <img src="https://img.shields.io/badge/%E2%9C%93%20Streaming-SSE_end--to--end-22c55e?style=flat-square&labelColor=1a1a2e"/>
  <img src="https://img.shields.io/badge/%E2%9C%93%20Prompt_Caching-cache__control-22c55e?style=flat-square&labelColor=1a1a2e"/>
  <img src="https://img.shields.io/badge/%E2%9C%93%20Memory-token_budget-22c55e?style=flat-square&labelColor=1a1a2e"/>
</p>

<br/>

<p align="center"><i>
Submit a research query. Watch three AI agents plan, search, code, and synthesize —<br/>
in parallel, in real time, with every source cited.
</i></p>

<br/>

[**Quick Start**](#-quick-start) · [**Architecture**](#-architecture) · [**How It Works**](#-how-it-works) · [**API Reference**](#-api-reference) · [**Engineering Decisions**](#-engineering-decisions)

</div>

<br/>

---

## What Is This?

Nexus is a production-quality demonstration of what you can build with the Claude API beyond a simple chat wrapper. A single research query triggers a full agentic pipeline:

1. **Plan** — an Orchestrator agent (Claude Opus) uses tool calling to decompose your query into focused subtasks
2. **Research** — Researcher sub-agents (Claude Sonnet) run in parallel, each autonomously looping through web search, URL fetching, arXiv lookups, and RAG retrieval until satisfied
3. **Analyze** — an Analyst agent executes real Python code against the research data
4. **Synthesize** — the Orchestrator streams a final cited report back through SSE

Every token streams live. Every tool call is visible in the Agent Trace panel.

<br/>

---

## Architecture

```
╔══════════════════════════════════════════════════════════════════════╗
║                    NEXUS — SYSTEM OVERVIEW                          ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║   Browser  ──── SSE stream ──────────────────────────────────────   ║
║      │                                                    │         ║
║      │  POST /api/research                          token deltas    ║
║      ▼                                              agent events    ║
║  ┌──────────────────────────────────────────────────────────────┐   ║
║  │                    FastAPI  Gateway                          │   ║
║  │         /api/research    /api/chat    /api/ingest            │   ║
║  └──────────────────────┬───────────────────────────────────────┘   ║
║                         │                                           ║
║              ┌──────────▼───────────┐                              ║
║              │  OrchestratorAgent   │  ← claude-opus-4-5           ║
║              │  · creates plan      │    cache_control: ephemeral   ║
║              │  · fans out tasks    │    tool_choice: any           ║
║              │  · synthesizes report│                               ║
║              └──┬──────────┬────────┘                              ║
║                 │          │  asyncio.gather (parallel)             ║
║        ┌────────▼──┐  ┌────▼──────┐                               ║
║        │ Researcher│  │ Researcher│  ← claude-sonnet-4-5           ║
║        │  Agent 1  │  │  Agent 2  │    tool loop until end_turn    ║
║        └─────┬─────┘  └─────┬─────┘                               ║
║              │               │                                      ║
║        ┌─────▼───────────────▼──────────┐                         ║
║        │         Tool Executor          │                          ║
║        │  web_search  │  fetch_url      │                          ║
║        │  arxiv_search│  rag_retrieve   │                          ║
║        │  run_python  │  task_complete  │                          ║
║        └───────┬───────────────┬────────┘                         ║
║                │               │                                    ║
║        ┌───────▼───┐   ┌───────▼──────┐                          ║
║        │  ChromaDB │   │  Redis       │                           ║
║        │  RAG Store│   │  Session Mem │                           ║
║        └───────────┘   └──────────────┘                          ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
```

<br/>

---

## Feature Matrix

<table>
<thead>
<tr>
<th width="180">Feature</th>
<th width="220">What it does</th>
<th>Technical depth</th>
</tr>
</thead>
<tbody>
<tr>
<td><b>🔧 Tool Use</b></td>
<td>6 typed tools registered with Claude</td>
<td>Full JSON schema registry · <code>tool_choice: any</code> to force planning · <code>tool_use</code> content block parsing · multi-tool turns</td>
</tr>
<tr>
<td><b>📚 RAG Pipeline</b></td>
<td>Hybrid retrieval over a local knowledge base</td>
<td>all-MiniLM-L6-v2 embeddings · ChromaDB persistent store · BM25 keyword boost · Reciprocal Rank Fusion · configurable top-k</td>
</tr>
<tr>
<td><b>🤖 Multi-Agent</b></td>
<td>Orchestrator + parallel specialist sub-agents</td>
<td><code>asyncio.gather</code> for parallel researcher runs · message passing via task results · model-tier routing (Opus → Sonnet)</td>
</tr>
<tr>
<td><b>⚡ Streaming</b></td>
<td>Real-time token + event delivery</td>
<td>Claude SDK <code>stream=True</code> · FastAPI <code>StreamingResponse</code> SSE · named event types · Next.js async generator client</td>
</tr>
<tr>
<td><b>💾 Memory</b></td>
<td>Cross-session conversation context</td>
<td>Redis-backed with in-process fallback · 20-turn sliding window · Claude-powered summary compression when history exceeds budget</td>
</tr>
<tr>
<td><b>🚀 Prompt Caching</b></td>
<td>Reduce input token cost ~80%</td>
<td><code>cache_control: ephemeral</code> on all agent system prompts · applies to orchestrator, researcher, and analyst</td>
</tr>
</tbody>
</table>

<br/>

---

## Project Structure

```
nexus/
│
├── 📂 .claude/                         Claude Code workspace
│   ├── settings.json                   permissions · hooks · env config
│   └── agents/
│       ├── orchestrator.md             system prompt — task decomposition
│       ├── researcher.md               system prompt — web + doc research
│       └── analyst.md                  system prompt — code + synthesis
│
├── 📂 backend/
│   ├── 📂 app/
│   │   ├── main.py                     FastAPI app factory + lifespan
│   │   ├── config.py                   pydantic-settings config
│   │   │
│   │   ├── 📂 agents/
│   │   │   ├── base.py                 ← BaseAgent: owns the tool-use loop
│   │   │   ├── orchestrator.py         task planning + parallel fan-out
│   │   │   ├── researcher.py           web/arxiv/rag sub-agent
│   │   │   └── analyst.py             code execution sub-agent
│   │   │
│   │   ├── 📂 rag/
│   │   │   ├── vectorstore.py          ChromaDB CRUD + chunking + embedding
│   │   │   └── retriever.py            hybrid BM25+dense + RRF fusion
│   │   │
│   │   ├── 📂 tools/
│   │   │   ├── registry.py             ← single source of truth for schemas
│   │   │   ├── executor.py             routes tool_use blocks to impl
│   │   │   ├── web_search.py           Brave Search / DuckDuckGo fallback
│   │   │   ├── document_reader.py      URL → clean text extractor
│   │   │   ├── code_executor.py        sandboxed subprocess Python runner
│   │   │   ├── arxiv_tool.py           arXiv API search + fetch
│   │   │   └── rag_tool.py             rag_retrieve tool shim
│   │   │
│   │   ├── 📂 memory/
│   │   │   ├── session.py              Redis store with in-process fallback
│   │   │   └── compressor.py           token-budget history compressor
│   │   │
│   │   └── 📂 api/
│   │       ├── routes.py               /research  /chat  /ingest  /health
│   │       └── models.py               Pydantic request/response schemas
│   │
│   ├── 📂 tests/
│   │   ├── conftest.py
│   │   ├── test_tools.py               code executor · registry · arxiv
│   │   ├── test_rag.py                 chunking · vectorstore · RRF
│   │   └── test_agents.py             tool loop · end_turn · task_complete
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📂 frontend/
│   └── 📂 src/
│       ├── 📂 app/                     Next.js 14 App Router
│       ├── 📂 components/
│       │   ├── ResearchPanel.tsx       query input · streaming report · sources
│       │   ├── AgentTrace.tsx          live agent/tool event feed
│       │   └── SourceCard.tsx          cited source cards
│       ├── 📂 lib/
│       │   └── api.ts                  async generator SSE stream client
│       └── 📂 types/
│           └── index.ts                shared TypeScript types
│
├── 📂 scripts/
│   ├── seed_vectorstore.py             seed RAG with 5 AI research papers
│   └── ingest_docs.py                  ingest local files or URLs into RAG
│
├── 📂 docs/architecture/
│   └── system-design.md
│
├── CLAUDE.md                           Claude Code project context
├── docker-compose.yml                  full stack: api + frontend + redis
├── .env.example
└── .gitignore
```

<br/>

---

## Quick Start

### Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.11+ | |
| Node.js | 20+ | |
| Docker | any recent | only for Option A |
| `ANTHROPIC_API_KEY` | — | [get yours here](https://console.anthropic.com) |
| `BRAVE_SEARCH_API_KEY` | — | optional — falls back to DuckDuckGo |

<br/>

### Option A — Docker Compose *(recommended)*

```bash
git clone https://github.com/yenugah80/nexus-research-agent.git
cd nexus-research-agent

cp .env.example .env
# → open .env and set ANTHROPIC_API_KEY

docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Interactive Docs | http://localhost:8000/docs |

<br/>

### Option B — Local Dev

```bash
# ── Backend ──────────────────────────────────────────────────────────
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# optional: seed RAG with 5 sample AI research papers
python ../scripts/seed_vectorstore.py

uvicorn app.main:app --reload --port 8000

# ── Frontend (new terminal) ───────────────────────────────────────────
cd frontend
npm install
npm run dev
```

<br/>

---

## How It Works

### Step 1 — Query Decomposition

The Orchestrator calls Claude with `tool_choice: any` and a single planning tool, forcing it to produce a structured research plan before doing any work.

```python
# orchestrator.py — _create_plan()
response = client.messages.create(
    model="claude-opus-4-5",
    system=[{
        "type": "text",
        "text": ORCHESTRATOR_SYSTEM_PROMPT,
        "cache_control": {"type": "ephemeral"},   # ← prompt caching
    }],
    tools=PLANNING_TOOLS,
    tool_choice={"type": "any"},                  # ← forces tool call
    messages=[{"role": "user", "content": f"Create a research plan for: {query}"}],
)
# → Claude returns create_research_plan tool_use block
# → {tasks: [{agent, query, context}, ...], synthesis_instructions}
```

<br/>

### Step 2 — Parallel Agent Execution

Researcher tasks are fanned out concurrently. Each agent independently runs the tool loop.

```python
# orchestrator.py — asyncio.gather for parallel execution
researcher_tasks = [t for t in plan["tasks"] if t["agent"] == "researcher"]

all_results = await asyncio.gather(
    *[run_researcher(task) for task in researcher_tasks]
)
```

<br/>

### Step 3 — The Tool-Use Loop

Every specialist agent inherits `BaseAgent._run_tool_loop()`. It calls Claude, executes any `tool_use` blocks, appends results to messages, and loops until `stop_reason == "end_turn"` or `task_complete` is invoked.

```python
# base.py — core agentic loop
while iterations < max_iterations:
    response = client.messages.create(
        model=self.model,
        system=system_with_cache,
        tools=self.tool_schemas,
        messages=messages,
    )

    if response.stop_reason == "end_turn":
        break

    # Execute every tool_use block in this turn
    tool_results = []
    for block in [b for b in response.content if b.type == "tool_use"]:
        result = await executor.execute(block.name, block.input)
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": str(result),
        })
        if block.name == "task_complete":
            return   # agent signals it's done

    # Append assistant turn + tool results → next iteration
    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user",      "content": tool_results})
```

<br/>

### Step 4 — RAG Retrieval

The `rag_retrieve` tool queries ChromaDB using sentence-transformer embeddings with a BM25 keyword boost applied after dense retrieval.

```python
# retriever.py — hybrid retrieval
def query(self, query_text: str, collection: str, n_results: int) -> list[dict]:
    # 1. Dense cosine similarity via ChromaDB
    dense_results = self.vs.query(collection, query_text, n_results * 2)

    # 2. BM25-style keyword overlap boost
    query_tokens = set(query_text.lower().split())
    for doc in dense_results:
        doc_tokens = set(doc["text"].lower().split())
        overlap = len(query_tokens & doc_tokens) / max(len(query_tokens), 1)
        doc["score"] = doc["score"] * 0.7 + overlap * 0.3

    return sorted(dense_results, key=lambda d: d["score"], reverse=True)[:n_results]
```

<br/>

### Step 5 — Streaming the Report

After sub-agents complete, the Orchestrator synthesizes a final report and streams each token back via SSE.

```python
# orchestrator.py — streaming synthesis
with client.messages.stream(
    model=self.settings.claude_orchestrator_model,
    system=[{"type": "text", "text": _SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
    messages=[{"role": "user", "content": synthesis_prompt}],
) as stream:
    for text in stream.text_stream:
        yield {"type": "report_token", "data": {"text": text}}
```

```typescript
// api.ts — Next.js async generator consuming the SSE stream
export async function* streamResearch(query: string): AsyncGenerator<StreamEvent> {
  const resp = await fetch(`${API_BASE}/research`, { method: "POST", body: ... });
  const reader = resp.body!.getReader();

  for await (const chunk of readLines(reader)) {
    if (chunk.startsWith("data: "))
      yield { type: currentEvent, data: JSON.parse(chunk.slice(6)) };
  }
}
```

<br/>

---

## Tool Reference

<table>
<thead>
<tr><th>Tool</th><th>Agent(s)</th><th>Description</th><th>Key Parameters</th></tr>
</thead>
<tbody>
<tr>
<td><code>web_search</code></td>
<td>Researcher</td>
<td>Brave Search API with DuckDuckGo fallback</td>
<td><code>query</code>, <code>max_results</code></td>
</tr>
<tr>
<td><code>fetch_url</code></td>
<td>Researcher, Analyst</td>
<td>Extracts clean text from any URL, strips nav/scripts</td>
<td><code>url</code>, <code>max_chars</code></td>
</tr>
<tr>
<td><code>run_python</code></td>
<td>Analyst</td>
<td>Sandboxed subprocess execution with timeout; numpy/pandas included</td>
<td><code>code</code>, <code>timeout</code></td>
</tr>
<tr>
<td><code>arxiv_search</code></td>
<td>Researcher</td>
<td>Queries arXiv API, returns title + abstract + PDF link</td>
<td><code>query</code>, <code>max_papers</code>, <code>category</code></td>
</tr>
<tr>
<td><code>rag_retrieve</code></td>
<td>Researcher, Analyst</td>
<td>Hybrid dense+sparse retrieval from ChromaDB</td>
<td><code>query</code>, <code>collection</code>, <code>n_results</code></td>
</tr>
<tr>
<td><code>task_complete</code></td>
<td>All</td>
<td>Signals task done; returns structured result + sources</td>
<td><code>result</code>, <code>sources</code>, <code>confidence</code></td>
</tr>
</tbody>
</table>

<br/>

---

## RAG Pipeline

```
  Input Documents (txt · URL · future: PDF)
             │
             ▼
  ┌─────────────────────┐
  │   Text Chunking     │  512-token windows, 64-token overlap
  └──────────┬──────────┘
             │
             ▼
  ┌─────────────────────┐
  │   Embedding         │  all-MiniLM-L6-v2 (local, no API cost)
  └──────────┬──────────┘  batch_size=64, ~0.5s per 1000 chunks
             │
             ▼
  ┌─────────────────────┐
  │   ChromaDB          │  cosine similarity space, persistent to disk
  │   (per collection)  │  one collection = one domain/topic
  └──────────┬──────────┘
             │
     ── at query time ──
             │
    ┌────────┴─────────┐
    │                  │
    ▼                  ▼
 Dense              BM25 Boost
 cosine sim         keyword overlap
    │                  │
    └─────────┬────────┘
              │
              ▼
     Reciprocal Rank Fusion (k=60)
              │
              ▼
     Top-K results → injected into agent context
```

Add documents to RAG:

```bash
# Seed with built-in sample papers (5 foundational AI papers)
python scripts/seed_vectorstore.py

# Ingest your own documents
python scripts/ingest_docs.py --path ./my_papers/ --collection research
python scripts/ingest_docs.py --urls https://example.com/paper1 --collection web
```

<br/>

---

## API Reference

```
POST  /api/research   →  SSE stream — submit a research query
POST  /api/chat       →  JSON      — single-turn chat with session memory
POST  /api/ingest     →  JSON      — add documents to RAG vector store
GET   /api/health     →  JSON      — service health check
```

**SSE Event Types** emitted by `/api/research`:

| Event | Payload | When |
|-------|---------|------|
| `session` | `{session_id}` | Immediately on connect |
| `plan` | `{tasks: [...]}` | After orchestrator creates research plan |
| `agent_event` | `AgentEvent` | Each agent status change / tool call |
| `report_token` | `{text}` | Each streamed token of the final report |
| `complete` | `{report, sources}` | Pipeline finished |
| `error` | `{message}` | Any unhandled exception |

<br/>

---

## Testing

```bash
cd backend

# Run all tests with verbose output
pytest tests/ -v --tb=short

# With coverage report
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html

# Run a single suite
pytest tests/test_rag.py -v
pytest tests/test_tools.py -v
pytest tests/test_agents.py -v
```

**What's tested:**

| Suite | Coverage |
|-------|---------|
| `test_tools.py` | Code executor (basic, timeout, exception, numpy) · tool registry validation |
| `test_rag.py` | Chunking overlap · VectorStore add/query · RRF merge logic |
| `test_agents.py` | Tool loop termination on `end_turn` · tool execution on `tool_use` · `task_complete` signal |

<br/>

---

## Environment Variables

```bash
# ── Required ──────────────────────────────────────────────────────────
ANTHROPIC_API_KEY=sk-ant-api03-...       # console.anthropic.com

# ── Optional: Web Search ──────────────────────────────────────────────
BRAVE_SEARCH_API_KEY=                    # falls back to DuckDuckGo if empty

# ── Optional: Storage ────────────────────────────────────────────────
REDIS_URL=redis://localhost:6379         # session memory (in-process fallback)
CHROMA_PERSIST_DIR=./data/chroma         # RAG vector store path

# ── Optional: Model Selection ─────────────────────────────────────────
CLAUDE_ORCHESTRATOR_MODEL=claude-opus-4-5
CLAUDE_SPECIALIST_MODEL=claude-sonnet-4-5

# ── Optional: Tuning ─────────────────────────────────────────────────
MAX_TOOL_ITERATIONS=10                   # max tool calls per agent per task
RAG_TOP_K=8                              # documents returned per RAG query

# ── Frontend ─────────────────────────────────────────────────────────
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

<br/>

---

## Engineering Decisions

<details>
<summary><b>Why multi-agent instead of one big prompt?</b></summary>

<br/>

Parallel execution is the primary reason. Researcher subtasks have no data dependency on each other — running them with `asyncio.gather` means total latency ≈ slowest single task, not the sum of all tasks.

Secondary: model-tier routing. The Orchestrator (Opus) handles planning and synthesis where reasoning quality matters most. Specialists (Sonnet) handle execution where speed and cost efficiency matter. A single prompt can't do both optimally.

Third: task-scoped context windows. Each agent only sees its own subtask and results, not the entire research thread. This keeps prompts small and avoids distraction from irrelevant context.

</details>

<details>
<summary><b>Why ChromaDB over Pinecone / Weaviate?</b></summary>

<br/>

Zero external dependencies. ChromaDB runs in-process with a persistent local store — no SaaS account, no network latency, no per-vector cost. For a demo/portfolio project this is the right call.

The `VectorStore` class is a clean abstraction. Swapping to Pinecone means replacing `VectorStore.__init__` and two methods — nothing else changes.

</details>

<details>
<summary><b>Why SSE instead of WebSockets?</b></summary>

<br/>

SSE is strictly unidirectional, which exactly matches the Claude token stream. No bidirectional channel is needed here — the client sends one HTTP request and receives a stream of events.

SSE works natively in the browser with `EventSource`, requires no client library, and is HTTP/1.1 compatible. WebSockets add a handshake protocol and persistent connection management for zero added value in this use case.

</details>

<details>
<summary><b>Prompt Caching — how much does it save?</b></summary>

<br/>

Each agent's system prompt is 300–800 tokens. With `cache_control: ephemeral`, Claude caches the prompt for 5 minutes. In a typical research session with 3–5 tool iterations per agent, this cuts input token cost by ~75–85% on the repeated calls. For Opus at current pricing, this makes multi-agent orchestration economically viable at scale.

</details>

<details>
<summary><b>Why a custom BaseAgent instead of LangChain / LlamaIndex?</b></summary>

<br/>

Frameworks like LangChain add significant abstraction over the Claude API. For a portfolio project, writing the tool-use loop from scratch demonstrates that you understand exactly what's happening at the API level — not just how to wire together library components. It's also ~200 lines of code that are fully auditable and easy to explain in an interview.

</details>

<br/>

---

## Claude Code Config

This repo is configured for development with [Claude Code](https://docs.anthropic.com/claude-code):

| File | Purpose |
|------|---------|
| [`CLAUDE.md`](CLAUDE.md) | Project context: key files, commands, conventions |
| [`.claude/settings.json`](.claude/settings.json) | Allowed shell commands, hooks, env vars |
| [`.claude/agents/orchestrator.md`](.claude/agents/orchestrator.md) | Orchestrator system prompt definition |
| [`.claude/agents/researcher.md`](.claude/agents/researcher.md) | Researcher agent system prompt |
| [`.claude/agents/analyst.md`](.claude/agents/analyst.md) | Analyst agent system prompt |

<br/>

---

<div align="center">

<br/>

```
Built on the Anthropic Claude API
```

<br/>

[![GitHub Stars](https://img.shields.io/github/stars/yenugah80/nexus-research-agent?style=social)](https://github.com/yenugah80/nexus-research-agent/stargazers)
&nbsp;&nbsp;
[![GitHub Forks](https://img.shields.io/github/forks/yenugah80/nexus-research-agent?style=social)](https://github.com/yenugah80/nexus-research-agent/network)
&nbsp;&nbsp;
[![GitHub Issues](https://img.shields.io/github/issues/yenugah80/nexus-research-agent?style=social)](https://github.com/yenugah80/nexus-research-agent/issues)

<br/>

[Report a Bug](https://github.com/yenugah80/nexus-research-agent/issues/new) · [Request a Feature](https://github.com/yenugah80/nexus-research-agent/issues/new)

</div>
