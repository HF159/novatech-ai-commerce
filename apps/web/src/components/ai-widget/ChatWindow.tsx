/**
 * Chat Window Component
 * 
 * Main chat interface for the Nova AI Widget featuring:
 * - Real-time messaging with typing indicators
 * - Message history with persistence
 * - Product recommendations display
 * - Responsive design for all devices
 * - Error handling and recovery
 */

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChatMessage } from './ChatMessage';
import { MessageInput } from './MessageInput';
import { TypingIndicator } from './TypingIndicator';
import { ConnectionStatus } from './ConnectionStatus';
import { ProductRecommendations } from './ProductRecommendations';
import { WebSocketManager } from './WebSocketManager';
import LoadingSpinner from '../shared/LoadingSpinner';

interface ChatWindowProps {
  isOpen: boolean;
  connectionStatus: 'disconnected' | 'connecting' | 'connected' | 'error';
  onClose: () => void;
  onMinimize: () => void;
  wsManager: WebSocketManager | null;
  user: any;
  branding: {
    logo?: string;
    primaryColor?: string;
    companyName?: string;
  };
}

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  processing_time?: number;
  user_intent?: string;
  function_calls?: any[];
  recommendations?: any[];
  metadata?: any;
}

interface ChatState {
  messages: Message[];
  isTyping: boolean;
  isLoading: boolean;
  error: string | null;
  conversationId: string | null;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
  isOpen,
  connectionStatus,
  onClose,
  onMinimize,
  wsManager,
  user,
  branding
}) => {
  // Chat state
  const [chatState, setChatState] = useState<ChatState>({
    messages: [],
    isTyping: false,
    isLoading: false,
    error: null,
    conversationId: null
  });

  // Refs for scroll management and input
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<any>(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  /**
   * Load conversation history on mount
   */
  const loadConversationHistory = useCallback(async () => {
    if (!user?.id) return;

    setChatState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://192.168.10.104:8003';
      const response = await fetch(`${aiApiUrl}/api/v1/chat/history?user_id=${user.id}&limit=50`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success && data.conversation) {
          const formattedMessages: Message[] = data.conversation.messages.map((msg: any) => ({
            id: msg.message_id,
            content: msg.content,
            role: msg.role,
            timestamp: new Date(msg.timestamp),
            processing_time: msg.processing_time,
            user_intent: msg.user_intent,
            function_calls: msg.function_calls || [],
            recommendations: msg.recommendations || [],
            metadata: msg.metadata
          }));

          setChatState(prev => ({
            ...prev,
            messages: formattedMessages,
            conversationId: data.conversation.conversation_id,
            isLoading: false
          }));
        }
      }
    } catch (error) {
      console.error('Failed to load conversation history:', error);
      setChatState(prev => ({ 
        ...prev, 
        isLoading: false,
        error: 'Failed to load conversation history'
      }));
    }
  }, [user?.id]);

  /**
   * Send message via WebSocket or REST API fallback
   */
  const sendMessage = useCallback(async (content: string) => {
    if (!content.trim() || !user?.id) return;

    const userMessage: Message = {
      id: `user_${Date.now()}`,
      content: content.trim(),
      role: 'user',
      timestamp: new Date()
    };

    // Add user message immediately
    setChatState(prev => ({
      ...prev,
      messages: [...prev.messages, userMessage],
      isTyping: true,
      error: null
    }));

    try {
      if (wsManager && connectionStatus === 'connected') {
        // Send via WebSocket
        await wsManager.sendMessage({
          type: 'message',
          content: content.trim(),
          user_id: user.id.toString(),
          timestamp: new Date().toISOString(),
          metadata: {
            page_url: window.location.href,
            session_id: chatState.conversationId
          }
        });
      } else {
        // Fallback to REST API
        const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://192.168.10.104:8003';
        const response = await fetch(`${aiApiUrl}/api/v1/chat/message`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            message: content.trim(),
            conversation_id: chatState.conversationId,
            context: {
              page_url: window.location.href,
              user_agent: navigator.userAgent,
              session_id: chatState.conversationId
            }
          })
        });

        if (response.ok) {
          const data = await response.json();
          if (data.success && data.response) {
            const aiMessage: Message = {
              id: data.response.message_id,
              content: data.response.content,
              role: 'assistant',
              timestamp: new Date(data.response.timestamp),
              processing_time: data.response.processing_time,
              user_intent: data.response.user_intent,
              function_calls: data.response.function_calls || [],
              recommendations: data.response.recommendations || []
            };

            setChatState(prev => ({
              ...prev,
              messages: [...prev.messages, aiMessage],
              isTyping: false,
              conversationId: data.response.conversation_id
            }));
          }
        } else {
          throw new Error('Failed to send message');
        }
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      setChatState(prev => ({
        ...prev,
        isTyping: false,
        error: 'Failed to send message. Please try again.'
      }));
    }
  }, [user?.id, wsManager, connectionStatus, chatState.conversationId]);

  /**
   * Handle WebSocket message reception
   */
  const handleWebSocketMessage = useCallback((message: any) => {
    switch (message.type) {
      case 'ai_response':
      case 'chat':
        const aiMessage: Message = {
          id: message.message_id || `ai_${Date.now()}`,
          content: message.content,
          role: 'assistant',
          timestamp: new Date(message.timestamp),
          processing_time: message.processing_time,
          user_intent: message.user_intent,
          function_calls: message.function_calls || [],
          recommendations: message.recommendations || [],
          metadata: message.metadata
        };

        setChatState(prev => ({
          ...prev,
          messages: [...prev.messages, aiMessage],
          isTyping: false,
          conversationId: message.conversation_id || prev.conversationId
        }));
        break;

      case 'typing':
      case 'ai_typing_start':
        setChatState(prev => ({ ...prev, isTyping: true }));
        break;

      case 'ai_typing_stop':
        setChatState(prev => ({ ...prev, isTyping: false }));
        break;

      case 'error':
        setChatState(prev => ({
          ...prev,
          isTyping: false,
          error: message.message || 'An error occurred'
        }));
        break;

      default:
        console.log('Unknown message type:', message.type);
    }
  }, []);

  /**
   * Set up WebSocket event listeners
   */
  useEffect(() => {
    if (wsManager) {
      wsManager.on('message', handleWebSocketMessage);
      
      return () => {
        wsManager.off('message', handleWebSocketMessage);
      };
    }
  }, [wsManager, handleWebSocketMessage]);

  /**
   * Load conversation history when component mounts
   */
  useEffect(() => {
    if (isOpen && user?.id) {
      loadConversationHistory();
    }
  }, [isOpen, user?.id, loadConversationHistory]);

  /**
   * Auto-scroll to bottom when messages change
   */
  useEffect(() => {
    scrollToBottom();
  }, [chatState.messages, chatState.isTyping, scrollToBottom]);

  /**
   * Focus input when window opens
   */
  useEffect(() => {
    if (isOpen && inputRef.current) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isOpen]);

  /**
   * Welcome message for new conversations
   */
  const welcomeMessage = chatState.messages.length === 0 && !chatState.isLoading;

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="fixed bottom-20 right-4 w-96 h-[32rem] backdrop-blur-xl bg-white/95 rounded-2xl shadow-2xl border border-white/20 flex flex-col overflow-hidden"
          initial={{ opacity: 0, scale: 0.8, y: 20, rotateX: -10 }}
          animate={{ opacity: 1, scale: 1, y: 0, rotateX: 0 }}
          exit={{ opacity: 0, scale: 0.8, y: 20, rotateX: 10 }}
          transition={{ 
            duration: 0.4, 
            ease: "easeOut",
            type: "spring",
            stiffness: 300,
            damping: 25
          }}
          style={{ 
            boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25), 0 0 0 1px rgba(255, 255, 255, 0.2) inset'
          }}
        >
          {/* Decorative Background Pattern */}
          <div className="absolute inset-0 bg-gradient-to-br from-blue-50/50 via-purple-50/30 to-pink-50/50 pointer-events-none" />
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(59,130,246,0.1),transparent_70%)] pointer-events-none" />
          
          {/* Header */}
          <div className="relative bg-gradient-to-r from-blue-600 to-purple-700 text-white p-4 flex items-center justify-between backdrop-blur-sm">
            {/* Header Background Pattern */}
            <div className="absolute inset-0 bg-gradient-to-r from-white/10 via-transparent to-white/10 pointer-events-none" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_80%,rgba(255,255,255,0.1),transparent_40%)] pointer-events-none" />
            
            <div className="flex items-center space-x-3 relative z-10">
              {branding.logo ? (
                <motion.img 
                  src={branding.logo} 
                  alt="Nova AI" 
                  className="w-9 h-9 rounded-full shadow-lg"
                  initial={{ rotate: -180, opacity: 0 }}
                  animate={{ rotate: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 0.2 }}
                />
              ) : (
                <motion.div
                  className="w-9 h-9 rounded-full bg-white/20 flex items-center justify-center backdrop-blur-sm"
                  initial={{ rotate: -180, opacity: 0 }}
                  animate={{ rotate: 0, opacity: 1 }}
                  transition={{ duration: 0.6, delay: 0.2 }}
                >
                  <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                </motion.div>
              )}
              
              <div>
                <motion.h3 
                  className="font-semibold text-sm drop-shadow-sm"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.4, delay: 0.3 }}
                >
                  {branding.companyName || 'Nova AI'} Assistant
                </motion.h3>
                <motion.p 
                  className="text-xs opacity-90 drop-shadow-sm"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.4, delay: 0.4 }}
                >
                  {user?.name ? `Hi ${user.name}! 👋` : 'How can I help you today?'}
                </motion.p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2 relative z-10">
              {/* Connection Status */}
              <ConnectionStatus status={connectionStatus} />
              
              {/* Minimize Button */}
              <motion.button
                onClick={onMinimize}
                className="p-2 hover:bg-white/20 rounded-lg transition-all duration-200 backdrop-blur-sm"
                aria-label="Minimize chat"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
              >
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                </svg>
              </motion.button>
              
              {/* Close Button */}
              <motion.button
                onClick={onClose}
                className="p-2 hover:bg-white/20 rounded-lg transition-all duration-200 backdrop-blur-sm"
                aria-label="Close chat"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
              >
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </motion.button>
            </div>
          </div>

          {/* Messages Container */}
          <div 
            ref={messagesContainerRef}
            className="flex-1 overflow-y-auto p-4 space-y-4 relative"
            style={{
              background: 'linear-gradient(135deg, rgba(249, 250, 251, 0.8), rgba(243, 244, 246, 0.6))',
              backdropFilter: 'blur(10px)'
            }}
          >
            {/* Subtle Background Pattern */}
            <div className="absolute inset-0 opacity-30 pointer-events-none">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_25%_25%,rgba(59,130,246,0.05),transparent_50%)]" />
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_75%_75%,rgba(168,85,247,0.05),transparent_50%)]" />
            </div>
            
            <div className="relative z-10">
              {chatState.isLoading ? (
                <motion.div 
                  className="flex flex-col justify-center items-center h-32"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.4 }}
                >
                  <LoadingSpinner size="md" />
                  <p className="text-sm text-gray-500 mt-3">Loading conversation...</p>
                </motion.div>
              ) : welcomeMessage ? (
                <motion.div 
                  className="text-center py-8"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5 }}
                >
                  <div className="mb-6">
                    {branding.logo ? (
                      <motion.img 
                        src={branding.logo} 
                        alt="Nova AI" 
                        className="w-16 h-16 mx-auto mb-4 rounded-full shadow-lg"
                        initial={{ scale: 0, rotate: -180 }}
                        animate={{ scale: 1, rotate: 0 }}
                        transition={{ duration: 0.6, delay: 0.2 }}
                      />
                    ) : (
                      <motion.div
                        className="w-16 h-16 mx-auto mb-4 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg"
                        initial={{ scale: 0, rotate: -180 }}
                        animate={{ scale: 1, rotate: 0 }}
                        transition={{ duration: 0.6, delay: 0.2 }}
                      >
                        <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                        </svg>
                      </motion.div>
                    )}
                    
                    <motion.h4 
                      className="font-semibold text-lg text-gray-800 mb-3"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.4, delay: 0.4 }}
                    >
                      Welcome to {branding.companyName || 'Nova AI'} Assistant! ✨
                    </motion.h4>
                    
                    <motion.p 
                      className="text-sm text-gray-600 mb-4 leading-relaxed"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.4, delay: 0.5 }}
                    >
                      I can help you find products, check orders, answer questions, and provide personalized recommendations.
                    </motion.p>
                  </div>
                  
                  <motion.div 
                    className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl p-4 border border-blue-100"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.6 }}
                  >
                    <div className="text-xs text-gray-600 mb-2 font-medium">💡 Try asking:</div>
                    <div className="flex flex-wrap gap-2">
                      {[
                        "Show me my recent orders",
                        "Help me find wireless headphones",
                        "What are today's deals?"
                      ].map((suggestion, index) => (
                        <motion.button
                          key={index}
                          className="text-xs bg-white/70 hover:bg-white/90 text-gray-700 px-3 py-1.5 rounded-full transition-all duration-200 backdrop-blur-sm border border-white/50"
                          whileHover={{ scale: 1.05 }}
                          whileTap={{ scale: 0.95 }}
                          onClick={() => sendMessage(suggestion)}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ duration: 0.3, delay: 0.7 + index * 0.1 }}
                        >
                          "{suggestion}"
                        </motion.button>
                      ))}
                    </div>
                  </motion.div>
                </motion.div>
              ) : (
                <>
                  {chatState.messages.map((message, index) => (
                    <motion.div 
                      key={message.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3, delay: index * 0.1 }}
                    >
                      <ChatMessage message={message} />
                      {message.recommendations && message.recommendations.length > 0 && (
                        <ProductRecommendations 
                          recommendations={message.recommendations}
                          className="mt-2"
                        />
                      )}
                    </motion.div>
                  ))}
                  
                  {chatState.isTyping && <TypingIndicator />}
                  
                  {chatState.error && (
                    <motion.div 
                      className="bg-red-50/90 backdrop-blur-sm border border-red-200 rounded-xl p-4 shadow-sm"
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ duration: 0.3 }}
                    >
                      <div className="flex items-center">
                        <div className="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center mr-3">
                          <svg className="w-4 h-4 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                          </svg>
                        </div>
                        <span className="text-sm text-red-700 font-medium">{chatState.error}</span>
                      </div>
                      <motion.button
                        onClick={() => setChatState(prev => ({ ...prev, error: null }))}
                        className="mt-3 text-xs text-red-600 hover:text-red-800 transition-colors px-2 py-1 rounded-md hover:bg-red-100"
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        Dismiss
                      </motion.button>
                    </motion.div>
                  )}
                </>
              )}
            </div>
            
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="relative border-t border-white/20 backdrop-blur-sm bg-white/90 p-4">
            {/* Subtle Background Pattern */}
            <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/50 to-transparent pointer-events-none" />
            
            <div className="relative z-10">
              <MessageInput
                ref={inputRef}
                onSendMessage={sendMessage}
                disabled={chatState.isLoading || connectionStatus === 'error'}
                placeholder={
                  connectionStatus === 'connected' 
                    ? "Type your message..."
                    : connectionStatus === 'connecting'
                      ? "Connecting..."
                      : "Connection error - messages will use fallback"
                }
              />
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};