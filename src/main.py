"""FastAPI application entrypoint."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from src.shared.config import get_settings
from src.shared.infrastructure import close_database, init_database
from src.shared.utils import get_logger, setup_logging
from src.features.chat.router import router as chat_router
from src.features.knowledge.router import router as knowledge_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.
    
    Handles startup and shutdown events.
    """
    # Startup
    settings = get_settings()
    setup_logging(settings.log_level)
    logger = get_logger(__name__)
    
    logger.info("🍿 Starting Popcorn application...")
    logger.info(f"Environment: {settings.app_host}:{settings.app_port}")
    
    # Initialize database
    init_database()
    logger.info("Database initialized")
    
    logger.info("✅ Application started successfully!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await close_database()
    logger.info("👋 Application shut down complete")


# Create FastAPI application
app = FastAPI(
    title="🍿 Project Popcorn",
    description="Streaming Chatbot with RAG and Guardrails",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include feature routers
app.include_router(chat_router)
app.include_router(knowledge_router)

# Mount static files
app.mount("/static", StaticFiles(directory="src/static"), name="static")


# Root endpoint
@app.get("/")
async def root():
    """Serve the main frontend page."""
    return FileResponse("src/static/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "popcorn",
        "version": "0.1.0",
    }


@app.get("/api/info")
async def api_info():
    """Get API information."""
    settings = get_settings()
    
    return {
        "name": "Project Popcorn",
        "version": "0.1.0",
        "features": ["chat", "knowledge", "rag", "guardrails", "streaming"],
        "models": {
            "guardrail": settings.guardrail_model_name,
            "generation": settings.generation_model_name,
            "embedding": settings.embedding_model_name,
        },
        "config": {
            "rag_top_k": settings.rag_top_k,
            "rag_similarity_threshold": settings.rag_similarity_threshold,
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    
    uvicorn.run(
        "src.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
        log_level=settings.log_level.lower(),
    )
