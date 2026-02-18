"""
Kafka service for the AI Agent.

Handles asynchronous consumption from Kafka and publishing to Kafka.
"""

import asyncio
import json
from typing import Dict, Any
from confluent_kafka import Consumer, Producer, Message
from confluent_kafka.aio import Consumer as AIOConsumer, Producer as AIOProducer
from ..config import settings


class KafkaService:
    """
    Service for interacting with Kafka for consuming and producing messages.
    """
    
    def __init__(self):
        """Initialize the Kafka service."""
        # Consumer configuration
        self.consumer_config = {
            'bootstrap.servers': settings.kafka_bootstrap_servers,
            'group.id': settings.kafka_group_id,
            'auto.offset.reset': 'latest',
            'enable.auto.commit': False
        }
        
        # Producer configuration
        self.producer_config = {
            'bootstrap.servers': settings.kafka_bootstrap_servers
        }
        
        self.consumer = None
        self.producer = None
    
    async def start_consumer(self, callback):
        """
        Start consuming messages from Kafka.
        
        Args:
            callback: Function to call when a message is received
        """
        self.consumer = AIOConsumer(self.consumer_config)
        
        # Subscribe to the anomalies topic
        await self.consumer.subscribe([settings.kafka_anomalies_topic])
        
        print(f"Starting Kafka consumer for topic: {settings.kafka_anomalies_topic}")
        
        try:
            while True:
                msg = await self.consumer.poll(timeout=1.0)
                if msg is None:
                    continue
                if msg.error():
                    print(f"Consumer error: {msg.error()}")
                    continue
                
                # Process the message
                await callback(msg.value())
                
        except KeyboardInterrupt:
            print("Interrupted by user")
        finally:
            await self.consumer.close()
    
    async def produce_message(self, event: Dict[str, Any]):
        """
        Produce a message to the enriched anomalies topic.
        
        Args:
            event: The enriched event to publish
        """
        if self.producer is None:
            self.producer = AIOProducer(self.producer_config)
        
        try:
            # Serialize event to JSON
            message_value = json.dumps(event)
            
            # Send message
            await self.producer.produce(
                topic=settings.kafka_enriched_topic,
                value=message_value,
                callback=lambda err, msg: print(f"Message delivered: {err or msg}")
            )
            
            # Wait for delivery
            await self.producer.flush()
            
        except Exception as e:
            print(f"Error producing message to Kafka: {e}")
            raise
    
    async def close(self):
        """Close Kafka connections."""
        if self.consumer:
            await self.consumer.close()
        if self.producer:
            await self.producer.flush()