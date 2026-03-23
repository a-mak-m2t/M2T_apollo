"""
Apollo WebSocket Bridge Endpoints
FastAPI WebSocket endpoints for vehicle data communication
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

from .ws_handlers import WebSocketHandler

router = APIRouter()
logger = logging.getLogger(__name__)

# Global WebSocket handler instance
_ws_handler = None


def initialize_handler(can_service):
    """Initialize WebSocket handler"""
    global _ws_handler
    _ws_handler = WebSocketHandler(can_service)


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse(
        content={
            "status": "healthy",
            "service": "websocket_bridge_v2",
            "protocol_version": "2.0.0",
        }
    )


@router.get("/status")
async def get_system_status():
    """Get system status"""
    if not _ws_handler:
        return JSONResponse(
            status_code=503, content={"error": "WebSocket handler not initialized"}
        )

    try:
        status = _ws_handler.subscription_manager.get_status()
        return JSONResponse(content=status.model_dump())
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        return JSONResponse(
            status_code=500, content={"error": "Failed to get system status"}
        )


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint"""
    if not _ws_handler:
        await websocket.close(code=1011, reason="Service unavailable")
        return

    try:
        await _ws_handler.handle_connection(websocket)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.close(code=1011, reason="Internal server error")
        except Exception:
            pass
