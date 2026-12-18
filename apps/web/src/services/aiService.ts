/**
 * AI Service - FastAPI Integration
 * 
 * Handles communication with the FastAPI AI service
 */

import api from './api';

const AI_API_BASE_URL = import.meta.env.VITE_AI_API_BASE_URL || 'http://localhost:3001';

export const aiService = {
  /**
   * Check AI service health
   */
  checkHealth: async () => {
    try {
      const response = await fetch(`${AI_API_BASE_URL}/api/v1/auth/health`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data
        };
      }
      
      return {
        success: false,
        error: 'Health check failed'
      };
    } catch (error) {
      console.error('AI service health check failed:', error);
      return {
        success: false,
        error: 'Network error'
      };
    }
  },

  /**
   * Start a new conversation
   */
  startConversation: async (userId: string, context: any = {}) => {
    try {
      const response = await fetch(`${AI_API_BASE_URL}/api/v1/chat/conversation/start`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          user_id: userId,
          context
        })
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data
        };
      }
      
      return {
        success: false,
        error: 'Failed to start conversation'
      };
    } catch (error) {
      console.error('Failed to start conversation:', error);
      return {
        success: false,
        error: 'Network error'
      };
    }
  },

  /**
   * End a conversation
   */
  endConversation: async (conversationId: string) => {
    try {
      const response = await fetch(`${AI_API_BASE_URL}/api/v1/chat/conversation/${conversationId}/end`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data
        };
      }
      
      return {
        success: false,
        error: 'Failed to end conversation'
      };
    } catch (error) {
      console.error('Failed to end conversation:', error);
      return {
        success: false,
        error: 'Network error'
      };
    }
  },

  /**
   * Send a chat message
   */
  sendMessage: async (message: string, conversationId: string, context: any = {}) => {
    try {
      const response = await fetch(`${AI_API_BASE_URL}/api/v1/chat/message`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message,
          conversation_id: conversationId,
          context
        })
      });

      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data
        };
      }
      
      return {
        success: false,
        error: 'Failed to send message'
      };
    } catch (error) {
      console.error('Failed to send message:', error);
      return {
        success: false,
        error: 'Network error'
      };
    }
  }
};

export default aiService;