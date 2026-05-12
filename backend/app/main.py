from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.api.routes import router
from app.rag.vectorstore import VectorStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.vectorstore = VectorStore(persist_dir=settings.chroma_persist_dir)
    yield
    app.state.vectorstore.close()


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Nexus Research Intelligence API",
        description="Multi-agent research platform powered by Claude",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router, prefix="/api")
    return app


app = create_app()
