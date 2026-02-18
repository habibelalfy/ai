"""
WebSocket router for the Dashboard backend.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
from ..services.kafka_consumer import KafkaConsumerService
from ..models import WebSocketMessage
import asyncio
import json

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict):
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        for conn in disconnected:
            self.active_connections.discard(conn)


manager = ConnectionManager()


# Global Kafka consumer instance
kafka_consumer: KafkaConsumerService = KafkaConsumerService()


@router.websocket("/ws/events")
async def websocket_events(websocket: WebSocket):
    """
    WebSocket endpoint for real-time event updates.
    
    Args:
        websocket: WebSocket connection
    """
    await manager.connect(websocket)
    print(f"WebSocket connection established. Active connections: {len(manager.active_connections)}")
    
    try:
        # Send a welcome message
        welcome_message = WebSocketMessage(
            type="welcome",
            data={"message": "Connected to SQL AI Platform events feed"}
        )
        await websocket.send_json(welcome_message.dict())
        
        # Keep connection alive
        while True:
            # Ping to keep connection alive
            await asyncio.sleep(30)
            
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)
        print(f"WebSocket connection closed. Active connections: {len(manager.active_connections)}")


# Configure Kafka consumer to broadcast to WebSocket connections
def broadcast_message(message: WebSocketMessage):
    """
    Broadcast a message to all active WebSocket connections.
    
    Args:
        message: WebSocketMessage to broadcast
    """
    async def _broadcast():
        # Remove dead connections
        dead_connections = set()
        for connection in manager.active_connections:
            try:
                await connection.send_json(message.dict())
            except Exception:
                dead_connections.add(connection)
        
        # Clean up dead connections
        for connection in dead_connections:
            manager.active_connections.remove(connection)
    
    # Schedule broadcast in event loop
    asyncio.create_task(_broadcast())


kafka_consumer.set_broadcast_callback(broadcast_message)