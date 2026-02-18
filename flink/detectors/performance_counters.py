"""
Performance Counters Detector for SQL anomaly detection.

Detects unusual performance counter readings that indicate system stress.
"""

from typing import Optional, Dict, Any
from .base_detector import BaseDetector


class PerformanceCountersDetector(BaseDetector):
    """
    Detector for performance counter anomalies.
    
    This detector monitors system performance counters for signs of stress.
    """
    
    # Thresholds for performance counter detection
    HIGH_CPU_UTILIZATION = 80   # 80% CPU utilization
    HIGH_MEMORY_USAGE = 85      # 85% memory usage
    HIGH_PAGE_FAULTS_PER_SECOND = 1000  # 1000 page faults/sec
    HIGH_DISK_QUEUE_LENGTH = 10 # Disk queue length > 10
    
    def __init__(self):
        """Initialize the Performance Counters Detector."""
        super().__init__()
        self.name = "PerformanceCountersDetector"
    
    def detect(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect performance counter anomalies.
        
        Args:
            event: Dictionary representing the performance counter event
            
        Returns:
            Dictionary with anomaly information if performance counter anomaly is detected,
            None otherwise
        """
        # Check if this is a performance counter event
        if event.get('event_dataset') != 'mssql.perfcounters':
            return None
        
        # Get raw metrics
        metrics = event.get('metrics', {})
        
        # Check for performance counter thresholds
        cpu_utilization = metrics.get('cpu_utilization_percent', 0)
        memory_usage = metrics.get('memory_usage_percent', 0)
        page_faults_per_sec = metrics.get('page_faults_per_second', 0)
        disk_queue_length = metrics.get('disk_queue_length', 0)
        
        # Check if any threshold is exceeded
        if (cpu_utilization >= self.HIGH_CPU_UTILIZATION or
            memory_usage >= self.HIGH_MEMORY_USAGE or
            page_faults_per_sec >= self.HIGH_PAGE_FAULTS_PER_SECOND or
            disk_queue_length >= self.HIGH_DISK_QUEUE_LENGTH):
            
            # Create anomaly report
            common_fields = self._common_fields(event)
            return {
                **common_fields,
                'anomaly_type': 'performance_counter',
                'severity': 'high' if cpu_utilization >= 90 else 'medium',
                'details': {
                    'cpu_utilization_percent': cpu_utilization,
                    'memory_usage_percent': memory_usage,
                    'page_faults_per_second': page_faults_per_sec,
                    'disk_queue_length': disk_queue_length,
                    'thresholds': {
                        'high_cpu_utilization': self.HIGH_CPU_UTILIZATION,
                        'high_memory_usage': self.HIGH_MEMORY_USAGE,
                        'high_page_faults_per_second': self.HIGH_PAGE_FAULTS_PER_SECOND,
                        'high_disk_queue_length': self.HIGH_DISK_QUEUE_LENGTH
                    }
                }
            }
        
        return None