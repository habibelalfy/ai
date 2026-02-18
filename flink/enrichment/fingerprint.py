"""
Fingerprint generator for SQL anomalies.

Generates SHA-256 fingerprints to identify unique anomalies for deduplication.
"""

import hashlib
from typing import Dict, Any


def generate_fingerprint(event_type: str, query_hash: str, database_name: str) -> str:
    """
    Generate a SHA-256 fingerprint for an anomaly event.
    
    The fingerprint is calculated from the combination of:
    - event_type
    - query_hash
    - database_name
    
    This ensures that identical anomalies from the same database are identified consistently.
    
    Args:
        event_type: Type of anomaly event
        query_hash: Hash of the SQL query
        database_name: Name of the database
        
    Returns:
        SHA-256 hex digest of the fingerprint
    """
    # Combine the key elements for fingerprinting
    fingerprint_string = f"{event_type}:{query_hash}:{database_name}"
    
    # Generate SHA-256 hash
    fingerprint = hashlib.sha256(fingerprint_string.encode('utf-8')).hexdigest()
    
    return fingerprint