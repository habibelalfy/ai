"""
Flink embedding operator for SQL anomaly detection.

This operator generates sentence embeddings for SQL anomalies using
the all-MiniLM-L6-v2 model.
"""

from pyflink.datastream.functions import ProcessFunction
from pyflink.common.typeinfo import TypeInformation
from typing import Dict, Any
import numpy as np


class SQLAnomalyEmbeddingOperator(ProcessFunction):
    """
    Process function to generate embeddings for SQL anomalies.
    
    This operator loads the sentence transformer model once per TaskManager slot
    and uses it to encode SQL text into embeddings.
    """
    
    def __init__(self):
        """Initialize the embedding operator."""
        super().__init__()
        self.model = None  # Will be loaded in open()
    
    def open(self, runtime_context):
        """
        Initialize the embedding model.
        
        Called once per TaskManager slot when the operator is initialized.
        The model is loaded here to avoid serialization issues.
        
        Args:
            runtime_context: Runtime context from Flink
        """
        # Import inside open() to avoid serialization issues
        from sentence_transformers import SentenceTransformer
        
        # Load the all-MiniLM-L6-v2 model
        # This model is 384-dimensional as specified in the requirements
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def process_element(self, event: Dict[str, Any], ctx):
        """
        Process a single SQL anomaly event and generate its embedding.
        
        Args:
            event: Input SQL anomaly event
            ctx: Processing context
            
        Yields:
            Event with added embedding field
        """
        # Extract the SQL text from the event (adjust key name as needed)
        sql_text = event.get('sql_text', '') or event.get('query', '') or ''
        
        # Generate embedding if we have SQL text
        if sql_text:
            # Encode the SQL text to get embedding vector
            embedding_vector = self.model.encode(sql_text)
            
            # Convert numpy array to Python list for JSON serialization
            event['embedding'] = embedding_vector.tolist()
        else:
            # If no SQL text, create a zero vector embedding
            event['embedding'] = [0.0] * 384  # 384-dimensional zero vector
        
        # Yield the event with embedding
        yield event


# Alternative implementation if we want to use a more specific SQL context
class SQLAnomalyEmbeddingOperatorAlternative(ProcessFunction):
    """
    Alternative implementation that works with a more structured SQL context.
    """
    
    def __init__(self):
        """Initialize the embedding operator."""
        super().__init__()
        self.model = None  # Will be loaded in open()
    
    def open(self, runtime_context):
        """
        Initialize the embedding model.
        
        Called once per TaskManager slot when the operator is initialized.
        The model is loaded here to avoid serialization issues.
        
        Args:
            runtime_context: Runtime context from Flink
        """
        # Import inside open() to avoid serialization issues
        from sentence_transformers import SentenceTransformer
        
        # Load the all-MiniLM-L6-v2 model
        # This model is 384-dimensional as specified in the requirements
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def process_element(self, event: Dict[str, Any], ctx):
        """
        Process a single SQL anomaly event and generate its embedding.
        
        Args:
            event: Input SQL anomaly event
            ctx: Processing context
            
        Yields:
            Event with added embedding field
        """
        # Extract the SQL text from the event based on different possible keys
        sql_text = ''
        
        # Try different possible keys for SQL text
        for key in ['sql_text', 'query', 'sql', 'statement']:
            if key in event and event[key]:
                sql_text = event[key]
                break
        
        # Generate embedding if we have SQL text
        if sql_text:
            # Encode the SQL text to get embedding vector
            embedding_vector = self.model.encode(sql_text)
            
            # Convert numpy array to Python list for JSON serialization
            event['embedding'] = embedding_vector.tolist()
        else:
            # If no SQL text, create a zero vector embedding
            event['embedding'] = [0.0] * 384  # 384-dimensional zero vector
        
        # Yield the event with embedding
        yield event