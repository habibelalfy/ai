"""
Severity scorer for SQL anomalies.

Scores anomalies based on rule-based thresholds to categorize them by severity.
"""

from typing import Dict, Any, Literal
from enum import Enum


# Define severity levels
SeverityLevel = Literal["critical", "high", "medium", "low"]


# Configuration for severity scoring per detector type
SEVERITY_RULES = {
    'QueryPerformanceDetector': {
        'execution_time_ms': [
            {'threshold': 10000, 'severity': 'critical'},
            {'threshold': 5000, 'severity': 'high'},
            {'threshold': 1000, 'severity': 'medium'}
        ],
        'logical_reads': [
            {'threshold': 1000000, 'severity': 'critical'},
            {'threshold': 100000, 'severity': 'high'},
            {'threshold': 10000, 'severity': 'medium'}
        ],
        'physical_reads': [
            {'threshold': 100000, 'severity': 'critical'},
            {'threshold': 10000, 'severity': 'high'},
            {'threshold': 1000, 'severity': 'medium'}
        ]
    },
    'WaitStatisticsDetector': {
        'wait_time_ms': [
            {'threshold': 30000, 'severity': 'critical'},
            {'threshold': 10000, 'severity': 'high'},
            {'threshold': 5000, 'severity': 'medium'}
        ],
        'wait_count': [
            {'threshold': 1000, 'severity': 'critical'},
            {'threshold': 100, 'severity': 'high'},
            {'threshold': 10, 'severity': 'medium'}
        ]
    },
    'ExtendedEventsDetector': {
        'event_name': {
            'blocked_process_report': 'critical',
            'attention': 'critical',
            'sql_statement_completed': 'medium',
            'rpc_completed': 'low'
        }
    },
    'BlockingChainDetector': {
        'blocking_duration_ms': [
            {'threshold': 30000, 'severity': 'critical'},
            {'threshold': 10000, 'severity': 'high'},
            {'threshold': 5000, 'severity': 'medium'}
        ],
        'blocking_chain_length': [
            {'threshold': 10, 'severity': 'critical'},
            {'threshold': 5, 'severity': 'high'},
            {'threshold': 3, 'severity': 'medium'}
        ]
    },
    'DeadlockDetectionDetector': {
        'deadlock_id': {'exists': 'critical'}
    },
    'MissingIndexDetector': {
        'estimated_impact_percent': [
            {'threshold': 90, 'severity': 'critical'},
            {'threshold': 75, 'severity': 'high'},
            {'threshold': 50, 'severity': 'medium'}
        ]
    },
    'PerformanceCountersDetector': {
        'cpu_utilization_percent': [
            {'threshold': 95, 'severity': 'critical'},
            {'threshold': 85, 'severity': 'high'},
            {'threshold': 80, 'severity': 'medium'}
        ],
        'memory_usage_percent': [
            {'threshold': 95, 'severity': 'critical'},
            {'threshold': 90, 'severity': 'high'},
            {'threshold': 85, 'severity': 'medium'}
        ]
    }
}


def score_severity(detector_name: str, metrics: Dict[str, Any]) -> SeverityLevel:
    """
    Score the severity of an anomaly based on detector type and metrics.
    
    Args:
        detector_name: Name of the detector that generated the anomaly
        metrics: Metrics dictionary from the anomaly event
        
    Returns:
        Severity level: 'critical', 'high', 'medium', or 'low'
    """
    # Default to medium severity if no rules defined
    if detector_name not in SEVERITY_RULES:
        return "medium"
    
    rules = SEVERITY_RULES[detector_name]
    
    # Handle specific detector logic
    if detector_name == 'ExtendedEventsDetector':
        event_name = metrics.get('event_name', '')
        if event_name in rules['event_name']:
            return rules['event_name'][event_name]
    
    elif detector_name == 'DeadlockDetectionDetector':
        # Deadlocks are always critical
        return "critical"
    
    # For other detectors, check numeric thresholds
    max_severity = "low"
    
    # Check all applicable metrics
    for metric_name, thresholds in rules.items():
        if isinstance(thresholds, list):  # Numeric thresholds
            metric_value = metrics.get(metric_name, 0)
            for threshold_rule in thresholds:
                if metric_value >= threshold_rule['threshold']:
                    severity = threshold_rule['severity']
                    # Update maximum severity
                    if _severity_rank(severity) > _severity_rank(max_severity):
                        max_severity = severity
        elif isinstance(thresholds, dict):  # Special handling for event_name
            continue  # Already handled above
    
    return max_severity


def _severity_rank(severity: SeverityLevel) -> int:
    """
    Convert severity level to rank for comparison.
    
    Args:
        severity: Severity level
        
    Returns:
        Integer rank (critical=3, high=2, medium=1, low=0)
    """
    severity_ranks = {
        "low": 0,
        "medium": 1,
        "high": 2,
        "critical": 3
    }
    return severity_ranks.get(severity, 1)