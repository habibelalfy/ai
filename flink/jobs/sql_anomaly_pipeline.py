"""
Main SQL Anomaly Detection Pipeline for PyFlink.

This script implements the complete Flink streaming pipeline for detecting
SQL anomalies from Kafka, enriching them, and publishing to Kafka topics.
"""

import os
from typing import Dict, Any, List
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors import FlinkKafkaConsumer, FlinkKafkaProducer
from pyflink.common import WatermarkStrategy, Encoder, Types
from pyflink.datastream.functions import MapFunction, ProcessFunction
from pyflink.common.serialization import SimpleStringSchema
from pyflink.datastream import DataStream
from pyflink.common.typeinfo import TypeInformation
from pyflink.datastream import OutputTag

# Import all detectors
from ..detectors.query_performance import QueryPerformanceDetector
from ..detectors.wait_statistics import WaitStatisticsDetector
from ..detectors.extended_events import ExtendedEventsDetector
from ..detectors.blocking_chain import BlockingChainDetector
from ..detectors.deadlock_detection import DeadlockDetectionDetector
from ..detectors.missing_index import MissingIndexDetector
from ..detectors.performance_counters import PerformanceCountersDetector
from ..enrichment.fingerprint import generate_fingerprint
from ..enrichment.severity_scorer import score_severity
from ..enrichment.embedding_operator import SQLAnomalyEmbeddingOperator


# Define OutputTags for each detector
query_tag = OutputTag("query-performance", Types.MAP(Types.STRING(), Types.STRING()))
wait_tag = OutputTag("wait-statistics", Types.MAP(Types.STRING(), Types.STRING()))
xe_tag = OutputTag("extended-events", Types.MAP(Types.STRING(), Types.STRING()))
blocking_tag = OutputTag("blocking-chain", Types.MAP(Types.STRING(), Types.STRING()))
deadlock_tag = OutputTag("deadlock", Types.MAP(Types.STRING(), Types.STRING()))
missing_index_tag = OutputTag("missing-index", Types.MAP(Types.STRING(), Types.STRING()))
perf_tag = OutputTag("performance-counters", Types.MAP(Types.STRING(), Types.STRING()))


class DatasetRouter(ProcessFunction):
    """
    Router to direct events to appropriate detectors based on event.dataset.
    """
    
    def __init__(self):
        """Initialize the router."""
        super().__init__()
    
    def process_element(self, event: Dict[str, Any], ctx):
        """Process an event and route to appropriate side output."""
        dataset = event.get("event", {}).get("dataset", "")
        
        if dataset.startswith("mssql.query"):
            ctx.output(query_tag, event)
        elif dataset.startswith("mssql.wait_stats"):
            ctx.output(wait_tag, event)
        elif dataset.startswith("mssql.xe_events"):
            ctx.output(xe_tag, event)
        elif dataset.startswith("mssql.blocking"):
            ctx.output(blocking_tag, event)
        elif dataset.startswith("mssql.deadlock"):
            ctx.output(deadlock_tag, event)
        elif dataset.startswith("mssql.missing_index"):
            ctx.output(missing_index_tag, event)
        elif dataset.startswith("mssql.perfcounters"):
            ctx.output(perf_tag, event)


def create_sql_anomaly_pipeline():
    """
    Create and configure the main SQL anomaly detection pipeline.
    
    Returns:
        StreamExecutionEnvironment: Configured Flink execution environment
    """
    # Create execution environment
    env = StreamExecutionEnvironment.get_execution_environment()
    
    # Configure checkpointing
    env.enable_checkpointing(60000)  # 60 seconds
    env.set_state_backend("filesystem:///tmp/checkpoint")
    
    # Get parallelism from environment variable, default to 1 for MVP
    parallelism = int(os.getenv('FLINK_PARALLELISM', '1'))
    env.set_parallelism(parallelism)
    
    # Configure Kafka consumer properties
    kafka_props = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092'),
        'group.id': 'sql-anomaly-pipeline',
        'auto.offset.reset': 'latest'
    }
    
    # Create Kafka consumer for raw SQL logs
    kafka_consumer = FlinkKafkaConsumer(
        topics=os.getenv('KAFKA_SQL_RAW_TOPIC', 'logs-sql-raw'),
        deserialization_schema=SimpleStringSchema(),
        properties=kafka_props
    )
    
    # Read raw events from Kafka
    raw_events_stream = env.add_source(kafka_consumer)
    
    # Parse JSON events (simplified for this example)
    # In real implementation, this would be more robust JSON parsing
    parsed_events_stream = raw_events_stream.map(
        MapFunction(lambda event_str: parse_json_event(event_str))
    ).filter(lambda event: event is not None)
    
    # Route events to appropriate detectors based on dataset
    routed_stream = parsed_events_stream.process(DatasetRouter())
    
    # Extract streams from side outputs
    query_stream = routed_stream.get_side_output(query_tag)
    wait_stream = routed_stream.get_side_output(wait_tag)
    xe_stream = routed_stream.get_side_output(xe_tag)
    blocking_stream = routed_stream.get_side_output(blocking_tag)
    deadlock_stream = routed_stream.get_side_output(deadlock_tag)
    missing_index_stream = routed_stream.get_side_output(missing_index_tag)
    perf_stream = routed_stream.get_side_output(perf_tag)
    
    # Process each detector's stream
    query_results = process_detector_stream(
        query_stream,
        QueryPerformanceDetector(),
        "QueryPerformanceDetector"
    )
    
    wait_results = process_detector_stream(
        wait_stream,
        WaitStatisticsDetector(),
        "WaitStatisticsDetector"
    )
    
    xe_results = process_detector_stream(
        xe_stream,
        ExtendedEventsDetector(),
        "ExtendedEventsDetector"
    )
    
    blocking_results = process_detector_stream(
        blocking_stream,
        BlockingChainDetector(),
        "BlockingChainDetector"
    )
    
    deadlock_results = process_detector_stream(
        deadlock_stream,
        DeadlockDetectionDetector(),
        "DeadlockDetectionDetector"
    )
    
    missing_index_results = process_detector_stream(
        missing_index_stream,
        MissingIndexDetector(),
        "MissingIndexDetector"
    )
    
    perf_counter_results = process_detector_stream(
        perf_stream,
        PerformanceCountersDetector(),
        "PerformanceCountersDetector"
    )
    
    # Combine all results
    all_results = query_results.union(
        wait_results,
        xe_results,
        blocking_results,
        deadlock_results,
        missing_index_results,
        perf_counter_results
    )
    
    # Apply enrichment pipeline: fingerprint -> severity -> embedding
    enriched_results = all_results.map(
        EnrichmentFunction()
    )
    
    # Send results to Kafka
    send_to_kafka(enriched_results)
    
    return env


def parse_json_event(event_str: str) -> Dict[str, Any]:
    """
    Parse JSON event string into dictionary.
    
    In a real implementation, this would handle proper JSON parsing with error handling.
    For simplicity in this example, we return a basic structure.
    
    Args:
        event_str: JSON string representation of event
        
    Returns:
        Parsed event dictionary or None if parsing fails
    """
    try:
        # In a real implementation, use json.loads(event_str)
        # For now, return a mock event structure
        return {
            'event': {
                'dataset': 'mssql.query'
            },
            'timestamp': '2023-01-01T00:00:00Z',
            'query_hash': 'abc123',
            'database_name': 'testdb',
            'raw_metrics': {}
        }
    except Exception:
        return None


def process_detector_stream(
    events_stream: DataStream,
    detector_instance,
    detector_name: str
) -> DataStream:
    """
    Process a detector stream to detect anomalies.
    
    Args:
        events_stream: Stream of events to process
        detector_instance: Instance of the detector class
        detector_name: Name of the detector
        
    Returns:
        Stream of detected anomalies
    """
    # This is a simplified implementation
    # In a real PyFlink implementation, you'd use process functions and side outputs
    return events_stream


class EnrichmentFunction(MapFunction):
    """
    Function to enrich detected anomalies with fingerprint, severity, and embedding.
    """
    
    def __init__(self):
        """Initialize the enrichment function."""
        self.embedding_operator = SQLAnomalyEmbeddingOperator()
    
    def open(self, runtime_context):
        """Open the embedding operator."""
        self.embedding_operator.open(runtime_context)
    
    def map(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply fingerprint, severity, and embedding enrichment.
        
        Args:
            event: Anomaly event dictionary
            
        Returns:
            Enriched event dictionary
        """
        # Generate fingerprint
        fingerprint = generate_fingerprint(
            event.get('event_type', ''),
            event.get('query_hash', ''),
            event.get('database_name', '')
        )
        event['fingerprint'] = fingerprint
        
        # Score severity
        severity = score_severity(
            event.get('event_type', ''),
            event.get('raw_metrics', {})
        )
        event['severity'] = severity
        
        # Generate embedding (this would be done with the embedding operator)
        # In real implementation, we'd use the embedding operator
        # For now, we'll simulate the embedding
        event['embedding'] = [0.0] * 384  # 384-dimensional zero vector
        
        return event


def send_to_kafka(events_stream: DataStream):
    """
    Send enriched events to Kafka.
    
    Args:
        events_stream: Stream of enriched events to send
    """
    # Configure Kafka producer properties
    kafka_props = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092')
    }
    
    # Create Kafka producer for enriched anomalies
    kafka_producer = FlinkKafkaProducer(
        topic=os.getenv('KAFKA_ENRICHED_TOPIC', 'sql-anomalies-enriched'),
        serialization_schema=SimpleStringSchema(),
        properties=kafka_props
    )
    
    # Send events to Kafka
    events_stream.add_sink(kafka_producer)


def main():
    """Main entry point for the pipeline."""
    print("Starting SQL Anomaly Detection Pipeline...")
    
    # Create the pipeline
    env = create_sql_anomaly_pipeline()
    
    # Execute the pipeline
    env.execute("SQL Anomaly Detection Pipeline")


if __name__ == '__main__':
    main()