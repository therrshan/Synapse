from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chat, models
from app.config import settings
from app.utils.logger import logger

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Multi-model LLM orchestration platform with intelligent routing",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware (allow frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)
app.include_router(models.router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "chat": "/chat",
            "compare": "/chat/compare",
            "models": "/models",
            "health": "/models/health",
            "strategy": "/models/strategy"
        }
    }


@app.get("/health")
async def health():
    """Simple health check endpoint."""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info(
        "Synapse starting",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment
    )


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Synapse shutting down")