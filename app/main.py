"""
FastAPI application entry point for the Peblo Quiz Engine
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.api import ingestion_router, quiz_router, student_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("🚀 Peblo Quiz Engine starting up...")
    yield
    # Shutdown
    print("🛑 Peblo Quiz Engine shutting down...")


# Create FastAPI application
app = FastAPI(
    title="Peblo Quiz Engine",
    description="Content Ingestion and Adaptive Quiz Engine",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingestion_router, prefix="/api/v1", tags=["ingestion"])
app.include_router(quiz_router, prefix="/api/v1", tags=["quiz"])
app.include_router(student_router, prefix="/api/v1", tags=["student"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Peblo Quiz Engine API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "peblo-quiz-engine",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
