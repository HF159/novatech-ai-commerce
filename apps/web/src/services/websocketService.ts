export interface WebSocketMessage {
  type: 'chat' | 'user_message' | 'ai_response' | 'system' | 'error' | 'typing_start' | 'typing_stop';
  content?: string;
  user_id?: string;
  timestamp: string;
  recommendations?: ProductRecommendation[];
  function_calls?: any[];
  processing_time?: number;
  error_code?: string;
  message?: string;
  can_retry?: boolean;
  metadata?: {
    session_id?: string;
    context?: string;
    intent?: string;
    confidence?: number;
  };
  ai_metadata?: {
    intent?: string;
    confidence?: number;
    function_calls?: string[];
  };
}

export interface ProductRecommendation {
  product_id: string;
  name: string;
  price: number;
  image?: string;
  image_url?: string;
  url?: string;
  category?: string;
  slug?: string;
  in_stock?: boolean;
  rating?: number;
  reason?: string;
}

export interface WebSocketConfig {
  url: string;
  reconnectAttempts: number;
  reconnectDelay: number;
  heartbeatInterval: number;
  messageTimeout: number;
}

const DEFAULT_CONFIG: WebSocketConfig = {
  url: import.meta.env.VITE_WEBSOCKET_URL || 'ws://localhost:3001/ws/chat',
  reconnectAttempts: 5,
  reconnectDelay: 2000,
  heartbeatInterval: 30000,
  messageTimeout: 10000
};

export class WebSocketService {
  private ws: WebSocket | null = null;
  private config: WebSocketConfig;
  private reconnectCount = 0;
  private reconnectTimeout: number | null = null;
  private heartbeatInterval: number | null = null;
  private messageCallbacks: Set<(message: WebSocketMessage) => void> = new Set();
  private connectionCallbacks: Set<(connected: boolean) => void> = new Set();
  private errorCallbacks: Set<(error: string) => void> = new Set();
  private isConnecting = false;
  private shouldReconnect = true;

  constructor(config: Partial<WebSocketConfig> = {}) {
    this.config = { ...DEFAULT_CONFIG, ...config };
  }

  connect(userId: string, token?: string): Promise<void> {
    return new Promise((resolve, reject) => {
      // Check if websocket is disabled or service unavailable
      if (import.meta.env.VITE_DISABLE_WEBSOCKET === 'true') {
        reject(new Error('WebSocket service is disabled'));
        return;
      }

      if (this.isConnecting || (this.ws && this.ws.readyState === WebSocket.OPEN)) {
        resolve();
        return;
      }

      this.isConnecting = true;
      this.shouldReconnect = true;

      try {
        // Backend now handles both JWT and Sanctum tokens automatically!
        const wsUrl = `${this.config.url}?user_id=${userId}${token ? `&token=${token}` : ''}`;
        
        console.log('🚀 Connecting to AI chat endpoint:', {
          endpoint: this.config.url,
          hasToken: !!token,
          userId: userId
        });
        
        this.ws = new WebSocket(wsUrl);

        const connectionTimeout = window.setTimeout(() => {
          if (this.ws && this.ws.readyState !== WebSocket.OPEN) {
            this.ws.close();
            reject(new Error('Connection timeout'));
          }
        }, this.config.messageTimeout);

        this.ws.onopen = () => {
          window.clearTimeout(connectionTimeout);
          this.isConnecting = false;
          this.reconnectCount = 0;
          this.startHeartbeat();
          this.notifyConnectionChange(true);
          
          // Connection established - no welcome message needed

          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const data: WebSocketMessage = JSON.parse(event.data);
            this.handleIncomingMessage(data);
          } catch (error) {
            this.notifyError('Failed to parse message from server');
          }
        };

        this.ws.onclose = (event) => {
          window.clearTimeout(connectionTimeout);
          this.isConnecting = false;
          this.stopHeartbeat();
          this.notifyConnectionChange(false);

          if (this.shouldReconnect && this.reconnectCount < this.config.reconnectAttempts) {
            this.scheduleReconnect(userId, token);
          } else if (this.reconnectCount >= this.config.reconnectAttempts) {
            this.notifyError('Failed to connect after maximum retry attempts');
          }
        };

        this.ws.onerror = (error) => {
          window.clearTimeout(connectionTimeout);
          this.isConnecting = false;
          
          // Silently handle connection errors for optional chat service
          const errorMessage = 'Chat service unavailable';
          console.warn('WebSocket connection failed - chat service may not be running');
          this.notifyError(errorMessage);
          
          if (this.ws?.readyState !== WebSocket.OPEN) {
            reject(new Error(errorMessage));
          }
        };

      } catch (error) {
        this.isConnecting = false;
        reject(error);
      }
    });
  }

  disconnect(): void {
    this.shouldReconnect = false;
    this.stopHeartbeat();
    
    if (this.reconnectTimeout) {
      window.clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.ws) {
      this.ws.close(1000, 'Client disconnect');
      this.ws = null;
    }
  }

  sendMessage(message: Omit<WebSocketMessage, 'timestamp'>): boolean {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      this.notifyError('Not connected to chat service');
      return false;
    }

    // Validate message content - don't send empty messages
    if (message.type === 'chat' && (!message.content || !message.content.trim())) {
      console.warn('Attempted to send empty message - blocked');
      return false;
    }

    try {
      const messageWithTimestamp: WebSocketMessage = {
        ...message,
        timestamp: new Date().toISOString()
      };

      this.ws.send(JSON.stringify(messageWithTimestamp));
      return true;
    } catch (error) {
      this.notifyError('Failed to send message');
      return false;
    }
  }

  onMessage(callback: (message: WebSocketMessage) => void): () => void {
    this.messageCallbacks.add(callback);
    return () => this.messageCallbacks.delete(callback);
  }

  onConnectionChange(callback: (connected: boolean) => void): () => void {
    this.connectionCallbacks.add(callback);
    return () => this.connectionCallbacks.delete(callback);
  }

  onError(callback: (error: string) => void): () => void {
    this.errorCallbacks.add(callback);
    return () => this.errorCallbacks.delete(callback);
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN || false;
  }

  private handleIncomingMessage(message: WebSocketMessage): void {
    this.messageCallbacks.forEach(callback => {
      try {
        callback(message);
      } catch (error) {
        // Callback error handled silently
      }
    });
  }

  private notifyConnectionChange(connected: boolean): void {
    this.connectionCallbacks.forEach(callback => {
      try {
        callback(connected);
      } catch (error) {
        // Callback error handled silently
      }
    });
  }

  private notifyError(error: string): void {
    this.errorCallbacks.forEach(callback => {
      try {
        callback(error);
      } catch (error) {
        // Callback error handled silently
      }
    });
  }

  private scheduleReconnect(userId: string, token?: string): void {
    if (this.reconnectTimeout) {
      window.clearTimeout(this.reconnectTimeout);
    }

    this.reconnectCount++;
    const delay = this.config.reconnectDelay * Math.pow(1.5, this.reconnectCount - 1);

    this.reconnectTimeout = window.setTimeout(() => {
      if (this.shouldReconnect) {
        this.connect(userId, token).catch(() => {
          // Error already handled in connect method
        });
      }
    }, delay);
  }

  private startHeartbeat(): void {
    this.stopHeartbeat();
    
    this.heartbeatInterval = window.setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        try {
          // Send a proper ping message that won't be processed as a chat message
          this.ws.send(JSON.stringify({
            type: 'ping',
            timestamp: new Date().toISOString(),
            user_id: 'system'
          }));
        } catch (error) {
          // Heartbeat error handled silently
        }
      }
    }, this.config.heartbeatInterval);
  }

  private stopHeartbeat(): void {
    if (this.heartbeatInterval) {
      window.clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
  }
}

// Singleton instance
export const websocketService = new WebSocketService();