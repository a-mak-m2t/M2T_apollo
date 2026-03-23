from contextlib import asynccontextmanager

from fastapi import FastAPI

from .can_service import CanService
from .ws_endpoints import initialize_handler
from .ws_endpoints import router as ws_router


@asynccontextmanager
async def lifespan(application: FastAPI):
    # Initialize CAN service
    can_service = CanService()
    await can_service.start()
    application.state.can_service = can_service

    # Initialize WebSocket handler
    initialize_handler(can_service)

    try:
        yield
    finally:
        await can_service.stop()


def create_app() -> FastAPI:
    application = FastAPI(
        title="Apollo WebSocket Bridge",
        description="Modern WebSocket Bridge for Apollo Vehicle System",
        version="2.0.0",
        lifespan=lifespan,
    )

    @application.get("/")
    async def root() -> dict:
        return {
            "service": "Apollo WebSocket Bridge",
            "version": "2.0.0",
            "protocol_version": "2.0.0",
            "endpoints": {"websocket": "/ws", "health": "/health", "status": "/status"},
        }

    application.include_router(ws_router)

    return application


app = create_app()
