/**
 * WebSocket hook for connecting to the dashboard events feed
 */

import { useState, useEffect, useRef } from 'react';
import { WebSocketMessage } from '../types';

export interface WebSocketStatus {
  lastMessage: WebSocketMessage | null;
  connectionStatus: 'connected' | 'reconnecting' | 'disconnected';
}

const useWebSocket = (url: string): WebSocketStatus => {
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'reconnecting' | 'disconnected'>('disconnected');
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const reconnectDelay = useRef(1000);

  useEffect(() => {
    const connect = () => {
      try {
        const ws = new WebSocket(url);
        wsRef.current = ws;

        ws.onopen = () => {
          console.log('WebSocket connected');
          setConnectionStatus('connected');
          reconnectAttempts.current = 0;
          reconnectDelay.current = 1000;
        };

        ws.onmessage = (event) => {
          const message: WebSocketMessage = JSON.parse(event.data);
          setLastMessage(message);
        };

        ws.onclose = () => {
          console.log('WebSocket disconnected');
          setConnectionStatus('disconnected');
          handleReconnect();
        };

        ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          ws.close(); // Close to trigger onclose
        };
      } catch (error) {
        console.error('Failed to connect to WebSocket:', error);
        handleReconnect();
      }
    };

    const handleReconnect = () => {
      if (reconnectAttempts.current < maxReconnectAttempts) {
        reconnectAttempts.current += 1;
        setConnectionStatus('reconnecting');
        
        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current);
        }
        
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log(`Reconnecting... Attempt ${reconnectAttempts.current}`);
          connect();
        }, reconnectDelay.current);
        
        // Exponential backoff
        reconnectDelay.current *= 2;
      } else {
        console.log('Max reconnect attempts reached');
      }
    };

    // Initial connection
    connect();

    // Cleanup function
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [url]);

  return {
    lastMessage,
    connectionStatus
  };
};

export default useWebSocket;