/**
 * Main App component for the dashboard
 */

import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import AnomalyFeed from './components/AnomalyFeed';
import EventDetail from './components/EventDetail';
import StatsPanel from './components/StatsPanel';
import './App.css';

function App() {
  const [selectedEventId, setSelectedEventId] = useState<string | null>(null);

  return (
    <Router>
      <div className="App">
        <header className="App-header">
          <h1>SQL Telemetry AI Platform</h1>
        </header>
        <main>
          <Routes>
            <Route path="/" element={<AnomalyFeed onSelectEvent={setSelectedEventId} />} />
            <Route path="/event/:id" element={<EventDetail eventId={selectedEventId} />} />
            <Route path="/stats" element={<StatsPanel />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;