"""
Configuration settings for the SQL AI Agent.

Loads environment variables and provides typed configuration.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings with type hints and defaults.
    """
    
    # Claude
    claude_model: str = "claude-sonnet-4-6"
    claude_api_key: str
    
    # Kafka
    kafka_bootstrap_servers: str
    kafka_consumer_topic: str = "sql-anomalies"
    kafka_producer_topic: str = "sql-anomalies-enriched"
    kafka_consumer_group: str = "sql-ai-agent"
    
    # Redis
    redis_host: str
    redis_port: int = 6379
    cache_ttl_critical: int = 900    # 15 minutes
    cache_ttl_high: int = 1800       # 30 minutes
    cache_ttl_medium: int = 3600     # 1 hour
    cache_ttl_low: int = 14400       # 4 hours
    
    # Neo4j
    neo4j_uri: str
    neo4j_user: str = "neo4j"
    neo4j_password: str
    
    # Milvus
    milvus_host: str
    milvus_port: int = 19530
    milvus_collection: str = "sql_anomaly_embeddings"
    
    # PostgreSQL
    postgres_uri: str
    
    # Agent
    agent_workers: int = 3
    
    class Config:
        env_file = ".env"


# Create a global settings instance
settings = Settings()