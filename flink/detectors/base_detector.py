"""
Base detector class for SQL anomaly detection.

This abstract base class defines the interface that all SQL anomaly detectors must implement.
Each detector consumes specific event types based on the event.dataset field.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import uuid
from datetime import datetime


class BaseDetector(ABC):
    """
    Abstract base class for SQL anomaly detectors.
    
    All detectors should extend this class and implement the detect method.
    Each detector processes events filtered by event.dataset field.
    """
    
    def __init__(self):
        """Initialize the base detector."""
        self.name = self.__class__.__name__
    
    @abstractmethod
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect anomalies in the provided event.
        
        Args:
            event: Dictionary representing the incoming event
            
        Returns:
            Dictionary with anomaly information if an anomaly is detected,
            None otherwise
        """
        pass
    
    def _common_fields(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract common fields from event that all detectors need.
        
        Args:
            event: Raw event dictionary
            
        Returns:
            Dictionary with common fields populated
        """
        return {
            'event_id': str(uuid.uuid4()),
            'event_type': self.name,
            'query_hash': event.get('query_hash', ''),
            'database_name': event.get('database_name', ''),
            'timestamp': event.get('timestamp', datetime.utcnow().isoformat()),
            'raw_metrics': event.get('metrics', {})
        }