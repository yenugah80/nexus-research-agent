<div align="center">

# 🧠 Nexus — Autonomous Research Intelligence Platform

<p align="center">
  <img src="https://img.shields.io/badge/Claude-API-blueviolet?style=for-the-badge&logo=anthropic&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Next.js-14-black?style=for-the-badge&logo=nextdotjs&logoColor=white" />
  <img src="https://img.shields.io/badge/ChromaDB-RAG-FF6B35?style=for-the-badge&logo=database&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Tool_Use-✓-success?style=flat-square" />
  <img src="https://img.shields.io/badge/RAG_Pipeline-✓-success?style=flat-square" />
  <img src="https://img.shields.io/badge/Multi--Agent-✓-success?style=flat-square" />
  <img src="https://img.shields.io/badge/Streaming-✓-success?style=flat-square" />
  <img src="https://img.shields.io/badge/Memory-✓-success?style=flat-square" />
  <img src="https://img.shields.io/badge/Production_Ready-✓-success?style=flat-square" />
</p>

> **Multi-agent orchestration system** that autonomously decomposes complex research queries, delegates to specialist sub-agents using Claude's tool use API, retrieves domain knowledge via RAG, and synthesizes verified, cited reports — all in real time with streaming.

</div>

---

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface (Next.js)                 │
│              Streaming SSE  ◄──────►  Research Panel           │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP / SSE
┌────────────────────────▼────────────────────────────────────────┐
│                    FastAPI Gateway                              │
│              /api/research   /api/chat   /api/ingest            │
└──────┬─────────────────┬──────────────────┬─────────────────────┘
       │                 │                  │
┌──────▼──────┐  ┌───────▼───────┐  ┌──────▼──────┐
│ Orchestrator│  │  RAG Retriever│  │  Memory     │
│   Agent     │  │  (ChromaDB)   │  │  (Redis)    │
│  (Claude)   │  │               │  │             │
└──────┬──────┘  └───────┬───────┘  └─────────────┘
       │ delegates       │ context
  ┌────▼────────────────▼──────────────────────┐
  │              Tool Executor                 │
  │  web_search │ code_run │ doc_read │ arxiv  │
  └────┬───────────────┬──────────────┬────────┘
       │               │              │
  ┌────▼───┐     ┌─────▼────┐   ┌────▼────┐
  │Research│     │ Analysis │   │Synthesis│
  │ Agent  │     │  Agent   │   │  Agent  │
  └────────┘     └──────────┘   └─────────┘
```

---

## ✨ Feature Highlights

| Feature | Implementation | Depth |
|---------|---------------|-------|
| **Tool Use** | 6 custom tools with schema validation | Claude API `tools` param + `tool_use` content blocks |
| **RAG Pipeline** | ChromaDB vector store + sentence-transformers | Chunking → Embedding → Retrieval → Re-ranking |
| **Multi-Agent** | Orchestrator + 3 specialist sub-agents | Message passing, task decomposition, result synthesis |
| **Streaming** | Server-Sent Events end-to-end | `stream=True` Claude SDK → FastAPI → Next.js EventSource |
| **Memory** | Sliding window + summary compression | Per-session conversation history with token budget |
| **Prompt Caching** | System prompt cache on Claude API | `cache_control: ephemeral` for cost reduction |

---

## 🗂️ Project Structure

```
nexus/
├── 📁 .claude/                    # Claude Code workspace config
│   ├── settings.json              # Permissions, hooks, model config
│   └── agents/                    # Sub-agent system prompt definitions
│       ├── orchestrator.md
│       ├── researcher.md
│       └── analyst.md
│
├── 📁 backend/
│   ├── 📁 app/
│   │   ├── main.py                # FastAPI app entry point
│   │   ├── config.py              # Settings (pydantic-settings)
│   │   ├── 📁 agents/
│   │   │   ├── orchestrator.py    # Task decomposition + delegation
│   │   │   ├── researcher.py      # Web/document research sub-agent
│   │   │   └── analyst.py        # Data analysis + synthesis sub-agent
│   │   ├── 📁 rag/
│   │   │   ├── embeddings.py      # Sentence-transformer embeddings
│   │   │   ├── vectorstore.py     # ChromaDB CRUD + similarity search
│   │   │   └── retriever.py       # Hybrid retrieval + re-ranking
│   │   ├── 📁 tools/
│   │   │   ├── registry.py        # Tool schema registry for Claude
│   │   │   ├── web_search.py      # DuckDuckGo / Brave Search
│   │   │   ├── code_executor.py   # Sandboxed Python execution
│   │   │   ├── document_reader.py # PDF/URL content extraction
│   │   │   └── arxiv_tool.py      # arXiv paper search + fetch
│   │   ├── 📁 memory/
│   │   │   ├── session.py         # Redis-backed session store
│   │   │   └── compressor.py      # Token-budget summary compression
│   │   └── 📁 api/
│   │       ├── routes.py          # All FastAPI route handlers
│   │       └── models.py          # Pydantic request/response models
│   ├── 📁 tests/
│   │   ├── test_agents.py
│   │   ├── test_rag.py
│   │   └── test_tools.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📁 frontend/
│   ├── 📁 src/
│   │   ├── 📁 app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx           # Main research interface
│   │   │   └── globals.css
│   │   ├── 📁 components/
│   │   │   ├── ResearchPanel.tsx  # Query input + streaming output
│   │   │   ├── AgentTrace.tsx     # Real-time agent step visualization
│   │   │   ├── SourceCard.tsx     # RAG source citations
│   │   │   └── ToolCallLog.tsx    # Tool invocation feed
│   │   ├── 📁 lib/
│   │   │   ├── api.ts             # API client + SSE stream handler
│   │   │   └── types.ts           # Shared TypeScript types
│   │   └── 📁 types/
│   │       └── index.ts
│   ├── package.json
│   └── Dockerfile
│
├── 📁 docs/
│   └── 📁 architecture/
│       ├── system-design.md
│       └── agent-protocol.md
│
├── 📁 scripts/
│   ├── ingest_docs.py             # Bulk document ingestion to RAG
│   └── seed_vectorstore.py        # Seed ChromaDB with sample data
│
├── CLAUDE.md                      # Claude Code project context
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Required
Python 3.11+
Node.js 20+
Docker & Docker Compose

# API Keys
ANTHROPIC_API_KEY=sk-ant-...     # Claude API (required)
BRAVE_SEARCH_API_KEY=BSA...      # Web search (optional, falls back to DDG)
```

### Option A — Docker Compose (Recommended)

```bash
git clone https://github.com/YOUR_USERNAME/nexus.git
cd nexus

cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

docker-compose up --build
```

> Frontend: http://localhost:3000  
> Backend API: http://localhost:8000  
> API Docs: http://localhost:8000/docs

### Option B — Local Development

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Seed RAG vectorstore (optional demo data)
python ../scripts/seed_vectorstore.py

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## 🔬 How It Works

### 1. Query Decomposition (Orchestrator Agent)

```python
# The orchestrator uses Claude's tool use to plan research tasks
response = client.messages.create(
    model="claude-opus-4-5",
    system=ORCHESTRATOR_SYSTEM_PROMPT,   # cached with cache_control
    tools=PLANNING_TOOLS,
    messages=[{"role": "user", "content": query}]
)
# Claude returns tool_use blocks → decomposed subtasks
```

### 2. RAG Retrieval

```python
# Hybrid retrieval: dense (embedding) + sparse (BM25) + re-rank
results = retriever.query(
    query_text=subtask.query,
    n_results=10,
    rerank=True          # cross-encoder re-ranking
)
# Injected as context into specialist agent prompts
```

### 3. Tool-Augmented Specialist Agents

```python
# Each specialist agent loops until task_complete tool is called
while True:
    response = client.messages.create(
        model="claude-sonnet-4-5",
        tools=[web_search, arxiv_fetch, code_run, doc_read],
        messages=agent_messages
    )
    if response.stop_reason == "end_turn":
        break
    # Execute tool calls, append results, continue loop
    tool_results = await execute_tools(response.content)
    agent_messages += tool_results
```

### 4. Streaming to Frontend

```python
# FastAPI streams each token + agent event via SSE
async def stream_research(query: str):
    with client.messages.stream(...) as stream:
        for event in stream:
            yield f"data: {event.model_dump_json()}\n\n"
```

---

## 🛠️ Tool Definitions

| Tool | Description | Schema |
|------|-------------|--------|
| `web_search` | DuckDuckGo/Brave real-time search | `query: str, max_results: int` |
| `fetch_url` | Extract clean text from any URL | `url: str, extract_mode: enum` |
| `run_python` | Sandboxed Python code execution | `code: str, timeout: int` |
| `arxiv_search` | Search arXiv papers by topic | `query: str, max_papers: int` |
| `rag_retrieve` | Query internal knowledge base | `query: str, collection: str` |
| `task_complete` | Signal task done + return result | `result: str, sources: list` |

---

## 📊 RAG Pipeline Detail

```
Documents (PDF/URL/Text)
        │
        ▼
┌──────────────┐
│  Chunking    │  RecursiveCharacterTextSplitter (512 tokens, 64 overlap)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Embedding   │  sentence-transformers/all-MiniLM-L6-v2 (local, free)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  ChromaDB    │  Persistent vector store, collections per domain
└──────┬───────┘
       │ at query time
       ▼
┌──────────────┐     ┌────────────────┐
│Dense Retrieve│ +   │ BM25 Sparse    │  → RRF fusion → cross-encoder re-rank
└──────────────┘     └────────────────┘
```

---

## 🧪 Testing

```bash
cd backend
pytest tests/ -v --tb=short

# Coverage
pytest tests/ --cov=app --cov-report=html
```

---

## 🔑 Environment Variables

```bash
# .env.example — copy to .env and fill in

# Required
ANTHROPIC_API_KEY=sk-ant-api03-...

# Optional — web search (falls back to DuckDuckGo if not set)
BRAVE_SEARCH_API_KEY=

# Optional — storage
REDIS_URL=redis://localhost:6379
CHROMA_PERSIST_DIR=./data/chroma

# Optional — tuning
CLAUDE_ORCHESTRATOR_MODEL=claude-opus-4-5
CLAUDE_SPECIALIST_MODEL=claude-sonnet-4-5
MAX_TOOL_ITERATIONS=10
RAG_TOP_K=8
```

---

## 🧱 Key Engineering Decisions

**Why multi-agent instead of a single large prompt?**  
Specialist agents can run in parallel, have task-scoped context windows, and each uses the appropriate model tier (Opus for orchestration, Sonnet for execution) — reducing latency and cost.

**Why ChromaDB over Pinecone/Weaviate?**  
Runs fully locally with no SaaS dependency. Persistent storage means the vector store survives restarts. Trivial to swap via the `VectorStore` abstract interface.

**Why SSE instead of WebSocket?**  
SSE is HTTP/1.1 compatible, requires no client library, and is unidirectional — which matches the one-way token stream from Claude. WebSockets add complexity without benefit here.

**Prompt Caching**  
The large system prompts for each agent are cached using Claude's `cache_control: ephemeral` feature, cutting ~80% of input token cost on repeated calls.

---

## 📸 Screenshots

> *Run the app and add screenshots here — `docs/screenshots/`*

---

<div align="center">

Built with the [Anthropic Claude API](https://docs.anthropic.com) · [Report a Bug](../../issues) · [Request a Feature](../../issues)

</div>
