"""
PostgreSQL repository for the AI Agent.

Handles asynchronous ORM operations with SQLAlchemy for PostgreSQL.
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from typing import List, Dict, Any, Optional
from ..models import SQLEventRecord, RecommendationRecord
from ..config import settings
import uuid


class PostgresRepository:
    """
    Repository for interacting with PostgreSQL database using SQLAlchemy async ORM.
    
    Provides methods for saving and retrieving SQL anomaly events and recommendations.
    """
    
    def __init__(self):
        """Initialize the PostgreSQL repository."""
        # Create async engine
        self.engine = create_async_engine(
            f"postgresql+asyncpg://{settings.postgres_user}:{settings.postgres_password}@"
            f"{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}",
            echo=False
        )
        
        # Create session factory
        self.async_session = sessionmaker(
            self.engine,
            expire_on_commit=False,
            class_=AsyncSession
        )
    
    async def save_event(self, event: Dict[str, Any], context: Dict[str, Any]) -> int:
        """
        Save an SQL event to the database.
        
        Args:
            event: Anomaly event data
            context: Additional context information
            
        Returns:
            ID of the saved event
        """
        async with self.async_session() as session:
            try:
                # Create SQLEventRecord instance
                sql_event = SQLEventRecord(
                    event_id=event.get('event_id'),
                    event_type=event.get('event_type'),
                    query_hash=event.get('query_hash'),
                    database_name=event.get('database_name'),
                    timestamp=event.get('timestamp'),
                    raw_metrics=event.get('raw_metrics', {}),
                    anomaly_type=event.get('anomaly_type'),
                    severity=event.get('severity'),
                    details=event.get('details', {}),
                    fingerprint=event.get('fingerprint'),
                    embedding=event.get('embedding', [])
                )
                
                # Add and commit
                session.add(sql_event)
                await session.commit()
                await session.refresh(sql_event)
                
                return sql_event.id
                
            except Exception as e:
                print(f"Error saving event to PostgreSQL: {e}")
                await session.rollback()
                raise
    
    async def save_recommendation(self, recommendation: Dict[str, Any]):
        """
        Save an AI recommendation to the database.
        
        Args:
            recommendation: Recommendation data to save
        """
        async with self.async_session() as session:
            try:
                # Create RecommendationRecord instance
                rec = RecommendationRecord(
                    event_id=recommendation.get('event_id'),
                    recommendation_type=recommendation.get('recommendation_type'),
                    description=recommendation.get('description'),
                    sql_script=recommendation.get('sql_script'),
                    estimated_impact=recommendation.get('estimated_impact'),
                    confidence_score=recommendation.get('confidence_score'),
                    root_cause=recommendation.get('root_cause')
                )
                
                # Add and commit
                session.add(rec)
                await session.commit()
                await session.refresh(rec)
                
            except Exception as e:
                print(f"Error saving recommendation to PostgreSQL: {e}")
                await session.rollback()
                raise
    
    async def update_event_status(self, event_id: str, status: str):
        """
        Update the status of an event.
        
        Args:
            event_id: ID of the event to update
            status: New status value
        """
        async with self.async_session() as session:
            try:
                stmt = (
                    SQLEventRecord.update()
                    .where(SQLEventRecord.event_id == event_id)
                    .values(status=status)
                )
                await session.execute(stmt)
                await session.commit()
                
            except Exception as e:
                print(f"Error updating event status in PostgreSQL: {e}")
                await session.rollback()
                raise
    
    async def get_recent_events(self, limit: int, event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get recent events from the database.
        
        Args:
            limit: Number of events to retrieve
            event_type: Filter by event type (optional)
            
        Returns:
            List of recent events
        """
        async with self.async_session() as session:
            try:
                query = session.query(SQLEventRecord)
                
                if event_type:
                    query = query.filter(SQLEventRecord.event_type == event_type)
                
                query = query.order_by(SQLEventRecord.created_at.desc()).limit(limit)
                result = await query.all()
                
                return [
                    {
                        'id': str(event.id),
                        'event_id': event.event_id,
                        'event_type': event.event_type,
                        'query_hash': event.query_hash,
                        'database_name': event.database_name,
                        'timestamp': event.timestamp.isoformat() if event.timestamp else None,
                        'anomaly_type': event.anomaly_type,
                        'severity': event.severity,
                        'details': event.details,
                        'fingerprint': event.fingerprint,
                        'status': event.status,
                        'created_at': event.created_at.isoformat() if event.created_at else None
                    }
                    for event in result
                ]
                
            except Exception as e:
                print(f"Error retrieving recent events from PostgreSQL: {e}")
                return []
    
    async def get_event_with_recommendation(self, event_id: str) -> Dict[str, Any]:
        """
        Get an event with its associated recommendation.
        
        Args:
            event_id: ID of the event to retrieve
            
        Returns:
            Event data with recommendation
        """
        async with self.async_session() as session:
            try:
                # Get event
                event_stmt = session.query(SQLEventRecord).filter(SQLEventRecord.event_id == event_id)
                event_result = await event_stmt.first()
                
                if not event_result:
                    return {}
                
                # Get recommendation
                rec_stmt = session.query(RecommendationRecord).filter(RecommendationRecord.event_id == event_id)
                rec_result = await rec_stmt.first()
                
                return {
                    'event': {
                        'id': str(event_result.id),
                        'event_id': event_result.event_id,
                        'event_type': event_result.event_type,
                        'query_hash': event_result.query_hash,
                        'database_name': event_result.database_name,
                        'timestamp': event_result.timestamp.isoformat() if event_result.timestamp else None,
                        'anomaly_type': event_result.anomaly_type,
                        'severity': event_result.severity,
                        'details': event_result.details,
                        'fingerprint': event_result.fingerprint,
                        'status': event_result.status,
                        'created_at': event_result.created_at.isoformat() if event_result.created_at else None
                    },
                    'recommendation': {
                        'id': str(rec_result.id) if rec_result else None,
                        'recommendation_type': rec_result.recommendation_type if rec_result else None,
                        'description': rec_result.description if rec_result else None,
                        'sql_script': rec_result.sql_script if rec_result else None,
                        'estimated_impact': rec_result.estimated_impact if rec_result else None,
                        'confidence_score': rec_result.confidence_score if rec_result else None,
                        'root_cause': rec_result.root_cause if rec_result else None,
                        'created_at': rec_result.created_at.isoformat() if rec_result and rec_result.created_at else None
                    } if rec_result else {}
                }
                
            except Exception as e:
                print(f"Error retrieving event with recommendation from PostgreSQL: {e}")
                return {}
    
    async def close(self):
        """Close the database connection."""
        await self.engine.dispose()