"""
Pydantic models for the Dashboard backend.
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class SQLEventBase(BaseModel):
    """Base model for SQL events."""
    event_id: str
    event_type: str
    query_hash: str
    database_name: str
    timestamp: datetime
    raw_metrics: Dict[str, Any]
    anomaly_type: str
    severity: str
    details: Dict[str, Any]
    fingerprint: str
    embedding: Optional[List[float]] = None


class SQLEvent(SQLEventBase):
    """SQL event model with recommendation."""
    recommendation: Optional[Dict[str, Any]] = None


class SQLEventWithDetails(SQLEvent):
    """SQL event model with additional context."""
    causal_chain: Optional[List[Dict[str, Any]]] = None
    similar_incidents: Optional[List[Dict[str, Any]]] = None


class Recommendation(BaseModel):
    """AI recommendation model."""
    event_id: str
    recommendation_type: str
    description: str
    sql_script: Optional[str] = None
    estimated_impact: str
    confidence_score: int
    root_cause: str


class SummaryStats(BaseModel):
    """Summary statistics model."""
    total_anomalies: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    cache_hit_rate: float
    resolution_rate: float
    avg_claude_latency: float


class TrendDataPoint(BaseModel):
    """Data point for trend charts."""
    timestamp: datetime
    event_type: str
    count: int


class TopQuery(BaseModel):
    """Top query model."""
    query_hash: str
    frequency: int
    database_name: str


class CausalNode(BaseModel):
    """Neo4j causal chain node."""
    id: str
    event_id: str
    event_type: str
    timestamp: datetime
    severity: str


class CausalEdge(BaseModel):
    """Neo4j causal chain edge."""
    source: str
    target: str
    relationship_type: str


class CausalGraphData(BaseModel):
    """Causal chain graph data."""
    nodes: List[CausalNode]
    edges: List[CausalEdge]


class WebSocketMessage(BaseModel):
    """WebSocket message model."""
    type: str
    data: Dict[str, Any]