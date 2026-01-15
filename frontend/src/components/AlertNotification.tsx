import React from 'react';
import { Alert } from '../types';

interface AlertNotificationProps {
  alerts: Alert[];
  onDismiss: () => void;
}

export const AlertNotification: React.FC<AlertNotificationProps> = ({ alerts, onDismiss }) => {
  if (alerts.length === 0) return null;

  const latestAlert = alerts[0];

  const severityColors = {
    info: 'bg-blue-50 border-blue-500 text-blue-900',
    warning: 'bg-yellow-50 border-yellow-500 text-yellow-900',
    critical: 'bg-red-50 border-red-500 text-red-900',
  };

  const severityIcons = {
    info: 'ℹ️',
    warning: '⚠️',
    critical: '🚨',
  };

  return (
    <div className="fixed top-4 right-4 z-50 max-w-md">
      <div className={`border-l-4 p-4 rounded-lg shadow-lg ${severityColors[latestAlert.severity]}`}>
        <div className="flex items-start justify-between">
          <div className="flex items-start">
            <span className="text-2xl mr-3">{severityIcons[latestAlert.severity]}</span>
            <div>
              <p className="font-semibold">{latestAlert.message}</p>
              {alerts.length > 1 && (
                <p className="text-sm mt-1 opacity-75">+ {alerts.length - 1} more alerts</p>
              )}
            </div>
          </div>
          <button
            onClick={onDismiss}
            className="ml-4 text-xl hover:opacity-70 transition-opacity"
          >
            ×
          </button>
        </div>
      </div>
    </div>
  );
};
