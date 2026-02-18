"""
Claude AI service for the AI Agent.

Handles calling the Claude API to generate recommendations for SQL anomalies.
"""

import asyncio
import json
import aiohttp
from typing import Dict, Any, List
from anthropic import AsyncAnthropic
from anthropic.types import Message
import time
import re
from ..config import settings


class ClaudeService:
    """
    Service for interacting with the Claude AI API.
    
    Generates recommendations for SQL anomalies using Claude API.
    """
    
    def __init__(self):
        """Initialize the Claude service."""
        self.client = AsyncAnthropic(api_key=settings.claude_api_key)
    
    async def generate_recommendation(
        self, 
        event: Dict[str, Any], 
        blocking_chain: List[Dict[str, Any]], 
        similar_solutions: List[Dict[str, Any]], 
        query_history: Dict[str, Any], 
        related_queries: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate a recommendation for an SQL anomaly using Claude.
        
        Args:
            event: The SQL anomaly event
            blocking_chain: Blocking chain information
            similar_solutions: Similar solutions from Milvus
            query_history: Query history from Neo4j
            related_queries: Related queries from Neo4j
            
        Returns:
            Dictionary with recommendation data
        """
        # Construct the prompt for Claude
        prompt = self._construct_prompt(
            event, 
            blocking_chain, 
            similar_solutions, 
            query_history, 
            related_queries
        )
        
        max_retries = 3
        retry_delay = 1  # seconds
        
        for attempt in range(max_retries):
            try:
                # Call Claude API
                response: Message = await self.client.messages.create(
                    model=settings.claude_model,
                    max_tokens=1024,
                    temperature=0.7,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                
                # Parse Claude's response
                raw_text = response.content[0].text.strip()
                
                # Strip markdown fences if Claude adds them anyway
                if raw_text.startswith("```"):
                    raw_text = re.sub(r"```[a-z]*\n?", "", raw_text).strip("` \n")
                
                # Parse the JSON response
                recommendation_data = json.loads(raw_text)
                
                # Validate the required fields and set defaults if missing
                recommendation = {
                    "severity": recommendation_data.get("severity", "medium"),
                    "recommendation_type": recommendation_data.get("recommendation_type", "general"),
                    "description": recommendation_data.get("description", ""),
                    "sql_script": recommendation_data.get("sql_script", None),
                    "estimated_impact": recommendation_data.get("estimated_impact", "unknown"),
                    "confidence_score": recommendation_data.get("confidence_score", 0.5),
                    "root_cause": recommendation_data.get("root_cause", "undetermined"),
                }
                
                return recommendation
                    
            except (json.JSONDecodeError, Exception) as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Claude API error (attempt {attempt + 1}): {e}. Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    print(f"Failed to get recommendation from Claude after {max_retries} attempts: {e}")
                    # Return a default recommendation if all retries fail
                    return self._create_default_recommendation(event)
        
        # Should not reach here, but just in case
        return self._create_default_recommendation(event)
    
    def _construct_prompt(
        self, 
        event: Dict[str, Any], 
        blocking_chain: List[Dict[str, Any]], 
        similar_solutions: List[Dict[str, Any]], 
        query_history: Dict[str, Any], 
        related_queries: List[Dict[str, Any]]
    ) -> str:
        """
        Construct the prompt for Claude based on anomaly context.
        
        Args:
            event: The SQL anomaly event
            blocking_chain: Blocking chain information
            similar_solutions: Similar solutions from Milvus
            query_history: Query history from Neo4j
            related_queries: Related queries from Neo4j
            
        Returns:
            Formatted prompt for Claude
        """
        # Format the event data
        event_details = "\n".join([
            f"- Event Type: {event.get('event_type')}",
            f"- Anomaly Type: {event.get('anomaly_type')}",
            f"- Database: {event.get('database_name')}",
            f"- Query Hash: {event.get('query_hash')}",
            f"- Severity: {event.get('severity')}",
            f"- Timestamp: {event.get('timestamp')}",
        ])
        
        # Format raw metrics
        raw_metrics = event.get('raw_metrics', {})
        if raw_metrics:
            metrics_str = "\n".join([f"- {k}: {v}" for k, v in raw_metrics.items()])
            event_details += f"\n\nRaw Metrics:\n{metrics_str}"
        
        # Format blocking chain if available
        blocking_info = ""
        if blocking_chain:
            blocking_info = "\n\nBlocking Chain Analysis:\n"
            for chain in blocking_chain[:3]:  # Limit to 3 most recent
                blocking_info += f"- {chain}\n"
        
        # Format similar solutions if available
        similar_info = ""
        if similar_solutions:
            similar_info = "\n\nSimilar Solutions from History:\n"
            for solution in similar_solutions[:3]:  # Limit to 3 most relevant
                similar_info += f"- Event ID: {solution.get('event_id')}, "
                similar_info += f"Severity: {solution.get('severity')}\n"
        
        # Format query history if available
        history_info = ""
        if query_history:
            history_info = "\n\nQuery History:\n"
            for key, value in query_history.items():
                history_info += f"- {key}: {value}\n"
        
        # Format related queries if available
        related_info = ""
        if related_queries:
            related_info = "\n\nRelated Queries:\n"
            for query in related_queries[:3]:  # Limit to 3 most relevant
                related_info += f"- Query Hash: {query.get('query_hash')}\n"
        
        prompt = f"""
You are an expert SQL performance analyst and database administrator. 
Based on the following SQL anomaly event and its context, please provide a detailed recommendation.

EVENT DETAILS:
{event_details}

CONTEXT ANALYSIS:
{blocking_info}
{similar_info}
{history_info}
{related_info}

You must respond with only a valid JSON object. No explanation.
No markdown. No code fences. Only the raw JSON object.

The response must be valid JSON containing the following fields:

{{
  "severity": "critical" | "high" | "medium" | "low",
  "recommendation_type": "query_optimization" | "indexing" | "blocking_resolution" | "configuration" | "other",
  "description": "Detailed explanation of the issue and recommended solution",
  "sql_script": "Optional SQL script that could fix the issue (nullable)",
  "estimated_impact": "High" | "Medium" | "Low",
  "confidence_score": 0-100,
  "root_cause": "Explanation of the root cause of this issue"
}}

Instructions:
1. The JSON response must contain all fields listed above
2. The severity should match the event's severity level
3. The description should be comprehensive and actionable
4. If a SQL script is provided, it should be valid and safe to execute
5. The confidence score should reflect your certainty in the recommendation
6. The root_cause should be specific to this particular scenario
7. The estimated_impact should align with the severity and technical details

Provide only the JSON response, nothing else.
"""
        
        return prompt
    
    def _create_default_recommendation(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a default recommendation if Claude API fails.
        
        Args:
            event: The SQL anomaly event
            
        Returns:
            Default recommendation data
        """
        return {
            "severity": event.get("severity", "medium"),
            "recommendation_type": "other",
            "description": "Automated analysis suggests reviewing query performance and considering indexing strategies.",
            "sql_script": None,
            "estimated_impact": "Medium",
            "confidence_score": 60,
            "root_cause": "Unusual SQL behavior detected, requires manual investigation for exact cause."
        }