import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

// Mock data for demonstration
const severityData = [
  { name: 'Critical', value: 12 },
  { name: 'High', value: 35 },
  { name: 'Medium', value: 48 },
  { name: 'Low', value: 25 },
];

const recommendationTypeData = [
  { name: 'Query Optimization', value: 45 },
  { name: 'Indexing', value: 25 },
  { name: 'Blocking Resolution', value: 15 },
  { name: 'Configuration', value: 10 },
  { name: 'Other', value: 5 },
];

const COLORS = ['#dc2626', '#ea580c', '#eab308', '#22c55e'];

const StatsPanel: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    // Simulate API call
    const fetchStats = async () => {
      try {
        setLoading(true);
        // In a real app, this would be an API call
        // const response = await fetch('/api/stats');
        // const statsData = await response.json();
        // setStats(statsData);
        
        // Mock data
        setStats({
          totalEvents: 1247,
          criticalEvents: 124,
          highEvents: 356,
          mediumEvents: 489,
          lowEvents: 278,
          avgProcessingTime: 2450,
          avgConfidence: 82,
        });
        setLoading(false);
      } catch (error) {
        console.error('Failed to fetch stats:', error);
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (loading) {
    return <div className="p-4">Loading statistics...</div>;
  }

  return (
    <div className="p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-6">Platform Statistics</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div className="bg-blue-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-blue-800">Total Events</h3>
          <p className="text-3xl font-bold text-blue-600">{stats.totalEvents}</p>
        </div>
        <div className="bg-red-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-red-800">Critical Events</h3>
          <p className="text-3xl font-bold text-red-600">{stats.criticalEvents}</p>
        </div>
        <div className="bg-orange-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-orange-800">High Events</h3>
          <p className="text-3xl font-bold text-orange-600">{stats.highEvents}</p>
        </div>
        <div className="bg-green-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-green-800">Avg Confidence</h3>
          <p className="text-3xl font-bold text-green-600">{stats.avgConfidence}%</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="border border-gray-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold mb-4">Severity Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={severityData}
                cx="50%"
                cy="50%"
                labelLine={true}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              >
                {severityData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="border border-gray-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold mb-4">Recommendation Types</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart
              data={recommendationTypeData}
              margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="border border-gray-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold mb-4">Processing Statistics</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <p className="text-gray-600">Average Processing Time</p>
            <p className="text-xl font-bold">{stats.avgProcessingTime} ms</p>
          </div>
          <div>
            <p className="text-gray-600">Events Today</p>
            <p className="text-xl font-bold">142</p>
          </div>
          <div>
            <p className="text-gray-600">Active Workers</p>
            <p className="text-xl font-bold">3</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StatsPanel;