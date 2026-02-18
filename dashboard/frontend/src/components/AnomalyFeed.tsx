/**
 * Anomaly Feed Component - displays recent SQL anomalies in a table
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { SQLEvent } from '../types';
import useWebSocket from '../hooks/useWebSocket';

const AnomalyFeed = ({ onSelectEvent }) => {
  const [events, setEvents] = useState<SQLEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    eventType: '',
    severity: '',
    search: ''
  });
  
  const { lastMessage, connectionStatus } = useWebSocket('ws://localhost:8000/ws/events');

  // Load events from API
  useEffect(() => {
    const loadEvents = async () => {
      try {
        setLoading(true);
        const data = await apiClient.getRecentEvents(50, filters.eventType, filters.severity, filters.search);
        setEvents(data);
        setError(null);
      } catch (err) {
        setError('Failed to load events');
        console.error('Error loading events:', err);
      } finally {
        setLoading(false);
      }
    };

    loadEvents();
  }, [filters]);

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage && lastMessage.type === 'anomaly_enriched') {
      // Prepend new event to top of list
      const newEvent = lastMessage.data;
      setEvents(prevEvents => {
        // Remove if already exists (avoid duplicates)
        const filteredEvents = prevEvents.filter(e => e.event_id !== newEvent.event_id);
        // Add new event at beginning
        return [newEvent, ...filteredEvents];
      });
    }
  }, [lastMessage]);

  const handleFilterChange = (field: string, value: string) => {
    setFilters(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleRowClick = (eventId: string) => {
    onSelectEvent(eventId);
    // Navigate to event detail page
    // Note: In a real implementation, this would be handled by the router
  };

  const renderSeverityBadge = (severity: string) => {
    const severityClasses = {
      critical: 'badge badge-critical',
      high: 'badge badge-high',
      medium: 'badge badge-medium',
      low: 'badge badge-low'
    };
    
    return (
      <span className={severityClasses[severity as keyof typeof severityClasses] || 'badge'}>
        {severity}
      </span>
    );
  };

  if (loading) {
    return <div className="card">Loading...</div>;
  }

  if (error) {
    return (
      <div className="card">
        <div className="alert alert-danger">{error}</div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="flex justify-between align-center mb-4">
        <h2>SQL Anomalies Feed</h2>
        <div className="flex items-center">
          <span className={`connection-status ${connectionStatus}`}></span>
          <span>{connectionStatus.charAt(0).toUpperCase() + connectionStatus.slice(1)}</span>
        </div>
      </div>
      
      {/* Filters */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
        <div>
          <label className="form-label">Event Type</label>
          <select 
            className="form-control"
            value={filters.eventType}
            onChange={(e) => handleFilterChange('eventType', e.target.value)}
          >
            <option value="">All Types</option>
            <option value="mssql.query">Query</option>
            <option value="mssql.wait_stats">Wait Stats</option>
            <option value="mssql.xe_events">Extended Events</option>
            <option value="mssql.blocking">Blocking</option>
            <option value="mssql.deadlock">Deadlock</option>
            <option value="mssql.missing_index">Missing Index</option>
            <option value="mssql.perfcounters">Performance Counters</option>
          </select>
        </div>
        
        <div>
          <label className="form-label">Severity</label>
          <select 
            className="form-control"
            value={filters.severity}
            onChange={(e) => handleFilterChange('severity', e.target.value)}
          >
            <option value="">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
        
        <div className="md:col-span-2">
          <label className="form-label">Search</label>
          <input
            type="text"
            className="form-control"
            placeholder="Search by query hash or database..."
            value={filters.search}
            onChange={(e) => handleFilterChange('search', e.target.value)}
          />
        </div>
      </div>
      
      {/* Anomalies Table */}
      <div className="overflow-x-auto">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Event Type</th>
              <th>Database</th>
              <th>Query Hash</th>
              <th>Severity</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {events.map((event) => (
              <tr 
                key={event.event_id} 
                className="cursor-pointer hover:bg-gray-100"
                onClick={() => handleRowClick(event.event_id)}
              >
                <td>{new Date(event.timestamp).toLocaleString()}</td>
                <td>{event.event_type}</td>
                <td>{event.database_name}</td>
                <td className="font-mono text-xs truncate max-w-xs">{event.query_hash}</td>
                <td>{renderSeverityBadge(event.severity)}</td>
                <td>{event.status || 'processed'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      
      {events.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          No anomalies found matching your criteria
        </div>
      )}
    </div>
  );
};

export default AnomalyFeed;