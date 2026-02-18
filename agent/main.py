"""
Main entry point for the SQL AI Agent.

This script orchestrates the AI agent that processes SQL anomalies
from Kafka, enriches them with context from Neo4j, Milvus, and PostgreSQL,
generates recommendations using Claude, and stores results in Redis and databases.
"""

import asyncio
import logging
from typing import List, Dict, Any
from .config import settings
from .services.dedup_service import DedupService
from .services.claude_service import ClaudeService
from .services.kafka_service import KafkaService
from .repositories.neo4j_repository import Neo4jRepository
from .repositories.milvus_repository import MilvusRepository
from .repositories.postgres_repository import PostgresRepository


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def process_anomaly_event(event: Dict[str, Any]):
    """
    Process a single SQL anomaly event through the AI pipeline.
    
    Args:
        event: The SQL anomaly event dictionary
    """
    # Initialize services
    dedup_service = DedupService()
    claude_service = ClaudeService()
    kafka_service = KafkaService()
    neo4j_repo = Neo4jRepository()
    milvus_repo = MilvusRepository()
    postgres_repo = PostgresRepository()
    
    try:
        # Step 1: Check if this anomaly has been processed before (deduplication)
        cached = await dedup_service.check_duplicate(event["fingerprint"])
        if cached:
            logger.info(f"Duplicate detected for fingerprint: {event['fingerprint']}")
            await kafka_service.publish_enriched(event, cached)
            return
        
        # Step 2: Fetch contextual information in parallel
        tasks = [
            neo4j_repo.get_blocking_chain(event["query_hash"]),
            neo4j_repo.get_query_history(event["query_hash"]),
            neo4j_repo.get_related_queries(event["query_hash"]),
            milvus_repo.search_similar(event["embedding"], limit=5),
            postgres_repo.get_event_history(event["query_hash"], limit=10),
        ]
        
        blocking_chain, query_history, related_queries, \
        similar_solutions, event_history = await asyncio.gather(*tasks)
        
        # Step 3: Generate recommendation using Claude
        recommendation = await claude_service.generate_recommendation(
            event=event,
            blocking_chain=blocking_chain,
            similar_solutions=similar_solutions,
            query_history=query_history,
            related_queries=related_queries
        )
        
        # Step 4: Add recommendation to event
        event["recommendation"] = recommendation
        
        # Step 5: Cache in Redis
        await dedup_service.cache_enrichment(
            fingerprint=event["fingerprint"],
            recommendation=recommendation
        )
        
        # Step 6: Store in all databases
        await asyncio.gather(
            postgres_repo.save_event(event),
            neo4j_repo.save_event(event),
            milvus_repo.save_embedding(event)
        )
        
        # Step 7: Publish to Kafka
        await kafka_service.publish_enriched(event, recommendation)
        
        logger.info(f"Successfully processed anomaly: {event['event_id']}")
        
    except Exception as e:
        logger.error(f"Error processing anomaly {event.get('event_id', 'unknown')}: {e}")
        raise


async def main():
    """
    Main function to start the AI agent.
    
    This function sets up the Kafka consumer and starts processing events.
    """
    logger.info("Starting SQL AI Agent...")
    
    # Initialize services
    kafka_service = KafkaService()
    
    # Start consuming from Kafka
    try:
        await kafka_service.consume_anomalies(process_anomaly_event)
    except KeyboardInterrupt:
        logger.info("Shutting down SQL AI Agent...")
    except Exception as e:
        logger.error(f"Unexpected error in main loop: {e}")
        raise


if __name__ == "__main__":
    # Run the main async function
    asyncio.run(main())