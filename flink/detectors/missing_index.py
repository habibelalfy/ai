"""
Missing Index Detector for SQL anomaly detection.

Detects queries that could benefit from missing index recommendations.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class MissingIndexDetector(BaseDetector):
    """
    Detector for missing index anomalies.
    
    This detector identifies queries that could benefit from missing index recommendations.
    """
    
    # Thresholds for missing index detection
    HIGH_ESTIMATED_IMPACT = 75  # 75% estimated improvement
    HIGH_SELECTIVITY = 90       # 90% selectivity
    
    def __init__(self):
        """Initialize the Missing Index Detector."""
        super().__init__()
        self.name = "MissingIndexDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect missing index anomalies.
        
        Args:
            event: Dictionary representing the missing index event
            
        Returns:
            Dictionary with anomaly information if missing index anomaly is detected,
            None otherwise
        """
        # Check if this is a missing index event
        if event.get('event_dataset') != 'mssql.missing_index':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Check for significant missing index opportunities
        estimated_impact = metrics.get('estimated_impact_percent', 0)
        selectivity = metrics.get('selectivity_percent', 0)
        
        # Check if any threshold is exceeded
        if (estimated_impact >= self.HIGH_ESTIMATED_IMPACT or
            selectivity >= self.HIGH_SELECTIVITY):
            
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'missing_index',
                'severity': 'medium' if estimated_impact >= 90 else 'high',
                'details': {
                    'estimated_impact_percent': estimated_impact,
                    'selectivity_percent': selectivity,
                    'missing_index_recommendation': metrics.get('recommendation', ''),
                    'thresholds': {
                        'high_estimated_impact': self.HIGH_ESTIMATED_IMPACT,
                        'high_selectivity': self.HIGH_SELECTIVITY
                    }
                }
            }
        
        return None