"""
Extended Events Detector for SQL anomaly detection.

Detects specific extended events that indicate performance or security issues.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class ExtendedEventsDetector(BaseDetector):
    """
    Detector for extended events anomalies.
    
    This detector identifies specific extended events that indicate problems.
    """
    
    # Critical extended event types to watch for
    CRITICAL_EVENTS = [
        'sql_statement_completed',
        'rpc_completed',
        'attention',
        'blocked_process_report'
    ]
    
    # Thresholds for event frequency
    HIGH_EVENT_FREQUENCY = 100  # Events per minute
    
    def __init__(self):
        """Initialize the Extended Events Detector."""
        super().__init__()
        self.name = "ExtendedEventsDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect extended events anomalies.
        
        Args:
            event: Dictionary representing the extended events event
            
        Returns:
            Dictionary with anomaly information if extended events anomaly is detected,
            None otherwise
        """
        # Check if this is an extended events event
        if event.get('event_dataset') != 'mssql.xe_events':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        event_name = event.get('event_name', '')
        
        # Check for critical events
        if event_name in self.CRITICAL_EVENTS:
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'extended_event',
                'severity': 'critical' if event_name in ['blocked_process_report', 'attention'] else 'high',
                'details': {
                    'event_name': event_name,
                    'event_data': metrics.get('event_data', {}),
                    'critical_event': event_name in self.CRITICAL_EVENTS
                }
            }
        
        return None