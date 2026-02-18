"""
Configuration settings for the Dashboard backend.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class DashboardSettings(BaseSettings):
    """
    Settings for the Dashboard backend.
    
    Loads configuration from environment variables with defaults.
    """
    
    # Kafka settings
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_enriched_topic: str = "sql-anomalies-enriched"
    kafka_group_id: str = "sql-dashboard-consumer"
    
    # Neo4j settings
    neo4j_uri: str = "bolt://neo4j:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password123"
    
    # Milvus settings
    milvus_host: str = "milvus"
    milvus_port: int = 19530
    milvus_collection: str = "sql_anomaly_embeddings"
    
    # PostgreSQL settings
    postgres_host: str = "postgresql"
    postgres_port: int = 5432
    postgres_db: str = "sql_ai_platform"
    postgres_user: str = "postgres"
    postgres_password: str = "password123"
    
    # API settings
    api_prefix: str = "/api"
    debug: bool = False
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = DashboardSettings()