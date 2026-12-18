/**
 * WebSocket Manager
 * 
 * Handles real-time WebSocket communication with the Nova AI service
 * Features: automatic reconnection, message queuing, connection state management,
 * and fallback to REST API when WebSocket is unavailable
 */

// Simple EventEmitter implementation for browser compatibility
class EventEmitter {
  private events: { [key: string]: Function[] } = {};

  on(event: string, callback: Function) {
    if (!this.events[event]) {
      this.events[event] = [];
    }
    this.events[event].push(callback);
  }

  off(event: string, callback: Function) {
    if (this.events[event]) {
      this.events[event] = this.events[event].filter(cb => cb !== callback);
    }
  }

  emit(event: string, ...args: any[]) {
    if (this.events[event]) {
      this.events[event].forEach(callback => callback(...args));
    }
  }
}

interface WebSocketConfig {
  url: string;
  token: string;
  userId: string;
  maxRetries?: number;
  reconnectDelay?: number;
  heartbeatInterval?: number;
  messageTimeout?: number;
}

interface WebSocketMessage {
  type: string;
  content?: string;
  user_id?: string;
  timestamp?: string;
  metadata?: any;
  [key: string]: any;
}

interface QueuedMessage {
  message: WebSocketMessage;
  timestamp: number;
  resolve: (value: any) => void;
  reject: (error: any) => void;
}

export type ConnectionState = 'disconnected' | 'connecting' | 'connected' | 'error' | 'reconnecting';

export class WebSocketManager extends EventEmitter {
  private ws: WebSocket | null = null;
  private config: Required<WebSocketConfig>;
  private connectionState: ConnectionState = 'disconnected';
  private reconnectAttempts = 0;
  private reconnectTimer: number | null = null;
  private heartbeatTimer: number | null = null;
  private messageQueue: QueuedMessage[] = [];
  private isDestroyed = false;
  
  // Message acknowledgment tracking
  private pendingMessages = new Map<string, { resolve: Function; reject: Function; timer: number }>();
  private messageIdCounter = 0;

  constructor(config: WebSocketConfig) {
    super();
    
    this.config = {
      maxRetries: 5,
      reconnectDelay: 5000,
      heartbeatInterval: 30000,
      messageTimeout: 10000,
      ...config
    };
  }

  /**
   * Connect to WebSocket server
   */
  async connect(): Promise<void> {
    if (this.isDestroyed) {
      throw new Error('WebSocketManager has been destroyed');
    }

    if (this.connectionState === 'connected' || this.connectionState === 'connecting') {
      return;
    }

    this.setConnectionState('connecting');

    try {
      const wsUrl = `${this.config.url}/ws/chat?token=${this.config.token}&user_id=${this.config.userId}`;
      console.log('🔌 Attempting WebSocket connection to:', wsUrl);
      
      this.ws = new WebSocket(wsUrl);
      
      // Set up event listeners
      this.ws.onopen = this.handleOpen.bind(this);
      this.ws.onmessage = this.handleMessage.bind(this);
      this.ws.onclose = this.handleClose.bind(this);
      this.ws.onerror = this.handleError.bind(this);

      // Wait for connection with timeout
      await this.waitForConnection();
      
    } catch (error) {
      console.error('🔌 WebSocket connection failed:', error);
      this.setConnectionState('error');
      this.emit('error', error);
      throw error;
    }
  }

  /**
   * Disconnect from WebSocket server
   */
  disconnect(): void {
    this.isDestroyed = true;
    this.setConnectionState('disconnected');
    
    // Clear timers
    if (this.reconnectTimer) {
      window.clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    
    if (this.heartbeatTimer) {
      window.clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }

    // Reject pending messages
    this.pendingMessages.forEach(({ reject, timer }) => {
      clearTimeout(timer);
      reject(new Error('WebSocket disconnected'));
    });
    this.pendingMessages.clear();

    // Reject queued messages
    this.messageQueue.forEach(({ reject }) => {
      reject(new Error('WebSocket disconnected'));
    });
    this.messageQueue = [];

    // Close WebSocket
    if (this.ws) {
      this.ws.onopen = null;
      this.ws.onmessage = null;
      this.ws.onclose = null;
      this.ws.onerror = null;
      
      if (this.ws.readyState === WebSocket.OPEN) {
        this.ws.close();
      }
      
      this.ws = null;
    }

    this.reconnectAttempts = 0;
  }

  /**
   * Send message via WebSocket
   */
  async sendMessage(message: WebSocketMessage): Promise<any> {
    return new Promise((resolve, reject) => {
      if (this.isDestroyed) {
        reject(new Error('WebSocketManager has been destroyed'));
        return;
      }

      const queuedMessage: QueuedMessage = {
        message,
        timestamp: Date.now(),
        resolve,
        reject
      };

      if (this.connectionState === 'connected') {
        this.sendQueuedMessage(queuedMessage);
      } else {
        // Queue message for later sending
        this.messageQueue.push(queuedMessage);
        
        // Try to connect if not connecting
        if (this.connectionState === 'disconnected' || this.connectionState === 'error') {
          this.connect().catch(() => {
            // Connection failed, reject queued messages after timeout
            setTimeout(() => {
              const index = this.messageQueue.indexOf(queuedMessage);
              if (index !== -1) {
                this.messageQueue.splice(index, 1);
                reject(new Error('Failed to connect and send message'));
              }
            }, 5000);
          });
        }
      }
    });
  }

  /**
   * Send message without waiting for acknowledgment (for chat messages)
   */
  async sendMessageNoAck(message: WebSocketMessage): Promise<void> {
    return new Promise((resolve, reject) => {
      if (this.isDestroyed) {
        reject(new Error('WebSocketManager has been destroyed'));
        return;
      }

      if (this.connectionState === 'connected') {
        try {
          this.sendRawMessage(message);
          resolve();
        } catch (error) {
          reject(error);
        }
      } else {
        reject(new Error('Not connected'));
      }
    });
  }

  /**
   * Get current connection state
   */
  getConnectionState(): ConnectionState {
    return this.connectionState;
  }

  /**
   * Check if WebSocket is connected
   */
  isConnected(): boolean {
    return this.connectionState === 'connected' && this.ws?.readyState === WebSocket.OPEN;
  }

  /**
   * Handle WebSocket open event
   */
  private handleOpen(): void {
    console.log('WebSocket connected');
    this.setConnectionState('connected');
    this.reconnectAttempts = 0;
    
    // Start heartbeat
    this.startHeartbeat();
    
    // Send queued messages
    this.processMessageQueue();
    
    this.emit('connected');
  }

  /**
   * Handle WebSocket message event
   */
  private handleMessage(event: MessageEvent): void {
    try {
      const data = JSON.parse(event.data);
      console.log('📨 WebSocket message received:', data);
      
      // Handle different message types according to FastAPI spec
      switch (data.type) {
        case 'chat':
          // AI chat response
          this.emit('message', data);
          break;
          
        case 'system':
          // System notifications
          this.emit('system', data);
          break;
          
        case 'typing_ack':
          // Typing indicator acknowledgment with conversation_id
          console.log('⌨️ Typing acknowledgment received:', data);
          this.emit('typing_ack', data);
          break;
          
        case 'typing':
          // Typing indicator from AI
          this.emit('typing', data);
          break;
          
        case 'heartbeat':
          // Heartbeat response - no action needed
          console.log('💓 Heartbeat received');
          break;
          
        case 'heartbeat_response':
          // Heartbeat response with connection info
          console.log('💓 Heartbeat response received:', data);
          break;
          
        case 'error':
          // Error messages from server - don't throw errors, just log
          console.warn('⚠️ Server error:', data.content, 'Code:', data.error_code);
          this.emit('serverError', data);
          break;
          
        case 'message_ack':
          // Message acknowledgments
          if (data.message_id) {
            const pending = this.pendingMessages.get(data.message_id);
            if (pending) {
              clearTimeout(pending.timer);
              this.pendingMessages.delete(data.message_id);
              pending.resolve(data);
            }
          }
          break;
          
        default:
          // Unknown message type - emit for custom handling
          console.log('❓ Unknown message type:', data.type);
          this.emit('unknown', data);
          break;
      }
      
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error, 'Raw message:', event.data);
      this.emit('error', new Error('Invalid message format received'));
    }
  }

  /**
   * Handle WebSocket close event
   */
  private handleClose(event: CloseEvent): void {
    console.log('WebSocket disconnected:', event.code, event.reason);
    
    // Stop heartbeat
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }

    if (!this.isDestroyed) {
      this.setConnectionState('disconnected');
      this.emit('disconnected', { code: event.code, reason: event.reason });
      
      // Attempt reconnection if not manually closed
      if (event.code !== 1000 && this.reconnectAttempts < this.config.maxRetries) {
        this.scheduleReconnect();
      } else if (this.reconnectAttempts >= this.config.maxRetries) {
        this.setConnectionState('error');
        this.emit('error', new Error('Max reconnection attempts reached'));
      }
    }
  }

  /**
   * Handle WebSocket error event
   */
  private handleError(event: Event): void {
    console.error('WebSocket error:', event);
    this.setConnectionState('error');
    this.emit('error', new Error('WebSocket connection error'));
  }

  /**
   * Set connection state and emit event
   */
  private setConnectionState(state: ConnectionState): void {
    if (this.connectionState !== state) {
      this.connectionState = state;
      this.emit('connectionStateChanged', state);
    }
  }

  /**
   * Wait for WebSocket connection to open
   */
  private waitForConnection(): Promise<void> {
    return new Promise((resolve, reject) => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        resolve();
        return;
      }

      const timeout = window.setTimeout(() => {
        reject(new Error('Connection timeout'));
      }, 10000);

      const onOpen = () => {
        window.clearTimeout(timeout);
        resolve();
      };

      const onError = () => {
        window.clearTimeout(timeout);
        reject(new Error('Connection failed'));
      };

      this.ws?.addEventListener('open', onOpen, { once: true });
      this.ws?.addEventListener('error', onError, { once: true });
    });
  }

  /**
   * Schedule reconnection attempt
   */
  private scheduleReconnect(): void {
    if (this.reconnectTimer || this.isDestroyed) {
      return;
    }

    this.setConnectionState('reconnecting');
    this.reconnectAttempts++;

    const delay = Math.min(
      this.config.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1),
      30000 // Max 30 seconds
    );

    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts}/${this.config.maxRetries})`);

    this.reconnectTimer = window.setTimeout(() => {
      this.reconnectTimer = null;
      if (!this.isDestroyed) {
        this.connect().catch(() => {
          // Reconnection failed, will be handled by onClose
        });
      }
    }, delay);
  }

  /**
   * Start heartbeat to keep connection alive (FastAPI spec: every 30 seconds)
   */
  private startHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
    }

    this.heartbeatTimer = window.setInterval(() => {
      if (this.isConnected()) {
        console.log('💓 Sending heartbeat');
        this.sendRawMessage({
          type: 'heartbeat',
          timestamp: new Date().toISOString()
        });
      }
    }, this.config.heartbeatInterval);
  }

  /**
   * Send raw message without queuing or acknowledgment
   */
  private sendRawMessage(message: any): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    }
  }

  /**
   * Send queued message with acknowledgment tracking
   */
  private sendQueuedMessage(queuedMessage: QueuedMessage): void {
    if (!this.isConnected()) {
      queuedMessage.reject(new Error('Not connected'));
      return;
    }

    // Generate message ID for acknowledgment
    const messageId = `msg_${++this.messageIdCounter}_${Date.now()}`;
    const messageWithId = {
      ...queuedMessage.message,
      message_id: messageId
    };

    // Set up timeout for message acknowledgment
    const timeout = window.setTimeout(() => {
      this.pendingMessages.delete(messageId);
      queuedMessage.reject(new Error('Message timeout'));
    }, this.config.messageTimeout);

    // Track pending message
    this.pendingMessages.set(messageId, {
      resolve: queuedMessage.resolve,
      reject: queuedMessage.reject,
      timer: timeout
    });

    // Send message
    try {
      this.ws!.send(JSON.stringify(messageWithId));
    } catch (error) {
      window.clearTimeout(timeout);
      this.pendingMessages.delete(messageId);
      queuedMessage.reject(error);
    }
  }

  /**
   * Process queued messages
   */
  private processMessageQueue(): void {
    while (this.messageQueue.length > 0 && this.isConnected()) {
      const queuedMessage = this.messageQueue.shift()!;
      
      // Check if message is too old (older than 30 seconds)
      if (Date.now() - queuedMessage.timestamp > 30000) {
        queuedMessage.reject(new Error('Message expired'));
        continue;
      }

      this.sendQueuedMessage(queuedMessage);
    }
  }
}

export default WebSocketManager;