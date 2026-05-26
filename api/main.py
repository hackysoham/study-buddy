"""
Study Buddy AI — FastAPI Backend

Main entry point for the API server.
Run with: uvicorn api.main:app --reload --port 8000
Docs at: http://localhost:8000/docs
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.models.database import init_db
from api.routes import chat, documents, planner, attendance

# ── Logging ────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-25s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ──────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    # Startup
    logger.info("🚀 Starting Study Buddy API...")
    init_db()
    logger.info("✅ Database initialized")

    # Validate config
    try:
        from api.core.config import validate_config
        validate_config()
        logger.info("✅ Groq API key configured")
    except ValueError as e:
        logger.warning(f"⚠️  {e}")

    logger.info("✅ Study Buddy API is ready!")
    logger.info("📖 API docs at: http://localhost:8000/docs")

    yield  # App runs here

    # Shutdown
    logger.info("👋 Shutting down Study Buddy API...")


# ── FastAPI App ────────────────────────────────────────────────
app = FastAPI(
    title="Study Buddy AI",
    description=(
        "🎓 An agentic AI system that helps university students manage their studies. "
        "Upload syllabus PDFs, chat with specialized AI agents, generate study plans, "
        "and track attendance."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ── CORS Middleware ────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Streamlit runs on different port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Register Routes ───────────────────────────────────────────
app.include_router(chat.router, prefix="/chat", tags=["💬 Chat"])
app.include_router(documents.router, prefix="/documents", tags=["📄 Documents"])
app.include_router(planner.router, prefix="/planner", tags=["📅 Study Plans"])
app.include_router(attendance.router, prefix="/attendance", tags=["📊 Attendance"])


# ── Root Endpoint ──────────────────────────────────────────────
@app.get("/", tags=["🏠 General"])
def root():
    """API health check and information."""
    return {
        "app": "Study Buddy AI",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "chat": "/chat/message",
            "upload": "/documents/upload",
            "plans": "/planner/generate",
            "attendance": "/attendance/mark",
        },
    }


@app.get("/health", tags=["🏠 General"])
def health_check():
    """Health check endpoint for monitoring."""
    from api.services.cache_service import CacheService
    from api.services.vector_store import VectorStore

    cache = CacheService()
    vector_store = VectorStore()

    return {
        "status": "healthy",
        "cache_backend": cache.backend,
        "documents_indexed": vector_store.get_document_count(),
    }
