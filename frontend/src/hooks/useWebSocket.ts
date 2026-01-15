import { useEffect, useRef, useState } from 'react';
import { Alert } from '../types';

const WS_URL = 'ws://localhost:8081/ws';

export const useWebSocket = (userId: number | null) => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [connected, setConnected] = useState(false);
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!userId) return;

    const connectWebSocket = () => {
      ws.current = new WebSocket(`${WS_URL}?user_id=${userId}`);

      ws.current.onopen = () => {
        console.log('WebSocket connected');
        setConnected(true);
      };

      ws.current.onmessage = (event) => {
        try {
          const alert: Alert = JSON.parse(event.data);
          setAlerts((prev) => [alert, ...prev]);
        } catch (error) {
          console.error('Failed to parse alert:', error);
        }
      };

      ws.current.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      ws.current.onclose = () => {
        console.log('WebSocket disconnected');
        setConnected(false);
        // Attempt to reconnect after 5 seconds
        setTimeout(connectWebSocket, 5000);
      };
    };

    connectWebSocket();

    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, [userId]);

  const clearAlerts = () => setAlerts([]);

  return { alerts, connected, clearAlerts };
};
