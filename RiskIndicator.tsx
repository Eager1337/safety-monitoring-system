import React from 'react';

interface RiskIndicatorProps {
  riskScore: number;
  riskLevel: string;
}

export default function RiskIndicator({ riskScore, riskLevel }: RiskIndicatorProps) {
  const getRiskColor = () => {
    switch (riskLevel) {
      case 'CRITICAL':
        return 'bg-red-900 border-red-600';
      case 'HIGH':
        return 'bg-orange-900 border-orange-600';
      case 'MEDIUM':
        return 'bg-yellow-900 border-yellow-600';
      case 'LOW':
        return 'bg-blue-900 border-blue-600';
      default:
        return 'bg-green-900 border-green-600';
    }
  };

  const getProgressColor = () => {
    if (riskScore >= 0.95) return 'bg-red-600';
    if (riskScore >= 0.8) return 'bg-orange-600';
    if (riskScore >= 0.6) return 'bg-yellow-600';
    if (riskScore >= 0.3) return 'bg-blue-600';
    return 'bg-green-600';
  };

  return (
    <div className={`${getRiskColor()} border-2 rounded-lg p-6`}>
      <h2 className="text-lg font-bold mb-4">Risk Assessment</h2>
      
      <div className="mb-4">
        <div className="flex justify-between mb-2">
          <span className="text-sm">Risk Score</span>
          <span className="text-lg font-bold">{(riskScore * 100).toFixed(1)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3">
          <div
            className={`h-3 rounded-full transition-all ${getProgressColor()}`}
            style={{ width: `${riskScore * 100}%` }}
          />
        </div>
      </div>

      <div className="text-center">
        <p className="text-gray-300 text-sm mb-1">Status</p>
        <p className="text-2xl font-bold">{riskLevel}</p>
      </div>
    </div>
  );
}