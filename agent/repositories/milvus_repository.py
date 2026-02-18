"""
Milvus repository for the AI Agent.

Handles asynchronous vector search and insertion in Milvus for similarity search.
"""

import asyncio
from pymilvus import (
    Collection, FieldSchema, DataType, CollectionSchema, connections,
    utility, MilvusException
)
from typing import List, Dict, Any, Optional
from ..config import settings
import numpy as np


class MilvusRepository:
    """
    Repository for interacting with Milvus vector database.
    
    Provides methods for storing and searching SQL anomaly embeddings.
    """
    
    def __init__(self):
        """Initialize the Milvus repository."""
        self.collection_name = settings.milvus_collection
        self.dimension = 384  # All-MiniLM-L6-v2 produces 384-dim embeddings
        self.connection_alias = "default"
        self.collection = None
        
        # Connect to Milvus
        self._connect_milvus()
        
        # Create collection if it doesn't exist
        self._create_collection_if_not_exists()
    
    def _connect_milvus(self):
        """Connect to Milvus server."""
        connections.connect(
            alias=self.connection_alias,
            host=settings.milvus_host,
            port=settings.milvus_port
        )
    
    def _create_collection_if_not_exists(self):
        """Create Milvus collection if it doesn't exist."""
        try:
            # Define fields for the collection
            fields = [
                FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
                FieldSchema(name="event_id", dtype=DataType.VARCHAR, max_length=128),
                FieldSchema(name="query_hash", dtype=DataType.VARCHAR, max_length=128),
                FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.dimension),
                FieldSchema(name="severity", dtype=DataType.VARCHAR, max_length=32),
                FieldSchema(name="created_at", dtype=DataType.VARCHAR, max_length=64)
            ]
            
            schema = CollectionSchema(fields, description="SQL Anomaly Embeddings")
            
            # Check if collection exists
            if not utility.has_collection(self.collection_name, using=self.connection_alias):
                # Create collection
                self.collection = Collection(
                    name=self.collection_name,
                    schema=schema,
                    using=self.connection_alias
                )
                
                # Create HNSW index
                index_params = {
                    "index_type": "HNSW",
                    "metric_type": "IP",  # Inner product for cosine similarity
                    "params": {"M": 8, "efConstruction": 64}
                }
                self.collection.create_index(
                    field_name="embedding",
                    index_params=index_params,
                    using=self.connection_alias
                )
            else:
                # Load existing collection
                self.collection = Collection(
                    name=self.collection_name,
                    using=self.connection_alias
                )
                
        except MilvusException as e:
            print(f"Error creating Milvus collection: {e}")
            raise
    
    async def search_similar(self, embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar embeddings in Milvus.
        
        Args:
            embedding: 384-dimensional embedding vector
            limit: Maximum number of results to return
            
        Returns:
            List of similar anomaly information
        """
        try:
            # Convert to numpy array
            embedding_array = np.array(embedding)
            
            # Perform similarity search
            search_params = {
                "metric_type": "IP",
                "params": {"ef": 64}
            }
            
            results = self.collection.search(
                data=[embedding_array],
                anns_field="embedding",
                param=search_params,
                limit=limit,
                output_fields=["event_id", "query_hash", "severity", "created_at"]
            )
            
            # Format results
            similar_anomalies = []
            for result in results[0]:
                similar_anomalies.append({
                    "event_id": result.entity.get("event_id"),
                    "query_hash": result.entity.get("query_hash"),
                    "severity": result.entity.get("severity"),
                    "created_at": result.entity.get("created_at"),
                    "distance": result.distance
                })
            
            return similar_anomalies
            
        except MilvusException as e:
            print(f"Error searching in Milvus: {e}")
            return []
    
    async def insert_anomaly(self, event_id: str, query_hash: str, embedding: List[float], severity: str):
        """
        Insert an anomaly embedding into Milvus.
        
        Args:
            event_id: Unique identifier for the event
            query_hash: Hash of the SQL query
            embedding: 384-dimensional embedding vector
            severity: Severity level of the anomaly
        """
        try:
            # Prepare data to insert
            data = [{
                "event_id": event_id,
                "query_hash": query_hash,
                "embedding": embedding,
                "severity": severity,
                "created_at": str(asyncio.get_event_loop().time())
            }]
            
            # Insert into collection
            self.collection.insert(data)
            
        except MilvusException as e:
            print(f"Error inserting into Milvus: {e}")
    
    async def close(self):
        """Close Milvus connection."""
        connections.disconnect(alias=self.connection_alias)