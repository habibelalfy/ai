"""
Query service for retrieving data from databases for dashboard views.
"""

import asyncio
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from neo4j import AsyncGraphDatabase
from pymilvus import Collection, FieldSchema, DataType, CollectionSchema, connections, utility
import numpy as np
from ..config import settings
from ..models import (
    SQLEvent, SQLEventWithDetails, CausalGraphData, CausalNode, CausalEdge,
    SummaryStats, TrendDataPoint, TopQuery
)
from ...agent.models import SQLEventRecord, RecommendationRecord


class QueryService:
    """
    Service for querying data from PostgreSQL, Neo4j, and Milvus.
    """
    
    def __init__(self):
        """Initialize the query service."""
        # PostgreSQL setup
        self.postgres_engine = create_async_engine(
            f"postgresql+asyncpg://{settings.postgres_user}:{settings.postgres_password}@"
            f"{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}",
            echo=False
        )
        self.postgres_session = sessionmaker(
            self.postgres_engine,
            expire_on_commit=False,
            class_=AsyncSession
        )
        
        # Neo4j setup
        self.neo4j_driver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        
        # Milvus setup
        connections.connect(
            alias="default",
            host=settings.milvus_host,
            port=settings.milvus_port
        )
    
    async def get_recent_events(
        self, 
        limit: int = 50, 
        event_type: Optional[str] = None, 
        severity: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[SQLEvent]:
        """
        Get recent SQL events from PostgreSQL.
        
        Args:
            limit: Number of events to retrieve
            event_type: Filter by event type
            severity: Filter by severity
            search: Search term to filter by
            
        Returns:
            List of recent SQL events
        """
        async with self.postgres_session() as session:
            try:
                query = session.query(SQLEventRecord)
                
                # Apply filters
                if event_type:
                    query = query.filter(SQLEventRecord.event_type == event_type)
                if severity:
                    query = query.filter(SQLEventRecord.severity == severity)
                if search:
                    query = query.filter(
                        SQLEventRecord.query_hash.contains(search) |
                        SQLEventRecord.database_name.contains(search)
                    )
                
                # Order and limit results
                query = query.order_by(SQLEventRecord.created_at.desc()).limit(limit)
                result = await query.all()
                
                # Convert to Pydantic models
                return [
                    SQLEvent(
                        event_id=event.event_id,
                        event_type=event.event_type,
                        query_hash=event.query_hash,
                        database_name=event.database_name,
                        timestamp=event.timestamp,
                        raw_metrics=event.raw_metrics,
                        anomaly_type=event.anomaly_type,
                        severity=event.severity,
                        details=event.details,
                        fingerprint=event.fingerprint,
                        embedding=event.embedding
                    )
                    for event in result
                ]
                
            except Exception as e:
                print(f"Error retrieving recent events: {e}")
                return []
    
    async def get_event_with_details(self, event_id: str) -> Optional[SQLEventWithDetails]:
        """
        Get a single event with all details including recommendation.
        
        Args:
            event_id: ID of the event to retrieve
            
        Returns:
            Event with recommendation and context details
        """
        # Get the event from PostgreSQL
        async with self.postgres_session() as session:
            try:
                event_stmt = session.query(SQLEventRecord).filter(SQLEventRecord.event_id == event_id)
                event_result = await event_stmt.first()
                
                if not event_result:
                    return None
                
                # Get recommendation
                rec_stmt = session.query(RecommendationRecord).filter(RecommendationRecord.event_id == event_id)
                rec_result = await rec_stmt.first()
                
                # Convert to Pydantic model
                event_data = SQLEvent(
                    event_id=event_result.event_id,
                    event_type=event_result.event_type,
                    query_hash=event_result.query_hash,
                    database_name=event_result.database_name,
                    timestamp=event_result.timestamp,
                    raw_metrics=event_result.raw_metrics,
                    anomaly_type=event_result.anomaly_type,
                    severity=event_result.severity,
                    details=event_result.details,
                    fingerprint=event_result.fingerprint,
                    embedding=event_result.embedding
                )
                
                # Add recommendation if available
                recommendation = None
                if rec_result:
                    recommendation = {
                        'event_id': rec_result.event_id,
                        'recommendation_type': rec_result.recommendation_type,
                        'description': rec_result.description,
                        'sql_script': rec_result.sql_script,
                        'estimated_impact': rec_result.estimated_impact,
                        'confidence_score': rec_result.confidence_score,
                        'root_cause': rec_result.root_cause
                    }
                
                # Get causal chain and similar incidents
                causal_chain = await self._get_causal_chain(event_result.query_hash)
                similar_incidents = await self._get_similar_incidents(event_result.embedding)
                
                return SQLEventWithDetails(
                    **event_data.dict(),
                    recommendation=recommendation,
                    causal_chain=causal_chain,
                    similar_incidents=similar_incidents
                )
                
            except Exception as e:
                print(f"Error retrieving event with details: {e}")
                return None
    
    async def _get_causal_chain(self, query_hash: str) -> List[Dict[str, Any]]:
        """
        Get causal chain information from Neo4j.
        
        Args:
            query_hash: Hash of the SQL query
            
        Returns:
            List of causal chain information
        """
        try:
            async with self.neo4j_driver.session() as session:
                # Cypher query to get causal chain
                query = """
                MATCH (n)-[r]->(m)
                WHERE n.query_hash = $query_hash OR m.query_hash = $query_hash
                RETURN n, r, m
                ORDER BY r.timestamp DESC
                LIMIT 10
                """
                
                result = await session.run(query, query_hash=query_hash)
                records = await result.fetch_all()
                
                causal_chain = []
                for record in records:
                    n = record['n']
                    r = record['r']
                    m = record['m']
                    
                    causal_chain.append({
                        'source': {
                            'id': n['id'],
                            'event_id': n['event_id'],
                            'event_type': n['event_type'],
                            'timestamp': n['timestamp'],
                            'severity': n['severity']
                        },
                        'relationship': {
                            'type': r['type'],
                            'timestamp': r['timestamp']
                        },
                        'target': {
                            'id': m['id'],
                            'event_id': m['event_id'],
                            'event_type': m['event_type'],
                            'timestamp': m['timestamp'],
                            'severity': m['severity']
                        }
                    })
                
                return causal_chain
                
        except Exception as e:
            print(f"Error retrieving causal chain: {e}")
            return []
    
    async def _get_similar_incidents(self, embedding: List[float]) -> List[Dict[str, Any]]:
        """
        Get similar incidents from Milvus.
        
        Args:
            embedding: 384-dimensional embedding vector
            
        Returns:
            List of similar incidents
        """
        try:
            # Connect to collection
            collection = Collection(
                name=settings.milvus_collection,
                using="default"
            )
            
            # Convert embedding to numpy array
            embedding_array = np.array(embedding)
            
            # Search for similar embeddings
            search_params = {
                "metric_type": "IP",
                "params": {"ef": 64}
            }
            
            results = collection.search(
                data=[embedding_array],
                anns_field="embedding",
                param=search_params,
                limit=5,
                output_fields=["event_id", "query_hash", "severity", "created_at"]
            )
            
            # Format results
            similar_incidents = []
            for result in results[0]:
                similar_incidents.append({
                    "event_id": result.entity.get("event_id"),
                    "query_hash": result.entity.get("query_hash"),
                    "severity": result.entity.get("severity"),
                    "created_at": result.entity.get("created_at"),
                    "distance": result.distance
                })
            
            return similar_incidents
            
        except Exception as e:
            print(f"Error retrieving similar incidents: {e}")
            return []
    
    async def get_summary_stats(self) -> SummaryStats:
        """
        Get summary statistics for the dashboard.
        
        Returns:
            Summary statistics object
        """
        try:
            # Get total anomalies
            async with self.postgres_session() as session:
                total_count = await session.scalar(
                    session.query(SQLEventRecord).count()
                )
                
                # Get counts by severity
                critical_count = await session.scalar(
                    session.query(SQLEventRecord).filter(SQLEventRecord.severity == 'critical').count()
                )
                high_count = await session.scalar(
                    session.query(SQLEventRecord).filter(SQLEventRecord.severity == 'high').count()
                )
                medium_count = await session.scalar(
                    session.query(SQLEventRecord).filter(SQLEventRecord.severity == 'medium').count()
                )
                low_count = await session.scalar(
                    session.query(SQLEventRecord).filter(SQLEventRecord.severity == 'low').count()
                )
                
                # Calculate cache hit rate (would need to track in Redis for real implementation)
                cache_hit_rate = 0.0  # Placeholder for now
                
                # Calculate resolution rate (would need additional tracking)
                resolution_rate = 0.0  # Placeholder for now
                
                # Calculate average Claude latency (would need to track in Redis for real implementation)
                avg_claude_latency = 0.0  # Placeholder for now
                
                return SummaryStats(
                    total_anomalies=total_count,
                    critical_count=critical_count,
                    high_count=high_count,
                    medium_count=medium_count,
                    low_count=low_count,
                    cache_hit_rate=cache_hit_rate,
                    resolution_rate=resolution_rate,
                    avg_claude_latency=avg_claude_latency
                )
                
        except Exception as e:
            print(f"Error retrieving summary stats: {e}")
            return SummaryStats(
                total_anomalies=0,
                critical_count=0,
                high_count=0,
                medium_count=0,
                low_count=0,
                cache_hit_rate=0.0,
                resolution_rate=0.0,
                avg_claude_latency=0.0
            )
    
    async def get_trend_data(self, hours: int = 24) -> List[TrendDataPoint]:
        """
        Get trend data for charts.
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of trend data points
        """
        try:
            # This is a simplified implementation
            # In a real implementation, this would query PostgreSQL with date filtering
            return []
        except Exception as e:
            print(f"Error retrieving trend data: {e}")
            return []
    
    async def get_top_queries(self, limit: int = 10) -> List[TopQuery]:
        """
        Get top offending queries by frequency.
        
        Args:
            limit: Number of top queries to retrieve
            
        Returns:
            List of top queries
        """
        try:
            # This is a simplified implementation
            # In a real implementation, this would query PostgreSQL with grouping and counting
            return []
        except Exception as e:
            print(f"Error retrieving top queries: {e}")
            return []
    
    async def close(self):
        """Close all database connections."""
        await self.postgres_engine.dispose()
        await self.neo4j_driver.close()