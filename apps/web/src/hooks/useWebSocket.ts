import { useEffect, useRef, useCallback, useState } from 'react';
import { useAppSelector } from '../store';
import { websocketService, type WebSocketMessage } from '../services/websocketService';

export interface UseWebSocketOptions {
  autoConnect?: boolean;
  onMessage?: (message: WebSocketMessage) => void;
  onConnectionChange?: (connected: boolean) => void;
  onError?: (error: string) => void;
}

export interface UseWebSocketReturn {
  isConnected: boolean;
  isConnecting: boolean;
  error: string | null;
  messages: WebSocketMessage[];
  sendMessage: (content: string) => boolean;
  connect: () => Promise<void>;
  disconnect: () => void;
  clearMessages: () => void;
  clearError: () => void;
}

export const useWebSocket = (options: UseWebSocketOptions = {}): UseWebSocketReturn => {
  const { autoConnect = true, onMessage, onConnectionChange, onError } = options;
  
  // Get user info from auth state
  const { user, token, isAuthenticated } = useAppSelector((state) => state.auth);
  
  // Local state
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [messages, setMessages] = useState<WebSocketMessage[]>([]);
  
  // Refs for cleanup
  const messageUnsubscribeRef = useRef<(() => void) | null>(null);
  const connectionUnsubscribeRef = useRef<(() => void) | null>(null);
  const errorUnsubscribeRef = useRef<(() => void) | null>(null);
  const hasInitialized = useRef(false);

  // Get user ID - either from auth or generate guest ID
  const getUserId = useCallback((): string => {
    if (isAuthenticated && user?.id) {
      return user.id.toString();
    }
    
    // Clear any stale guest ID when user logs in
    if (isAuthenticated && !user?.id) {
      localStorage.removeItem('chat_guest_id');
    }
    
    // Try to get guest ID from localStorage or create new one
    let guestId = localStorage.getItem('chat_guest_id');
    if (!guestId) {
      guestId = `guest_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      localStorage.setItem('chat_guest_id', guestId);
    }
    return guestId;
  }, [isAuthenticated, user?.id, token]);

  // Handle incoming messages
  const handleMessage = useCallback((message: WebSocketMessage) => {
    // Convert AI service response format to our internal format
    const processedMessage: WebSocketMessage = {
      ...message,
      type: message.type === 'chat' ? 'ai_response' : message.type,
      timestamp: message.timestamp || new Date().toISOString()
    };
    
    setMessages(prev => [...prev, processedMessage]);
    onMessage?.(processedMessage);
  }, [onMessage]);

  // Handle connection status changes
  const handleConnectionChange = useCallback((connected: boolean) => {
    setIsConnected(connected);
    setIsConnecting(false);
    if (connected) {
      setError(null);
    }
    onConnectionChange?.(connected);
  }, [onConnectionChange]);

  // Handle errors
  const handleError = useCallback((errorMessage: string) => {
    setError(errorMessage);
    setIsConnecting(false);
    onError?.(errorMessage);
  }, [onError]);

  // Connect function
  const connect = useCallback(async (): Promise<void> => {
    if (isConnecting || websocketService.isConnected()) {
      return;
    }

    setIsConnecting(true);
    setError(null);

    try {
      const userId = getUserId();
      await websocketService.connect(userId, token || undefined);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to connect';
      setError(errorMessage);
      setIsConnecting(false);
      throw err;
    }
  }, [isConnecting, getUserId, token]);

  // Disconnect function
  const disconnect = useCallback(() => {
    websocketService.disconnect();
    setIsConnected(false);
    setIsConnecting(false);
    setError(null);
  }, []);

  // Send message function
  const sendMessage = useCallback((content: string): boolean => {
    if (!content.trim()) {
      return false;
    }

    const userId = getUserId();
    
    // Send to WebSocket in the simplified format expected by AI service
    return websocketService.sendMessage({
      type: 'chat',
      content: content.trim()
    });
  }, [getUserId]);

  // Clear functions
  const clearMessages = useCallback(() => {
    setMessages([]);
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Set up WebSocket event listeners
  useEffect(() => {
    // Clean up existing subscriptions
    messageUnsubscribeRef.current?.();
    connectionUnsubscribeRef.current?.();
    errorUnsubscribeRef.current?.();

    // Set up new subscriptions
    messageUnsubscribeRef.current = websocketService.onMessage(handleMessage);
    connectionUnsubscribeRef.current = websocketService.onConnectionChange(handleConnectionChange);
    errorUnsubscribeRef.current = websocketService.onError(handleError);

    // Update initial connection state
    setIsConnected(websocketService.isConnected());

    return () => {
      messageUnsubscribeRef.current?.();
      connectionUnsubscribeRef.current?.();
      errorUnsubscribeRef.current?.();
    };
  }, [handleMessage, handleConnectionChange, handleError]);

  // Auto-connect on mount if enabled
  useEffect(() => {
    if (autoConnect && !hasInitialized.current && !websocketService.isConnected()) {
      hasInitialized.current = true;
      connect().catch(() => {
        // Error handling already done in connect function
      });
    }
  }, [autoConnect, connect]);

  // Reconnect when auth state changes (user logs in/out) - but prevent loops
  useEffect(() => {
    if (hasInitialized.current && autoConnect && !isConnecting && !websocketService.isConnected()) {
      // Longer delay to prevent connection loops and auth state stabilization
      const timer = setTimeout(() => {
        if (!websocketService.isConnected() && !isConnecting) {
          connect().catch(() => {
            // Error handling already done in connect function
          });
        }
      }, 2000); // Increased delay to 2 seconds

      return () => clearTimeout(timer);
    }
  }, [isAuthenticated, user?.id, autoConnect, connect, isConnecting]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      messageUnsubscribeRef.current?.();
      connectionUnsubscribeRef.current?.();
      errorUnsubscribeRef.current?.();
    };
  }, []);

  return {
    isConnected,
    isConnecting,
    error,
    messages,
    sendMessage,
    connect,
    disconnect,
    clearMessages,
    clearError
  };
};