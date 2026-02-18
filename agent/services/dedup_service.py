"""
Redis deduplication service for the AI Agent.

Handles checking for duplicate anomalies and caching enrichment results.
"""

import asyncio
import json
import redis.asyncio as redis
from typing import Optional, Dict, Any
from ..config import settings


class DedupService:
    """
    Service for handling Redis-based deduplication and caching.
    
    Checks if an anomaly has already been processed and caches enrichment results.
    """
    
    def __init__(self):
        """Initialize the deduplication service."""
        self.redis_client = None
        self._connect_redis()
    
    def _connect_redis(self):
        """Connect to Redis server."""
        redis_url = f"redis://{settings.redis_host}:{settings.redis_port}"
        if settings.redis_password:
            redis_url += f":{settings.redis_password}"
        
        self.redis_client = redis.from_url(
            redis_url,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def check_duplicate(self, fingerprint: str) -> Optional[Dict[str, Any]]:
        """
        Check if an anomaly fingerprint exists in Redis cache.
        
        Args:
            fingerprint: SHA-256 fingerprint of the anomaly
            
        Returns:
            Cached enrichment data if found, None otherwise
        """
        try:
            # Check if the fingerprint exists in Redis
            cached_data = await self.redis_client.get(f"fingerprint:{fingerprint}")
            
            if cached_data:
                # Return the cached enrichment data
                return json.loads(cached_data)
            
            return None
        except Exception as e:
            print(f"Error checking Redis for duplicate: {e}")
            # If Redis is unreachable, treat as no cache hit
            return None
    
    async def cache_enrichment(self, fingerprint: str, enrichment: Dict[str, Any], severity: str):
        """
        Cache enrichment results in Redis with appropriate TTL.
        
        Args:
            fingerprint: SHA-256 fingerprint of the anomaly
            enrichment: Enrichment data to cache
            severity: Severity level of the anomaly
        """
        try:
            # Determine TTL based on severity
            ttl_map = {
                'critical': settings.cache_ttl_critical,
                'high': settings.cache_ttl_high,
                'medium': settings.cache_ttl_medium,
                'low': settings.cache_ttl_low
            }
            
            ttl = ttl_map.get(severity.lower(), settings.cache_ttl_medium)
            
            # Store in Redis with TTL
            enrichment_json = json.dumps(enrichment)
            await self.redis_client.setex(
                f"fingerprint:{fingerprint}",
                ttl,
                enrichment_json
            )
        except Exception as e:
            print(f"Error caching enrichment in Redis: {e}")
            # Log error but don't fail the process