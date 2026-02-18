"""
Blocking Chain Detector for SQL anomaly detection.

Detects blocking chains that indicate database contention issues.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class BlockingChainDetector(BaseDetector):
    """
    Detector for blocking chain anomalies.
    
    This detector identifies blocking chains that can lead to performance degradation.
    """
    
    # Thresholds for blocking detection
    BLOCKING_DURATION_THRESHOLD_MS = 5000   # 5 seconds
    BLOCKING_CHAIN_LENGTH_THRESHOLD = 5     # 5 queries in chain
    BLOCKING_SESSION_COUNT_THRESHOLD = 10   # 10 sessions blocked
    
    def __init__(self):
        """Initialize the Blocking Chain Detector."""
        super().__init__()
        self.name = "BlockingChainDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect blocking chain anomalies.
        
        Args:
            event: Dictionary representing the blocking chain event
            
        Returns:
            Dictionary with anomaly information if blocking chain anomaly is detected,
            None otherwise
        """
        # Check if this is a blocking event
        if event.get('event_dataset') != 'mssql.blocking':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Check for blocking indicators
        blocking_duration_ms = metrics.get('blocking_duration_ms', 0)
        blocking_chain_length = metrics.get('blocking_chain_length', 0)
        blocked_session_count = metrics.get('blocked_session_count', 0)
        
        # Check if any threshold is exceeded
        if (blocking_duration_ms >= self.BLOCKING_DURATION_THRESHOLD_MS or
            blocking_chain_length >= self.BLOCKING_CHAIN_LENGTH_THRESHOLD or
            blocked_session_count >= self.BLOCKING_SESSION_COUNT_THRESHOLD):
            
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'blocking_chain',
                'severity': 'critical' if blocking_duration_ms >= 10000 else 'high',
                'details': {
                    'blocking_duration_ms': blocking_duration_ms,
                    'blocking_chain_length': blocking_chain_length,
                    'blocked_session_count': blocked_session_count,
                    'thresholds': {
                        'blocking_duration_threshold_ms': self.BLOCKING_DURATION_THRESHOLD_MS,
                        'blocking_chain_length_threshold': self.BLOCKING_CHAIN_LENGTH_THRESHOLD,
                        'blocked_session_count_threshold': self.BLOCKING_SESSION_COUNT_THRESHOLD
                    }
                }
            }
        
        return None