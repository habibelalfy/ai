"""
SQLAlchemy ORM models for the AI Agent.

Contains the database models referenced in the master context:
- SQLEventRecord
- RecommendationRecord
- TicketRecord
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from typing import Optional

Base = declarative_base()


class SQLEventRecord(Base):
    """
    SQL Event Record model.
    
    Represents an SQL anomaly event stored in PostgreSQL.
    """
    __tablename__ = 'sql_event_records'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(String, unique=True, nullable=False)
    event_type = Column(String, nullable=False)
    query_hash = Column(String, nullable=False)
    database_name = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    raw_metrics = Column(JSON, nullable=False)
    anomaly_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    details = Column(JSON, nullable=False)
    fingerprint = Column(String, nullable=False)
    embedding = Column(JSON, nullable=True)  # 384-dimensional vector
    status = Column(String, default='processed')  # processed, enriched, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RecommendationRecord(Base):
    """
    Recommendation Record model.
    
    Stores AI-generated recommendations for SQL anomalies.
    """
    __tablename__ = 'recommendation_records'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(String, nullable=False)
    recommendation_type = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    sql_script = Column(Text, nullable=True)  # Optional SQL script
    estimated_impact = Column(String, nullable=False)  # High/Medium/Low
    confidence_score = Column(Integer, nullable=False)  # 0-100
    root_cause = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class TicketRecord(Base):
    """
    Ticket Record model.
    
    Represents support tickets or work items related to SQL anomalies.
    """
    __tablename__ = 'ticket_records'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(String, nullable=False)
    ticket_number = Column(String, unique=True, nullable=True)
    status = Column(String, default='open')  # open, in_progress, resolved
    assigned_to = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)