"""
Deadlock Detection Detector for SQL anomaly detection.

Detects deadlock occurrences that can severely impact database performance.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class DeadlockDetectionDetector(BaseDetector):
    """
    Detector for deadlock anomalies.
    
    This detector identifies deadlock occurrences that can severely impact database performance.
    """
    
    def __init__(self):
        """Initialize the Deadlock Detection Detector."""
        super().__init__()
        self.name = "DeadlockDetectionDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect deadlock anomalies.
        
        Args:
            event: Dictionary representing the deadlock event
            
        Returns:
            Dictionary with anomaly information if deadlock is detected,
            None otherwise
        """
        # Check if this is a deadlock event
        if event.get('event_dataset') != 'mssql.deadlock':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Deadlocks are always critical issues
        # Just verify we have the essential deadlock information
        if 'deadlock_graph' in metrics or 'deadlock_id' in metrics:
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'deadlock',
                'severity': 'critical',
                'details': {
                    'deadlock_id': metrics.get('deadlock_id', ''),
                    'deadlock_graph': metrics.get('deadlock_graph', ''),
                    'victim_process_id': metrics.get('victim_process_id', ''),
                    'deadlock_data': metrics
                }
            }
        
        return None