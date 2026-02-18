"""
Query Performance Detector for SQL anomaly detection.

Detects slow queries based on execution time thresholds.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class QueryPerformanceDetector(BaseDetector):
    """
    Detector for slow query performance anomalies.
    
    This detector identifies queries that exceed performance thresholds.
    """
    
    # Thresholds for query performance detection
    SLOW_QUERY_THRESHOLD_MS = 5000  # 5 seconds
    HIGH_LOGICAL_READS = 100000     # 100K logical reads
    HIGH_PHYSICAL_READS = 10000     # 10K physical reads
    
    def __init__(self):
        """Initialize the Query Performance Detector."""
        super().__init__()
        self.name = "QueryPerformanceDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect slow query performance anomalies.
        
        Args:
            event: Dictionary representing the SQL query event
            
        Returns:
            Dictionary with anomaly information if a slow query is detected,
            None otherwise
        """
        # Check if this is a query event
        if event.get('event_dataset') != 'mssql.query':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Check for slow query based on execution time
        execution_time_ms = metrics.get('execution_time_ms', 0)
        logical_reads = metrics.get('logical_reads', 0)
        physical_reads = metrics.get('physical_reads', 0)
        
        # Check if any threshold is exceeded
        if (execution_time_ms >= self.SLOW_QUERY_THRESHOLD_MS or
            logical_reads >= self.HIGH_LOGICAL_READS or
            physical_reads >= self.HIGH_PHYSICAL_READS):
            
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'slow_query',
                'severity': 'high',
                'details': {
                    'execution_time_ms': execution_time_ms,
                    'logical_reads': logical_reads,
                    'physical_reads': physical_reads,
                    'thresholds': {
                        'slow_query_threshold_ms': self.SLOW_QUERY_THRESHOLD_MS,
                        'high_logical_reads': self.HIGH_LOGICAL_READS,
                        'high_physical_reads': self.HIGH_PHYSICAL_READS
                    }
                }
            }
        
        return None