import React, { useState, useEffect } from 'react';

const SimilarIncidents: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [similarEvents, setSimilarEvents] = useState<any[]>([]);

  useEffect(() => {
    // Simulate data loading
    const loadData = async () => {
      try {
        setLoading(true);
        // In a real app, this would be an API call
        // const response = await fetch('/api/similar-incidents');
        // const data = await response.json();
        // setSimilarEvents(data);
        
        // Mock data for demonstration
        setTimeout(() => {
          setSimilarEvents([
            {
              event_id: 'evt-001',
              event_type: 'QueryPerformance',
              database_name: 'ProductionDB',
              severity: 'high',
              timestamp: '2023-01-01T10:30:00Z',
              similarity_score: 92,
              recommendation_type: 'query_optimization',
              description: 'Similar query performance degradation with same root cause'
            },
            {
              event_id: 'evt-002',
              event_type: 'BlockingChain',
              database_name: 'ProductionDB',
              severity: 'medium',
              timestamp: '2023-01-01T08:15:00Z',
              similarity_score: 85,
              recommendation_type: 'blocking_resolution',
              description: 'Related blocking chain incident with similar impact'
            },
            {
              event_id: 'evt-003',
              event_type: 'MissingIndex',
              database_name: 'ProductionDB',
              severity: 'high',
              timestamp: '2023-01-01T06:45:00Z',
              similarity_score: 78,
              recommendation_type: 'indexing',
              description: 'Previous missing index issue with same SQL pattern'
            }
          ]);
          setLoading(false);
        }, 500);
      } catch (error) {
        console.error('Failed to load similar incidents:', error);
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return <div className="p-4">Loading similar incidents...</div>;
  }

  return (
    <div className="p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-4">Similar Incidents</h2>
      <p className="text-gray-600 mb-4">
        Previously detected incidents with similar characteristics and patterns.
      </p>
      
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Event ID</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Type</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Database</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Severity</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Similarity</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Description</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {similarEvents.map((event) => (
              <tr key={event.event_id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{event.event_id}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{event.event_type}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{event.database_name}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                    event.severity === 'critical' ? 'bg-red-100 text-red-800' :
                    event.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                    event.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {event.severity.toUpperCase()}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  <div className="flex items-center">
                    <div className="w-24 bg-gray-200 rounded-full h-2 mr-2">
                      <div 
                        className="bg-blue-600 h-2 rounded-full" 
                        style={{ width: `${event.similarity_score}%` }}
                      ></div>
                    </div>
                    <span>{event.similarity_score}%</span>
                  </div>
                </td>
                <td className="px-6 py-4 text-sm text-gray-500">{event.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      
      <div className="mt-4 p-4 bg-green-50 rounded-lg">
        <h3 className="font-semibold text-green-800 mb-2">Recommendation</h3>
        <p className="text-sm text-green-700">
          Based on similar incidents, consider implementing the same solution approach: 
          Add the missing index and optimize the query plan to reduce execution time.
        </p>
      </div>
    </div>
  );
};

export default SimilarIncidents;