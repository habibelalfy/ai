"""
Neo4j repository for the AI Agent.

Handles asynchronous queries to Neo4j for retrieving and storing anomaly context.
"""

import asyncio
from neo4j import AsyncGraphDatabase
from typing import List, Dict, Any, Optional
from ..config import settings


class Neo4jRepository:
    """
    Repository for interacting with Neo4j database.
    
    Provides methods for retrieving query history, blocking chains, and storing anomalies.
    """
    
    def __init__(self):
        """Initialize the Neo4j repository."""
        self.driver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
    
    async def get_blocking_chain(self, query_hash: str) -> List[Dict[str, Any]]:
        """
        Retrieve blocking chain information for a query.
        
        Args:
            query_hash: Hash of the SQL query
            
        Returns:
            List of blocking relationship information
        """
        async with self.driver.session() as session:
            # Cypher query to find blocking relationships
            query = """
            MATCH (n)-[r:BLOCKS]->(m)
            WHERE n.query_hash = $query_hash OR m.query_hash = $query_hash
            RETURN r, n.query_hash as from_query, m.query_hash as to_query
            ORDER BY r.timestamp DESC
            LIMIT 10
            """
            
            result = await session.run(query, query_hash=query_hash)
            records = await result.fetch_all()
            
            return [
                {
                    'relationship': record['r'].values(),
                    'from_query': record['from_query'],
                    'to_query': record['to_query']
                }
                for record in records
            ]
    
    async def get_query_history(self, query_hash: str) -> Dict[str, Any]:
        """
        Retrieve historical information for a query.
        
        Args:
            query_hash: Hash of the SQL query
            
        Returns:
            Historical query information
        """
        async with self.driver.session() as session:
            # Cypher query to get query history
            query = """
            MATCH (q:Query {query_hash: $query_hash})
            OPTIONAL MATCH (q)-[:EXECUTED]->(e:Event)
            WITH q, collect(e) as events
            RETURN {
                query_hash: q.query_hash,
                execution_count: size(events),
                last_execution: max([e.timestamp for e in events]),
                avg_execution_time: avg([e.execution_time_ms for e in events])
            }
            """
            
            result = await session.run(query, query_hash=query_hash)
            record = await result.single()
            
            return record.data() if record else {}
    
    async def get_related_queries(self, query_hash: str) -> List[Dict[str, Any]]:
        """
        Retrieve related queries based on similarity or common patterns.
        
        Args:
            query_hash: Hash of the SQL query
            
        Returns:
            List of related query information
        """
        async with self.driver.session() as session:
            # Cypher query to find related queries (simplified example)
            query = """
            MATCH (q1:Query {query_hash: $query_hash})-[:SIMILAR]->(q2:Query)
            RETURN q2.query_hash, q2.execution_count, q2.avg_execution_time
            LIMIT 5
            """
            
            result = await session.run(query, query_hash=query_hash)
            records = await result.fetch_all()
            
            return [
                {
                    'query_hash': record['q2.query_hash'],
                    'execution_count': record['q2.execution_count'],
                    'avg_execution_time': record['q2.avg_execution_time']
                }
                for record in records
            ]
    
    async def store_anomaly_node(self, event: Dict[str, Any], recommendation: Dict[str, Any]):
        """
        Store an anomaly as a node in Neo4j.
        
        Args:
            event: Anomaly event data
            recommendation: AI recommendation data
        """
        async with self.driver.session() as session:
            # Create anomaly node
            query = """
            MERGE (a:Anomaly {
                event_id: $event_id,
                query_hash: $query_hash,
                database_name: $database_name
            })
            SET a.event_type = $event_type,
                a.anomaly_type = $anomaly_type,
                a.severity = $severity,
                a.timestamp = $timestamp,
                a.details = $details,
                a.fingerprint = $fingerprint,
                a.status = 'enriched'
            """
            
            await session.run(query, **event)
    
    async def store_relationship(self, from_hash: str, to_hash: str, rel_type: str):
        """
        Store a relationship between queries in Neo4j.
        
        Args:
            from_hash: Source query hash
            to_hash: Target query hash
            rel_type: Type of relationship
        """
        async with self.driver.session() as session:
            # Create relationship
            query = """
            MATCH (a:Query {query_hash: $from_hash}), (b:Query {query_hash: $to_hash})
            MERGE (a)-[r:{}]->(b)
            SET r.type = $rel_type
            """.format(rel_type)
            
            await session.run(query, from_hash=from_hash, to_hash=to_hash, rel_type=rel_type)
    
    async def close(self):
        """Close the Neo4j driver connection."""
        await self.driver.close()