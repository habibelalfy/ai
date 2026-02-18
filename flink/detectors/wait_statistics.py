"""
Wait Statistics Detector for SQL anomaly detection.

Detects unusual wait times that indicate performance bottlenecks.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class WaitStatisticsDetector(BaseDetector):
    """
    Detector for wait statistics anomalies.
    
    This detector identifies unusual wait times that indicate performance bottlenecks.
    """
    
    # Thresholds for wait statistics detection
    HIGH_WAIT_TIME_MS = 10000    # 10 seconds
    HIGH_WAIT_COUNT = 100       # 100 waits
    HIGH_SIGNAL_WAIT_PERCENTAGE = 50  # 50% signal waits
    
    def __init__(self):
        """Initialize the Wait Statistics Detector."""
        super().__init__()
        self.name = "WaitStatisticsDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect wait statistics anomalies.
        
        Args:
            event: Dictionary representing the wait statistics event
            
        Returns:
            Dictionary with anomaly information if wait stats anomaly is detected,
            None otherwise
        """
        # Check if this is a wait stats event
        if event.get('event_dataset') != 'mssql.wait_stats':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Check for problematic wait statistics
        wait_time_ms = metrics.get('wait_time_ms', 0)
        wait_count = metrics.get('wait_count', 0)
        signal_wait_percentage = metrics.get('signal_wait_percentage', 0)
        
        # Check if any threshold is exceeded
        if (wait_time_ms >= self.HIGH_WAIT_TIME_MS or
            wait_count >= self.HIGH_WAIT_COUNT or
            signal_wait_percentage >= self.HIGH_SIGNAL_WAIT_PERCENTAGE):
            
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'wait_statistics',
                'severity': 'high',
                'details': {
                    'wait_time_ms': wait_time_ms,
                    'wait_count': wait_count,
                    'signal_wait_percentage': signal_wait_percentage,
                    'thresholds': {
                        'high_wait_time_ms': self.HIGH_WAIT_TIME_MS,
                        'high_wait_count': self.HIGH_WAIT_COUNT,
                        'high_signal_wait_percentage': self.HIGH_SIGNAL_WAIT_PERCENTAGE
                    }
                }
            }
        
        return None