"""
Events router for the Dashboard backend.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional, List
from ..services.query_service import QueryService
from ..models import SQLEvent, SQLEventWithDetails
from ..config import settings

router = APIRouter(prefix=f"{settings.api_prefix}/events")


@router.get("/", response_model=List[SQLEvent])
async def get_recent_events(
    limit: int = Query(50, ge=1, le=1000),
    event_type: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    query_service: QueryService = Depends()
):
    """
    Get recent SQL events.
    
    Args:
        limit: Number of events to retrieve (1-1000)
        event_type: Filter by event type
        severity: Filter by severity
        search: Search term to filter by
        query_service: Query service dependency
        
    Returns:
        List of recent SQL events
    """
    return await query_service.get_recent_events(limit, event_type, severity, search)


@router.get("/{event_id}", response_model=SQLEventWithDetails)
async def get_event_details(
    event_id: str,
    query_service: QueryService = Depends()
):
    """
    Get detailed information for a specific event.
    
    Args:
        event_id: ID of the event to retrieve
        query_service: Query service dependency
        
    Returns:
        Detailed event information with recommendation and context
    """
    event = await query_service.get_event_with_details(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("/{event_id}/causal-chain", response_model=List[dict])
async def get_causal_chain(
    event_id: str,
    query_service: QueryService = Depends()
):
    """
    Get causal chain information for an event.
    
    Args:
        event_id: ID of the event to retrieve causal chain for
        query_service: Query service dependency
        
    Returns:
        Causal chain data
    """
    # We need to get the query_hash first to retrieve the causal chain
    event = await query_service.get_event_with_details(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Get causal chain from Neo4j
    causal_chain = await query_service._get_causal_chain(event.query_hash)
    return causal_chain