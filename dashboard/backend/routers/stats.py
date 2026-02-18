"""
Stats router for the Dashboard backend.
"""

from fastapi import APIRouter, Depends
from typing import List
from ..services.query_service import QueryService
from ..models import SummaryStats, TrendDataPoint, TopQuery
from ..config import settings

router = APIRouter(prefix=f"{settings.api_prefix}/stats")


@router.get("/summary", response_model=SummaryStats)
async def get_summary_stats(
    query_service: QueryService = Depends()
):
    """
    Get summary statistics for the dashboard.
    
    Args:
        query_service: Query service dependency
        
    Returns:
        Summary statistics
    """
    return await query_service.get_summary_stats()


@router.get("/trend", response_model=List[TrendDataPoint])
async def get_trend_data(
    hours: int = 24,
    query_service: QueryService = Depends()
):
    """
    Get trend data for charts.
    
    Args:
        hours: Number of hours to look back
        query_service: Query service dependency
        
    Returns:
        Trend data points
    """
    return await query_service.get_trend_data(hours)


@router.get("/top-queries", response_model=List[TopQuery])
async def get_top_queries(
    limit: int = 10,
    query_service: QueryService = Depends()
):
    """
    Get top offending queries by frequency.
    
    Args:
        limit: Number of top queries to retrieve
        query_service: Query service dependency
        
    Returns:
        Top queries by frequency
    """
    return await query_service.get_top_queries(limit)