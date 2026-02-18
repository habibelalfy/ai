"""
Kafka consumer service for pushing real-time events to WebSocket clients.
"""

import asyncio
import json
from typing import Callable, Optional
from confluent_kafka import Consumer
from confluent_kafka.aio import Consumer as AIOConsumer
from ..config import settings
from ..models import WebSocketMessage


class KafkaConsumerService:
    """
    Service for consuming from Kafka and broadcasting to WebSocket clients.
    """
    
    def __init__(self):
        """Initialize the Kafka consumer service."""
        self.consumer = None
        self.running = False
        self.broadcast_callback: Optional[Callable] = None
    
    def set_broadcast_callback(self, callback: Callable):
        """
        Set the callback function for broadcasting messages to WebSocket clients.
        
        Args:
            callback: Function that takes a WebSocketMessage and broadcasts it
        """
        self.broadcast_callback = callback
    
    async def start_consuming(self):
        """Start consuming messages from Kafka."""
        if self.consumer is None:
            # Create async consumer
            self.consumer = AIOConsumer({
                'bootstrap.servers': settings.kafka_bootstrap_servers,
                'group.id': settings.kafka_group_id,
                'auto.offset.reset': 'latest'
            })
            
            # Subscribe to the enriched topic
            await self.consumer.subscribe([settings.kafka_enriched_topic])
            self.running = True
            
            print(f"Starting Kafka consumer for topic: {settings.kafka_enriched_topic}")
        
        try:
            while self.running:
                msg = await self.consumer.poll(timeout=1.0)
                if msg is None:
                    continue
                if msg.error():
                    print(f"Consumer error: {msg.error()}")
                    continue
                
                # Process the message
                await self._process_message(msg.value())
                
        except Exception as e:
            print(f"Error in Kafka consumer: {e}")
        finally:
            await self.stop_consuming()
    
    async def _process_message(self, raw_message: bytes):
        """
        Process a Kafka message and broadcast it via WebSocket.
        
        Args:
            raw_message: Raw bytes from Kafka message
        """
        try:
            # Parse the message
            message_data = json.loads(raw_message.decode('utf-8'))
            
            # Create WebSocket message
            websocket_message = WebSocketMessage(
                type="anomaly_enriched",
                data=message_data
            )
            
            # Broadcast to all connected clients
            if self.broadcast_callback:
                await self.broadcast_callback(websocket_message)
                
        except Exception as e:
            print(f"Error processing Kafka message: {e}")
    
    async def stop_consuming(self):
        """Stop consuming messages from Kafka."""
        self.running = False
        if self.consumer:
            await self.consumer.close()