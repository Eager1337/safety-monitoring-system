import React from 'react';

interface Alert {
  timestamp: string;
  risk_level: string;
  factors: string[];
}

interface AlertDisplayProps {
  alerts: Alert[];
}

export default function AlertDisplay({ alerts }: AlertDisplayProps) {
  const getAlertColor = (level: string) => {
    switch (level) {
      case 'CRITICAL':
        return 'border-red-600 bg-red-900/20';
      case 'HIGH':
        return 'border-orange-600 bg-orange-900/20';
      case 'MEDIUM':
        return 'border-yellow-600 bg-yellow-900/20';
      default:
        return 'border-blue-600 bg-blue-900/20';
    }
  };

  return (
    <div className="bg-gray-800 rounded-lg border border-gray-700 p-4">
      <h2 className="text-lg font-bold mb-4">Recent Alerts</h2>
      
      <div className="space-y-2 max-h-96 overflow-y-auto">
        {alerts.length === 0 ? (
          <p className="text-gray-400 text-sm">No alerts yet</p>
        ) : (
          alerts.map((alert, idx) => (
            <div
              key={idx}
              className={`border-l-4 ${getAlertColor(alert.risk_level)} p-3 rounded`}
            >
              <p className="text-sm font-semibold">{alert.risk_level}</p>
              <p className="text-xs text-gray-300">
                {new Date(alert.timestamp).toLocaleTimeString()}
              </p>
              <ul className="text-xs text-gray-300 mt-1">
                {alert.factors.map((factor, i) => (
                  <li key={i}>• {factor}</li>
                ))}
              </ul>
            </div>
          ))
        )}
      </div>
    </div>
  );
}