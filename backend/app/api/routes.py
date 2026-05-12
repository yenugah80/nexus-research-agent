import json
import uuid
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

from app.api.models import ResearchRequest, ChatRequest, IngestRequest, ResearchResponse
from app.agents.orchestrator import OrchestratorAgent
from app.memory.session import SessionMemory
from app.config import get_settings

router = APIRouter()


@router.post("/research", response_class=StreamingResponse)
async def research(request: Request, body: ResearchRequest):
    """
    Submit a research query. Returns a Server-Sent Events stream of agent
    events, token deltas, and a final structured report.
    """
    settings = get_settings()
    session_id = body.session_id or str(uuid.uuid4())
    vectorstore = request.app.state.vectorstore

    orchestrator = OrchestratorAgent(
        settings=settings,
        vectorstore=vectorstore,
        session_id=session_id,
    )

    async def event_generator():
        try:
            yield _sse("session", {"session_id": session_id})
            async for event in orchestrator.run(body.query, use_rag=body.use_rag):
                yield _sse(event["type"], event["data"])
        except Exception as exc:
            yield _sse("error", {"message": str(exc)})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/chat")
async def chat(request: Request, body: ChatRequest):
    """Single-turn chat with session memory (no full research pipeline)."""
    settings = get_settings()
    memory = SessionMemory(redis_url=settings.redis_url, session_id=body.session_id)
    history = await memory.get_history()

    import anthropic
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    history.append({"role": "user", "content": body.message})
    response = client.messages.create(
        model=settings.claude_specialist_model,
        max_tokens=2048,
        system="You are a helpful research assistant with memory of this conversation.",
        messages=history,
    )
    reply = response.content[0].text
    history.append({"role": "assistant", "content": reply})
    await memory.save_history(history)

    return {"reply": reply, "session_id": body.session_id}


@router.post("/ingest")
async def ingest(request: Request, body: IngestRequest):
    """Ingest documents into the RAG vector store."""
    vectorstore = request.app.state.vectorstore
    count = vectorstore.add_documents(
        collection=body.collection,
        documents=body.documents,
    )
    return {"ingested": count, "collection": body.collection}


@router.get("/health")
async def health():
    return {"status": "ok", "service": "nexus-api"}


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"
