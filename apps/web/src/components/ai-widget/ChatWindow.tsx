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
import { globalWebSocketManager } from './GlobalWebSocketManager';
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
    error: null,
    conversationId: null
  });

  // Refs for scroll management and input
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<any>(null);

  // Auto-scroll to bottom when new messages are added
  const scrollToBottom = useCallback(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, []);

  /**
   * Start a new conversation
   */
  const startConversation = useCallback(async () => {
    if (!user?.id) return;

    setChatState(prev => ({ ...prev, error: null }));

    try {
      const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://localhost:3001';
      const response = await fetch(`${aiApiUrl}/api/v1/chat/conversation/start`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          user_id: user.id.toString(),
          context: {
            page_url: window.location.href,
            user_agent: navigator.userAgent
          }
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success && data.conversation_id) {
          setChatState(prev => ({
            ...prev,
            conversationId: data.conversation_id,
            messages: []
          }));
          return data.conversation_id;
        }
      }
    } catch (error) {
      console.error('Failed to start conversation:', error);
      setChatState(prev => ({ 
        ...prev, 
        error: 'Failed to start conversation'
      }));
    }
    return null;
  }, [user?.id]);

  /**
   * End current conversation
   */
  const endConversation = useCallback(async () => {
    if (!chatState.conversationId) return;

    try {
      const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://localhost:3001';
      const response = await fetch(`${aiApiUrl}/api/v1/chat/conversation/${chatState.conversationId}/end`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        setChatState(prev => ({
          ...prev,
          conversationId: null,
          messages: []
        }));
      }
    } catch (error) {
      console.error('Failed to end conversation:', error);
    }
  }, [chatState.conversationId]);

  /**
   * Send typing indicator
   */
  const sendTypingIndicator = useCallback((isTyping: boolean) => {
    if (connectionStatus === 'connected' && user?.id) {
      const conversationId = globalWebSocketManager.getConversationId() || chatState.conversationId;
      globalWebSocketManager.sendMessageNoAck({
        type: 'typing',
        is_typing: isTyping,
        user_id: user.id.toString(),
        conversation_id: conversationId,
        timestamp: new Date().toISOString()
      }).catch(console.error);
    }
  }, [connectionStatus, user?.id, chatState.conversationId]);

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
    
    // Scroll to bottom after adding user message
    setTimeout(() => scrollToBottom(), 100);

    // Send typing indicator
    sendTypingIndicator(true);

    // Add user message to global state
    globalWebSocketManager.addMessage(userMessage);

    try {
      if (connectionStatus === 'connected') {
        // Get conversation ID from global manager
        const conversationId = globalWebSocketManager.getConversationId() || chatState.conversationId;
        
        // Send via WebSocket using FastAPI spec format (no acknowledgment needed)
        await globalWebSocketManager.sendMessageNoAck({
          type: 'chat',
          content: content.trim(),
          user_id: user.id.toString(),
          conversation_id: conversationId,
          timestamp: new Date().toISOString()
        });
      } else {
        // Fallback to REST API
        const aiApiUrl = import.meta.env.VITE_AI_API_BASE_URL || 'http://localhost:3001';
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
              user_agent: navigator.userAgent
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
    } finally {
      // Stop typing indicator
      sendTypingIndicator(false);
    }
  }, [user?.id, wsManager, connectionStatus, chatState.conversationId, sendTypingIndicator]);

  /**
   * Handle WebSocket message reception (FastAPI spec)
   */
  const handleWebSocketMessage = useCallback((message: any) => {
    console.log('🎯 ChatWindow received WebSocket message:', message);
    
    switch (message.type) {
      case 'chat':
        // AI chat response
        const aiMessage: Message = {
          id: message.message_id || `ai_${Date.now()}`,
          content: message.content,
          role: 'assistant',
          timestamp: new Date(message.timestamp || Date.now()),
          processing_time: message.processing_time,
          user_intent: message.user_intent,
          function_calls: message.function_calls || [],
          recommendations: message.recommendations || [],
          metadata: {
            tokens_used: message.tokens_used,
            entities_found: message.entities_found,
            ...message.metadata
          }
        };

        console.log('✅ Adding AI message to chat:', aiMessage);
        setChatState(prev => ({
          ...prev,
          messages: [...prev.messages, aiMessage],
          isTyping: false,
          conversationId: message.conversation_id || prev.conversationId
        }));
        // Scroll to bottom after adding AI message
        setTimeout(() => scrollToBottom(), 100);
        break;

      case 'system':
        // System notifications
        console.log('📢 System message:', message.content);
        if (message.system_type === 'success') {
          // Handle success notifications
          setChatState(prev => ({ ...prev, error: null }));
        }
        break;

      case 'typing_ack':
        // Typing indicator acknowledgment
        console.log('⌨️ Typing acknowledgment in ChatWindow:', message);
        break;

      case 'error':
        // Error messages
        setChatState(prev => ({
          ...prev,
          isTyping: false,
          error: message.content || 'An error occurred'
        }));
        break;

      default:
        console.log('❓ Unknown message type:', message.type);
    }
  }, []);

  /**
   * Handle system messages
   */
  const handleSystemMessage = useCallback((message: any) => {
    console.log('📢 System message received:', message);
    if (message.system_type === 'success') {
      setChatState(prev => ({ ...prev, error: null }));
    }
  }, []);

  /**
   * Set up WebSocket event listeners
   */
  useEffect(() => {
    // Listen to global WebSocket manager instead of the wsManager prop
    globalWebSocketManager.on('message', handleWebSocketMessage);
    globalWebSocketManager.on('system', handleSystemMessage);
    
    return () => {
      globalWebSocketManager.off('message', handleWebSocketMessage);
      globalWebSocketManager.off('system', handleSystemMessage);
    };
  }, [handleWebSocketMessage, handleSystemMessage]);

  /**
   * Auto-scroll to bottom when messages change
   */
  useEffect(() => {
    scrollToBottom();
  }, [chatState.messages, scrollToBottom]);

  /**
   * Initialize conversation and load persistent messages when component mounts
   */
  useEffect(() => {
    if (isOpen && user?.id) {
      // Get existing conversation ID and messages from global manager
      const conversationId = globalWebSocketManager.getConversationId();
      const messages = globalWebSocketManager.getMessages();
      
      if (conversationId && messages) {
        // Load existing conversation
        setChatState(prev => ({
          ...prev,
          conversationId,
          messages: messages.map((msg: any) => ({
            id: msg.message_id || msg.id || `msg_${Date.now()}`,
            content: msg.content,
            role: msg.role || 'assistant',
            timestamp: new Date(msg.timestamp || Date.now()),
            processing_time: msg.processing_time,
            user_intent: msg.user_intent,
            function_calls: msg.function_calls || [],
            recommendations: msg.recommendations || [],
            metadata: msg.metadata
          }))
        }));
      } else if (!conversationId) {
        // Start new conversation if none exists
        startConversation();
      }
    }
  }, [isOpen, user?.id, startConversation]);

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
  const welcomeMessage = chatState.messages.length === 0;

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="fixed bottom-4 right-4 w-[min(90vw,420px)] h-[min(85vh,700px)] max-w-md backdrop-blur-2xl bg-gradient-to-br from-white/90 via-white/80 to-white/70 rounded-3xl shadow-2xl border border-white/30 flex flex-col overflow-hidden md:w-[min(40vw,480px)] md:h-[min(80vh,720px)] lg:w-[min(35vw,520px)] lg:h-[min(75vh,750px)]"
          initial={{ opacity: 0, scale: 0.7, y: 50, rotateX: -15, rotateY: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0, rotateX: 0, rotateY: 0 }}
          exit={{ opacity: 0, scale: 0.7, y: 50, rotateX: 15, rotateY: -10 }}
          transition={{ 
            duration: 0.6, 
            ease: [0.16, 1, 0.3, 1],
            type: "spring",
            stiffness: 200,
            damping: 20
          }}
          style={{ 
            boxShadow: '0 40px 80px -20px rgba(0, 0, 0, 0.3), 0 0 0 1px rgba(255, 255, 255, 0.3) inset, 0 0 200px rgba(59, 130, 246, 0.1)'
          }}
        >
          {/* Advanced Background Pattern */}
          <div className="absolute inset-0 pointer-events-none">
            <div className="absolute inset-0 bg-gradient-to-br from-blue-50/60 via-purple-50/40 to-pink-50/60" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_20%,rgba(59,130,246,0.15),transparent_50%)]" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_80%,rgba(168,85,247,0.1),transparent_50%)]" />
            <div className="absolute inset-0 bg-[conic-gradient(from_0deg_at_50%_50%,rgba(59,130,246,0.03),rgba(168,85,247,0.03),rgba(236,72,153,0.03),rgba(59,130,246,0.03))]" />
            
            {/* Animated mesh gradient */}
            <div className="absolute inset-0 opacity-30">
              <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-blue-400/10 via-transparent to-purple-400/10 animate-pulse" style={{ animationDuration: '4s' }} />
              <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-tl from-purple-400/10 via-transparent to-pink-400/10 animate-pulse" style={{ animationDuration: '6s', animationDelay: '2s' }} />
            </div>
            
            {/* Floating geometric shapes */}
            {[...Array(12)].map((_, i) => (
              <div
                key={i}
                className="absolute rounded-full bg-gradient-to-br from-blue-400/10 to-purple-400/10 blur-sm"
                style={{
                  width: `${Math.random() * 30 + 10}px`,
                  height: `${Math.random() * 30 + 10}px`,
                  left: `${Math.random() * 100}%`,
                  top: `${Math.random() * 100}%`,
                  animation: `float ${3 + Math.random() * 4}s ease-in-out infinite`,
                  animationDelay: `${Math.random() * 2}s`
                }}
              />
            ))}
          </div>
          
          {/* Enhanced Header */}
          <div className="relative bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-700 text-white p-6 flex items-center justify-between backdrop-blur-sm">
            {/* Dynamic Header Background */}
            <div className="absolute inset-0 bg-gradient-to-r from-white/15 via-white/5 to-white/15 pointer-events-none" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_80%,rgba(255,255,255,0.15),transparent_40%)] pointer-events-none" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_20%,rgba(255,255,255,0.1),transparent_40%)] pointer-events-none" />
            
            {/* Animated particles in header */}
            <div className="absolute inset-0 overflow-hidden">
              {[...Array(6)].map((_, i) => (
                <div
                  key={i}
                  className="absolute w-1 h-1 bg-white/40 rounded-full animate-ping"
                  style={{
                    left: `${Math.random() * 100}%`,
                    top: `${Math.random() * 100}%`,
                    animationDelay: `${Math.random() * 2}s`,
                    animationDuration: `${2 + Math.random() * 2}s`
                  }}
                />
              ))}
            </div>
            
            <div className="flex items-center space-x-3 relative z-10">
              {branding.logo ? (
                <motion.img 
                  src={branding.logo} 
                  alt="Nova AI" 
                  className="w-9 h-9 rounded-xl object-cover shadow-lg"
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
                <div>
                  <motion.h3 
                    className="font-bold text-lg drop-shadow-sm bg-gradient-to-r from-white to-blue-100 bg-clip-text text-transparent"
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.4, delay: 0.3 }}
                  >
                    {branding.companyName || 'Nova AI'}
                  </motion.h3>
                  <motion.p 
                    className="text-sm opacity-95 drop-shadow-sm flex items-center gap-2"
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.4, delay: 0.4 }}
                  >
                    <span className="inline-flex items-center gap-1">
                      <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse inline-block" />
                      {user?.name ? `Hi ${user.name}! 👋` : 'AI Assistant Online'}
                    </span>
                  </motion.p>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-2 relative z-10">
              <div className="flex items-center space-x-3 relative z-10">
                {/* Enhanced Connection Status */}
                <div className="flex items-center space-x-2">
                  <ConnectionStatus status={connectionStatus} />
                  <span className="text-xs opacity-75">
                    {connectionStatus === 'connected' ? 'Live' : connectionStatus === 'connecting' ? 'Connecting...' : 'Offline'}
                  </span>
                </div>
                
                {/* Action Buttons */}
                <div className="flex items-center space-x-1">
                  {/* Minimize Button */}
                  <motion.button
                    onClick={onMinimize}
                    className="p-2.5 hover:bg-white/20 rounded-xl transition-all duration-200 backdrop-blur-sm group"
                    aria-label="Minimize chat"
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                  >
                    <svg className="w-4 h-4 group-hover:scale-110 transition-transform" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                    </svg>
                  </motion.button>
                  
                  {/* Close Button */}
                  <motion.button
                    onClick={onClose}
                    className="p-2.5 hover:bg-white/20 rounded-xl transition-all duration-200 backdrop-blur-sm group"
                    aria-label="Close chat"
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                  >
                    <svg className="w-4 h-4 group-hover:scale-110 transition-transform" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                    </svg>
                  </motion.button>
                </div>
              </div>
            </div>
          </div>

          {/* Enhanced Messages Container */}
          <div 
            ref={messagesContainerRef}
            className="flex-1 overflow-y-auto p-4 space-y-4 relative md:p-6 md:space-y-6 min-h-0"
            style={{
              background: 'linear-gradient(135deg, rgba(249, 250, 251, 0.4), rgba(243, 244, 246, 0.2))',
              backdropFilter: 'blur(20px)',
              maxHeight: 'calc(100% - 140px)' // Account for header and input field
            }}
          >
            {/* Enhanced Background Pattern */}
            <div className="absolute inset-0 opacity-40 pointer-events-none">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_25%_25%,rgba(59,130,246,0.08),transparent_50%)]" />
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_75%_75%,rgba(168,85,247,0.08),transparent_50%)]" />
              <div className="absolute inset-0 bg-[conic-gradient(from_0deg_at_50%_50%,rgba(59,130,246,0.02),rgba(168,85,247,0.02),rgba(236,72,153,0.02),rgba(59,130,246,0.02))]" />
              
              {/* Grid pattern */}
              <div className="absolute inset-0 opacity-20" style={{
                backgroundImage: `radial-gradient(circle at 1px 1px, rgba(59,130,246,0.15) 1px, transparent 0)`,
                backgroundSize: '20px 20px'
              }} />
            </div>
            
            <div className="relative z-10">
              {welcomeMessage ? (
                <motion.div 
                  className="text-center py-2 md:py-4"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5 }}
                >
                  <div className="mb-4">
                    {branding.logo ? (
                      <motion.img 
                        src={branding.logo} 
                        alt="Nova AI" 
                        className="w-10 h-10 md:w-12 md:h-12 mx-auto mb-2 md:mb-3 rounded-xl object-cover shadow-lg"
                        initial={{ scale: 0, rotate: -180 }}
                        animate={{ scale: 1, rotate: 0 }}
                        transition={{ duration: 0.6, delay: 0.2 }}
                      />
                    ) : (
                      <motion.div
                        className="w-10 h-10 md:w-12 md:h-12 mx-auto mb-2 md:mb-3 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg"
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
                      className="font-bold text-lg md:text-xl bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-600 bg-clip-text text-transparent mb-2 md:mb-3"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.4, delay: 0.4 }}
                    >
                      Welcome to {branding.companyName || 'Nova AI'}! ✨
                    </motion.h4>
                    
                    <motion.p 
                      className="text-xs md:text-sm text-gray-700 mb-3 md:mb-4 leading-relaxed"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.4, delay: 0.5 }}
                    >
                      I'm your intelligent shopping assistant powered by AI. I can help you find products, track orders, answer questions, and provide personalized recommendations.
                    </motion.p>
                  </div>
                  
                  <motion.div 
                    className="bg-gradient-to-br from-blue-50/80 via-purple-50/60 to-pink-50/80 rounded-2xl p-4 md:p-6 border border-blue-100/50 backdrop-blur-sm"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.6 }}
                  >
                    <div className="text-sm text-gray-700 mb-3 md:mb-4 font-semibold flex items-center gap-2">
                      <span className="text-lg">💡</span>
                      Quick Start - Try asking:
                    </div>
                    <div className="space-y-2 md:space-y-3">
                      {[
                        { text: "Show me my recent orders", icon: "📦" },
                        { text: "Help me find wireless headphones", icon: "🎧" },
                        { text: "What are today's deals?", icon: "🔥" }
                      ].map((suggestion, index) => (
                        <motion.button
                          key={index}
                          className="w-full text-left bg-white/80 hover:bg-white/95 text-gray-700 px-4 py-3 rounded-xl transition-all duration-200 backdrop-blur-sm border border-white/60 hover:border-blue-200 shadow-sm hover:shadow-md group"
                          whileHover={{ scale: 1.02, x: 4 }}
                          whileTap={{ scale: 0.98 }}
                          onClick={() => sendMessage(suggestion.text)}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ duration: 0.3, delay: 0.7 + index * 0.1 }}
                        >
                          <div className="flex items-center gap-3">
                            <span className="text-xl group-hover:scale-110 transition-transform">{suggestion.icon}</span>
                            <span className="text-sm font-medium">{suggestion.text}</span>
                          </div>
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

          {/* Enhanced Input Area */}
          <div className="relative border-t border-white/30 backdrop-blur-xl bg-gradient-to-r from-white/95 via-white/90 to-white/95 p-4 md:p-6 flex-shrink-0">
            {/* Enhanced Background Pattern */}
            <div className="absolute inset-0 bg-gradient-to-r from-blue-50/30 via-purple-50/20 to-pink-50/30 pointer-events-none" />
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(59,130,246,0.05),transparent_70%)] pointer-events-none" />
            
            {/* Floating particles */}
            <div className="absolute inset-0 overflow-hidden pointer-events-none">
              {[...Array(3)].map((_, i) => (
                <div
                  key={i}
                  className="absolute w-1 h-1 bg-blue-400/30 rounded-full animate-float"
                  style={{
                    left: `${20 + i * 30}%`,
                    top: `${20 + Math.random() * 60}%`,
                    animationDelay: `${i * 0.5}s`,
                    animationDuration: `${3 + Math.random()}s`
                  }}
                />
              ))}
            </div>
            
            <div className="relative z-10">
              <MessageInput
                ref={inputRef}
                onSendMessage={sendMessage}
                disabled={connectionStatus === 'error'}
                placeholder={
                  connectionStatus === 'connected' 
                    ? "Ask me anything..."
                    : connectionStatus === 'connecting'
                      ? "Connecting to AI..."
                      : "Connection error - will use fallback"
                }
              />
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};