"""
Shared Flink schema definitions for SQL anomalies.
"""

from typing import Dict, Any
from pyflink.common import Types
from pyflink.datastream import DataStream


# Define the schema for SQL anomaly events
ANOMALY_SCHEMA = {
    'event_id': Types.STRING(),
    'event_type': Types.STRING(),
    'query_hash': Types.STRING(),
    'database_name': Types.STRING(),
    'timestamp': Types.STRING(),  # ISO format string
    'raw_metrics': Types.MAP(Types.STRING(), Types.STRING()),  # JSON-like metrics
    'anomaly_type': Types.STRING(),
    'severity': Types.STRING(),
    'details': Types.MAP(Types.STRING(), Types.STRING()),  # JSON-like details
    'fingerprint': Types.STRING(),
    'embedding': Types.ARRAY(Types.DOUBLE())  # 384-dim embedding
}


def get_anomaly_schema() -> Dict[str, Any]:
    """
    Get the standardized schema for SQL anomaly events.
    
    Returns:
        Dictionary defining the anomaly event schema
    """
    return ANOMALY_SCHEMA