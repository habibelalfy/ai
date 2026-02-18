"""
Main entrypoint for the Dashboard backend.
"""

import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .routers import events, stats, ws
from .services.query_service import QueryService
from .services.kafka_consumer import kafka_consumer
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown tasks.
    
    Args:
        app: FastAPI application instance
    """
    # Startup tasks
    print("Starting dashboard backend...")
    
    # Start Kafka consumer in background
    kafka_task = asyncio.create_task(kafka_consumer.start_consuming())
    
    yield
    
    # Shutdown tasks
    print("Shutting down dashboard backend...")
    kafka_consumer.running = False
    if 'kafka_task' in locals():
        kafka_task.cancel()
        try:
            await kafka_task
        except asyncio.CancelledError:
            pass


# Create FastAPI app
app = FastAPI(
    title="SQL Telemetry AI Platform Dashboard",
    description="Dashboard backend for real-time SQL anomaly detection and AI enrichment",
    version="1.0.0",
    lifespan=lifespan
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routers
app.include_router(events.router)
app.include_router(stats.router)
app.include_router(ws.router)


@app.get("/")
async def root():
    """
    Root endpoint for health check.
    
    Returns:
        Health check response
    """
    return {"message": "SQL Telemetry AI Platform Dashboard Backend"}


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return {"status": "healthy"}


# Initialize query service for dependency injection
query_service = QueryService()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )