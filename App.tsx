import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import VideoFeed from './components/VideoFeed';
import AlertDisplay from './components/AlertDisplay';
import RiskIndicator from './components/RiskIndicator';
import { WebSocketService } from './services/websocket';

function App() {
  const [riskScore, setRiskScore] = useState(0);
  const [riskLevel, setRiskLevel] = useState('SAFE');
  const [alerts, setAlerts] = useState<any[]>([]);
  const [isMonitoring, setIsMonitoring] = useState(false);
  const ws = React.useRef<WebSocketService | null>(null);

  useEffect(() => {
    // Initialize WebSocket connection
    ws.current = new WebSocketService('ws://localhost:8000/ws/monitoring');
    
    ws.current.onMessage((data) => {
      if (data.type === 'alert') {
        setAlerts(prev => [data.data, ...prev].slice(0, 10));
        setRiskScore(data.data.risk_score);
        setRiskLevel(data.data.risk_level);
      }
    });

    return () => {
      ws.current?.close();
    };
  }, []);

  const startMonitoring = async () => {
    setIsMonitoring(true);
  };

  const stopMonitoring = () => {
    setIsMonitoring(false);
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <header className="bg-gray-800 border-b border-gray-700 p-4">
        <h1 className="text-3xl font-bold">AI Safety Monitoring System</h1>
        <p className="text-gray-400">Real-time pose & audio analysis</p>
      </header>

      <main className="grid grid-cols-1 lg:grid-cols-3 gap-4 p-4">
        {/* Video Feed */}
        <div className="lg:col-span-2">
          <VideoFeed 
            isMonitoring={isMonitoring}
            onStart={startMonitoring}
            onStop={stopMonitoring}
          />
        </div>

        {/* Right Sidebar */}
        <div className="space-y-4">
          <RiskIndicator 
            riskScore={riskScore}
            riskLevel={riskLevel}
          />
          <AlertDisplay alerts={alerts} />
        </div>
      </main>
    </div>
  );
}

export default App;