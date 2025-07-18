/**
 * Global WebSocket Connection Manager
 * 
 * Singleton pattern to manage persistent WebSocket connection
 * Connection stays alive across widget open/close operations
 * Only closes when user leaves the website or explicitly disconnects
 */

import { WebSocketManager } from './WebSocketManager';

interface GlobalConnectionState {
  isConnected: boolean;
  conversationId: string | null;
  messages: any[];
  connectionStatus: 'disconnected' | 'connecting' | 'connected' | 'error';
}

class GlobalWebSocketManager {
  private static instance: GlobalWebSocketManager;
  private wsManager: WebSocketManager | null = null;
  private connectionState: GlobalConnectionState = {
    isConnected: false,
    conversationId: null,
    messages: [],
    connectionStatus: 'disconnected'
  };
  private listeners: Map<string, Function[]> = new Map();
  private isInitialized = false;

  private constructor() {
    // Private constructor for singleton
  }

  static getInstance(): GlobalWebSocketManager {
    if (!GlobalWebSocketManager.instance) {
      GlobalWebSocketManager.instance = new GlobalWebSocketManager();
    }
    return GlobalWebSocketManager.instance;
  }

  /**
   * Initialize connection (only once per session)
   */
  async initialize(config: {
    url: string;
    token: string;
    userId: string;
    maxRetries?: number;
    reconnectDelay?: number;
  }) {
    if (this.isInitialized && this.wsManager && this.connectionState.isConnected) {
      console.log('🔄 WebSocket already initialized and connected, reusing connection');
      return;
    }

    if (this.isInitialized && this.wsManager) {
      console.log('🔄 WebSocket already initialized, checking connection...');
      try {
        await this.wsManager.connect();
        return;
      } catch (error) {
        console.log('🔄 Existing connection failed, reinitializing...');
        this.wsManager = null;
        this.isInitialized = false;
      }
    }

    console.log('🚀 Initializing global WebSocket connection');
    this.isInitialized = true;

    try {
      // Create WebSocket manager
      this.wsManager = new WebSocketManager(config);

      // Set up event listeners
      this.wsManager.on('connected', () => {
        this.connectionState.isConnected = true;
        this.connectionState.connectionStatus = 'connected';
        this.emit('connectionStateChanged', 'connected');
        console.log('✅ Global WebSocket connected');
      });

      this.wsManager.on('disconnected', () => {
        this.connectionState.isConnected = false;
        this.connectionState.connectionStatus = 'disconnected';
        this.emit('connectionStateChanged', 'disconnected');
        console.log('❌ Global WebSocket disconnected');
      });

      this.wsManager.on('error', (error: any) => {
        this.connectionState.connectionStatus = 'error';
        this.emit('connectionStateChanged', 'error');
        this.emit('error', error);
        console.error('🚨 Global WebSocket error:', error);
      });

      this.wsManager.on('message', (message: any) => {
        this.handleMessage(message);
      });

      this.wsManager.on('system', (message: any) => {
        this.emit('system', message);
      });

      this.wsManager.on('typing_ack', (message: any) => {
        // Update conversation_id from typing acknowledgment if available
        if (message.conversation_id && !this.connectionState.conversationId) {
          this.connectionState.conversationId = message.conversation_id;
          this.emit('conversationStarted', message.conversation_id);
          console.log('✅ Conversation ID updated from typing_ack:', message.conversation_id);
        }
        this.emit('typing_ack', message);
      });

      // Connect
      this.connectionState.connectionStatus = 'connecting';
      this.emit('connectionStateChanged', 'connecting');
      await this.wsManager.connect();

      // Start conversation if not exists
      if (!this.connectionState.conversationId) {
        await this.startConversation(config.userId);
      }

    } catch (error) {
      console.error('❌ Failed to initialize global WebSocket:', error);
      this.connectionState.connectionStatus = 'error';
      this.emit('connectionStateChanged', 'error');
      throw error;
    }
  }

  /**
   * Start conversation (only once per session)
   */
  private async startConversation(userId: string) {
    if (this.connectionState.conversationId) {
      console.log('💬 Conversation already exists:', this.connectionState.conversationId);
      return;
    }

    try {
      console.log('🆕 Starting new conversation');
      const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://localhost:3001';
      const response = await fetch(`${aiApiUrl}/api/v1/chat/conversation/start`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          user_id: userId,
          context: {
            page_url: window.location.href,
            user_agent: navigator.userAgent,
            session_start: new Date().toISOString()
          }
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success && data.conversation_id) {
          this.connectionState.conversationId = data.conversation_id;
          this.emit('conversationStarted', data.conversation_id);
          console.log('✅ Conversation started:', data.conversation_id);
        }
      }
    } catch (error) {
      console.error('❌ Failed to start conversation:', error);
    }
  }

  /**
   * Send message through persistent connection
   */
  async sendMessage(message: any) {
    if (!this.wsManager || !this.connectionState.isConnected) {
      throw new Error('WebSocket not connected');
    }

    return this.wsManager.sendMessage(message);
  }

  /**
   * Send message without waiting for acknowledgment (for chat messages)
   */
  async sendMessageNoAck(message: any) {
    if (!this.wsManager || !this.connectionState.isConnected) {
      throw new Error('WebSocket not connected');
    }

    // Ensure conversation is started for chat messages
    if (message.type === 'chat' && !this.connectionState.conversationId) {
      console.log('🔄 Starting conversation before sending message');
      // Don't wait for conversation to start, just send the message
      // The server will handle conversation creation
    }

    return this.wsManager.sendMessageNoAck(message);
  }

  /**
   * Handle incoming messages
   */
  private handleMessage(message: any) {
    // Store message in persistent state
    this.connectionState.messages.push(message);
    
    // Update conversation_id from chat responses if available
    if (message.type === 'chat' && message.conversation_id && !this.connectionState.conversationId) {
      this.connectionState.conversationId = message.conversation_id;
      this.emit('conversationStarted', message.conversation_id);
      console.log('✅ Conversation ID updated from chat response:', message.conversation_id);
    }
    
    // Emit to current listeners
    this.emit('message', message);
  }

  /**
   * Get current connection state
   */
  getConnectionState() {
    return { ...this.connectionState };
  }

  /**
   * Get conversation ID
   */
  getConversationId() {
    return this.connectionState.conversationId;
  }

  /**
   * Get messages
   */
  getMessages() {
    return [...this.connectionState.messages];
  }

  /**
   * Add message to state (for user messages)
   */
  addMessage(message: any) {
    this.connectionState.messages.push(message);
    this.emit('messageAdded', message);
  }

  /**
   * Clear messages (if needed)
   */
  clearMessages() {
    this.connectionState.messages = [];
    this.emit('messagesCleared');
  }

  /**
   * Event listener management
   */
  on(event: string, callback: Function) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event)!.push(callback);
  }

  off(event: string, callback: Function) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event)!;
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  private emit(event: string, ...args: any[]) {
    if (this.listeners.has(event)) {
      this.listeners.get(event)!.forEach(callback => callback(...args));
    }
  }

  /**
   * Close connection (only when user leaves website)
   */
  destroy() {
    console.log('🔥 Destroying global WebSocket connection');
    
    if (this.wsManager) {
      this.wsManager.disconnect();
      this.wsManager = null;
    }

    this.connectionState = {
      isConnected: false,
      conversationId: null,
      messages: [],
      connectionStatus: 'disconnected'
    };

    this.listeners.clear();
    this.isInitialized = false;
    
    // Reset singleton instance
    GlobalWebSocketManager.instance = null as any;
  }
}

// Export singleton instance
export const globalWebSocketManager = GlobalWebSocketManager.getInstance();
export default globalWebSocketManager;