import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useWebSocket } from '../hooks/useWebSocket';
import { AnomalyEvent } from '../types';

interface EventDetailProps {
  eventId?: string;
}

const EventDetail: React.FC<EventDetailProps> = ({ eventId }) => {
  const { id } = useParams<{ id: string }>();
  const [event, setEvent] = useState<AnomalyEvent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Get the event ID from URL params or prop
  const eventIdToFetch = id || eventId;

  // Simulated WebSocket subscription
  useWebSocket(`ws://localhost:8000/ws/events/${eventIdToFetch}`);

  useEffect(() => {
    if (!eventIdToFetch) {
      setError('No event ID provided');
      setLoading(false);
      return;
    }

    // Simulated fetch from API
    const fetchEvent = async () => {
      try {
        setLoading(true);
        // In a real app, this would be an API call
        // const response = await fetch(`/api/events/${eventIdToFetch}`);
        // const eventData = await response.json();
        // setEvent(eventData);
        
        // Mock data for demonstration
        setEvent({
          event_id: eventIdToFetch,
          event_type: 'QueryPerformance',
          query_hash: 'abc123def456',
          database_name: 'ProductionDB',
          timestamp: '2023-01-01T00:00:00Z',
          severity: 'high',
          raw_metrics: {
            duration_ms: 5000,
            cpu_percent: 95,
            memory_mb: 1024
          },
          fingerprint: 'sha256:abcdef123456',
          embedding: Array(384).fill(0.0),
          recommendation: {
            severity: 'high',
            recommendation_type: 'query_optimization',
            description: 'Query optimization needed for better performance',
            sql_script: 'SELECT * FROM table WHERE condition = ?',
            estimated_impact: 'High',
            confidence_score: 90,
            root_cause: 'Missing index on WHERE clause column'
          },
          processed_at: '2023-01-01T00:01:00Z'
        });
        setLoading(false);
      } catch (err) {
        setError('Failed to fetch event details');
        setLoading(false);
      }
    };

    fetchEvent();
  }, [eventIdToFetch]);

  if (loading) {
    return <div className="p-4">Loading event details...</div>;
  }

  if (error) {
    return <div className="p-4 text-red-500">{error}</div>;
  }

  if (!event) {
    return <div className="p-4">Event not found</div>;
  }

  return (
    <div className="p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-4">Event Details</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div>
          <h3 className="font-semibold text-gray-700">Event ID</h3>
          <p>{event.event_id}</p>
        </div>
        <div>
          <h3 className="font-semibold text-gray-700">Type</h3>
          <p>{event.event_type}</p>
        </div>
        <div>
          <h3 className="font-semibold text-gray-700">Database</h3>
          <p>{event.database_name}</p>
        </div>
        <div>
          <h3 className="font-semibold text-gray-700">Severity</h3>
          <span className={`px-2 py-1 rounded-full text-xs ${
            event.severity === 'critical' ? 'bg-red-100 text-red-800' :
            event.severity === 'high' ? 'bg-orange-100 text-orange-800' :
            event.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' :
            'bg-green-100 text-green-800'
          }`}>
            {event.severity.toUpperCase()}
          </span>
        </div>
        <div>
          <h3 className="font-semibold text-gray-700">Timestamp</h3>
          <p>{new Date(event.timestamp).toLocaleString()}</p>
        </div>
        <div>
          <h3 className="font-semibold text-gray-700">Processed At</h3>
          <p>{new Date(event.processed_at).toLocaleString()}</p>
        </div>
      </div>

      <div className="mb-6">
        <h3 className="font-semibold text-gray-700 mb-2">Metrics</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
          {Object.entries(event.raw_metrics).map(([key, value]) => (
            <div key={key} className="bg-gray-50 p-2 rounded">
              <p className="text-sm text-gray-500">{key}</p>
              <p className="font-medium">{value}</p>
            </div>
          ))}
        </div>
      </div>

      {event.recommendation && (
        <div className="border border-gray-200 rounded-lg p-4 mb-6">
          <h3 className="font-semibold text-gray-700 mb-2">Recommendation</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h4 className="font-medium text-gray-700">Description</h4>
              <p>{event.recommendation.description}</p>
            </div>
            <div>
              <h4 className="font-medium text-gray-700">Root Cause</h4>
              <p>{event.recommendation.root_cause}</p>
            </div>
            <div>
              <h4 className="font-medium text-gray-700">Impact</h4>
              <span className={`px-2 py-1 rounded-full text-xs ${
                event.recommendation.estimated_impact === 'High' ? 'bg-red-100 text-red-800' :
                event.recommendation.estimated_impact === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                'bg-green-100 text-green-800'
              }`}>
                {event.recommendation.estimated_impact}
              </span>
            </div>
            <div>
              <h4 className="font-medium text-gray-700">Confidence</h4>
              <p>{event.recommendation.confidence_score}%</p>
            </div>
          </div>
          
          {event.recommendation.sql_script && (
            <div className="mt-4">
              <h4 className="font-medium text-gray-700">Recommended SQL Script</h4>
              <pre className="bg-gray-100 p-3 rounded overflow-x-auto text-sm">
                {event.recommendation.sql_script}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default EventDetail;