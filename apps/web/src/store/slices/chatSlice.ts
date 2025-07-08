import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import type { PayloadAction } from '@reduxjs/toolkit';
import type { WebSocketMessage, ProductRecommendation } from '../../services/websocketService';

export interface ChatMessage extends WebSocketMessage {
  id: string;
  isFromUser: boolean;
  isRead: boolean;
}

export interface ChatState {
  isOpen: boolean;
  isConnected: boolean;
  isConnecting: boolean;
  isTyping: boolean;
  messages: ChatMessage[];
  error: string | null;
  connectionAttempts: number;
  lastMessageTimestamp: string | null;
  unreadCount: number;
  settings: {
    soundEnabled: boolean;
    notificationsEnabled: boolean;
    autoConnect: boolean;
  };
}

const initialState: ChatState = {
  isOpen: false,
  isConnected: false,
  isConnecting: false,
  isTyping: false,
  messages: [],
  error: null,
  connectionAttempts: 0,
  lastMessageTimestamp: null,
  unreadCount: 0,
  settings: {
    soundEnabled: true,
    notificationsEnabled: true,
    autoConnect: false, // Disabled by default until chat service is properly configured
  },
};

// Async thunks for chat operations
export const connectToChat = createAsyncThunk(
  'chat/connect',
  async (_, { rejectWithValue }) => {
    try {
      // Connection logic is handled by the WebSocket service
      // This thunk is mainly for tracking connection state in Redux
      return { timestamp: new Date().toISOString() };
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to connect to chat');
    }
  }
);

export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async (content: string, { getState, rejectWithValue }) => {
    try {
      // Message sending is handled by the WebSocket service
      // This thunk is for tracking message state
      const messageId = `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      return {
        id: messageId,
        content,
        timestamp: new Date().toISOString(),
      };
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to send message');
    }
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    // Widget visibility
    toggleChat: (state) => {
      state.isOpen = !state.isOpen;
      if (state.isOpen && state.unreadCount > 0) {
        // Mark messages as read when opening chat
        state.messages.forEach(msg => {
          if (!msg.isFromUser && !msg.isRead) {
            msg.isRead = true;
          }
        });
        state.unreadCount = 0;
      }
    },
    
    openChat: (state) => {
      state.isOpen = true;
      if (state.unreadCount > 0) {
        state.messages.forEach(msg => {
          if (!msg.isFromUser && !msg.isRead) {
            msg.isRead = true;
          }
        });
        state.unreadCount = 0;
      }
    },
    
    closeChat: (state) => {
      state.isOpen = false;
    },

    // Connection status
    setConnectionStatus: (state, action: PayloadAction<boolean>) => {
      state.isConnected = action.payload;
      state.isConnecting = false;
      if (action.payload) {
        state.error = null;
        state.connectionAttempts = 0;
      }
    },

    setConnecting: (state, action: PayloadAction<boolean>) => {
      state.isConnecting = action.payload;
      if (action.payload) {
        state.connectionAttempts += 1;
      }
    },

    // Typing indicators
    setTyping: (state, action: PayloadAction<boolean>) => {
      state.isTyping = action.payload;
    },

    // Message management
    addMessage: (state, action: PayloadAction<WebSocketMessage>) => {
      const message = action.payload;
      
      // Filter out error messages and technical messages from user view
      const errorKeywords = ['Invalid message format', 'Authentication failed', 'technical difficulties', 'error', 'failed'];
      const isErrorMessage = message.content && errorKeywords.some(keyword => 
        message.content!.toLowerCase().includes(keyword.toLowerCase())
      );
      
      if (isErrorMessage) {
        console.warn('Hiding error message from user:', message.content);
        return;
      }
      
      // Don't add messages without content (except for system messages with recommendations)
      if (!message.content && !message.recommendations?.length && message.type !== 'system') {
        console.warn('Skipping empty message:', message);
        return;
      }
      
      const chatMessage: ChatMessage = {
        ...message,
        id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        isFromUser: message.type === 'user_message',
        isRead: message.type === 'user_message' || state.isOpen, // Auto-read user messages and messages when chat is open
      };

      state.messages.push(chatMessage);
      state.lastMessageTimestamp = message.timestamp;

      // Update unread count for non-user messages when chat is closed
      if (!chatMessage.isFromUser && !state.isOpen) {
        state.unreadCount += 1;
      }

      // Clear typing indicator when receiving AI response
      if (message.type === 'ai_response') {
        state.isTyping = false;
      }

      // Set typing for AI responses
      if (message.type === 'ai_response' && message.content) {
        // This could trigger typing animation
      }
    },

    updateMessage: (state, action: PayloadAction<{ id: string; updates: Partial<ChatMessage> }>) => {
      const { id, updates } = action.payload;
      const messageIndex = state.messages.findIndex(msg => msg.id === id);
      if (messageIndex !== -1) {
        state.messages[messageIndex] = { ...state.messages[messageIndex], ...updates };
      }
    },

    removeMessage: (state, action: PayloadAction<string>) => {
      state.messages = state.messages.filter(msg => msg.id !== action.payload);
    },

    clearMessages: (state) => {
      state.messages = [];
      state.unreadCount = 0;
      state.lastMessageTimestamp = null;
    },

    markMessagesAsRead: (state) => {
      state.messages.forEach(msg => {
        if (!msg.isFromUser) {
          msg.isRead = true;
        }
      });
      state.unreadCount = 0;
    },

    // Error handling
    setChatError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },

    clearError: (state) => {
      state.error = null;
    },

    // Settings
    updateSettings: (state, action: PayloadAction<Partial<ChatState['settings']>>) => {
      state.settings = { ...state.settings, ...action.payload };
    },

    // Reset connection attempts
    resetConnectionAttempts: (state) => {
      state.connectionAttempts = 0;
    },

    // Handle system messages
    addSystemMessage: (state, action: PayloadAction<string>) => {
      const systemMessage: ChatMessage = {
        id: `sys_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        type: 'system',
        content: action.payload,
        timestamp: new Date().toISOString(),
        isFromUser: false,
        isRead: state.isOpen,
      };
      state.messages.push(systemMessage);
      
      if (!state.isOpen) {
        state.unreadCount += 1;
      }
    },

    // Handle product recommendations
    addProductRecommendation: (state, action: PayloadAction<{
      content: string;
      recommendations: ProductRecommendation[];
    }>) => {
      const { content, recommendations } = action.payload;
      const aiMessage: ChatMessage = {
        id: `ai_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        type: 'ai_response',
        content,
        recommendations,
        timestamp: new Date().toISOString(),
        isFromUser: false,
        isRead: state.isOpen,
      };
      
      state.messages.push(aiMessage);
      state.isTyping = false;
      
      if (!state.isOpen) {
        state.unreadCount += 1;
      }
    },
  },
  extraReducers: (builder) => {
    builder
      // Connect to chat
      .addCase(connectToChat.pending, (state) => {
        state.isConnecting = true;
        state.error = null;
      })
      .addCase(connectToChat.fulfilled, (state) => {
        state.isConnecting = false;
        state.isConnected = true;
        state.error = null;
        state.connectionAttempts = 0;
      })
      .addCase(connectToChat.rejected, (state, action) => {
        state.isConnecting = false;
        state.isConnected = false;
        state.error = action.payload as string;
      })
      
      // Send message
      .addCase(sendChatMessage.pending, (state) => {
        // Message optimistically added in the thunk return
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        // Message already added optimistically, just clear any error
        state.error = null;
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.error = action.payload as string;
        // Could implement message retry logic here
      });
  },
});

// Export actions
export const {
  toggleChat,
  openChat,
  closeChat,
  setConnectionStatus,
  setConnecting,
  setTyping,
  addMessage,
  updateMessage,
  removeMessage,
  clearMessages,
  markMessagesAsRead,
  setChatError,
  clearError,
  updateSettings,
  resetConnectionAttempts,
  addSystemMessage,
  addProductRecommendation,
} = chatSlice.actions;

// Selectors
export const selectChatState = (state: { chat: ChatState }) => state.chat;
export const selectChatMessages = (state: { chat: ChatState }) => state.chat.messages;
export const selectChatIsOpen = (state: { chat: ChatState }) => state.chat.isOpen;
export const selectChatIsConnected = (state: { chat: ChatState }) => state.chat.isConnected;
export const selectChatUnreadCount = (state: { chat: ChatState }) => state.chat.unreadCount;
export const selectChatError = (state: { chat: ChatState }) => state.chat.error;
export const selectChatSettings = (state: { chat: ChatState }) => state.chat.settings;

export default chatSlice.reducer;