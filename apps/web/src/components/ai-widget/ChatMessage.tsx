/**
 * Chat Message Component
 * 
 * Displays individual chat messages with formatting, timestamps,
 * and metadata for both user and AI assistant messages
 */

import React from 'react';
import { motion } from 'framer-motion';
import { formatDistanceToNow } from 'date-fns';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  processing_time?: number;
  user_intent?: string;
  function_calls?: any[];
  metadata?: any;
}

interface ChatMessageProps {
  message: Message;
  showTimestamp?: boolean;
  showMetadata?: boolean;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  message,
  showTimestamp = true,
  showMetadata = false
}) => {
  const isUser = message.role === 'user';
  const isAI = message.role === 'assistant';

  /**
   * Format timestamp for display
   */
  const formatTimestamp = (timestamp: Date) => {
    try {
      return formatDistanceToNow(timestamp, { addSuffix: true });
    } catch {
      return 'just now';
    }
  };

  /**
   * Format processing time for display
   */
  const formatProcessingTime = (time?: number) => {
    if (!time) return null;
    return time < 1 ? `${Math.round(time * 1000)}ms` : `${time.toFixed(1)}s`;
  };

  /**
   * Get user intent display text
   */
  const getUserIntentDisplay = (intent?: string) => {
    if (!intent) return null;
    
    const intentMap: Record<string, string> = {
      'order_inquiry': 'Order Question',
      'product_search': 'Product Search',
      'product_recommendation': 'Product Recommendation',
      'support_request': 'Support Request',
      'general_conversation': 'General Chat',
      'cart_management': 'Cart Management',
      'wishlist_management': 'Wishlist',
      'account_inquiry': 'Account Question'
    };

    return intentMap[intent] || intent.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  return (
    <motion.div
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-6`}
      initial={{ opacity: 0, y: 15, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
    >
      <div className={`max-w-[85%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* Enhanced Avatar */}
        <div className={`flex items-end space-x-3 ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
          <motion.div 
            className={`
              w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0 shadow-lg
              ${isUser 
                ? 'bg-gradient-to-br from-blue-500 to-blue-700 text-white' 
                : 'bg-gradient-to-br from-purple-500 via-indigo-500 to-blue-600 text-white'
              }
            `}
            whileHover={{ scale: 1.1 }}
            transition={{ duration: 0.2 }}
          >
            {isUser ? (
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
              </svg>
            ) : (
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            )}
          </motion.div>

          {/* Enhanced Message Bubble */}
          <motion.div 
            className={`
              rounded-2xl px-5 py-3 max-w-full break-words relative shadow-lg backdrop-blur-sm
              ${isUser 
                ? 'bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-br-md message-bubble-user' 
                : 'bg-white/95 border border-gray-200/50 text-gray-800 rounded-bl-md shadow-xl message-bubble-ai'
              }
            `}
            whileHover={{ scale: 1.02 }}
            transition={{ duration: 0.2 }}
          >
            {/* Message glow effect */}
            <div className={`absolute inset-0 rounded-2xl opacity-0 transition-opacity duration-300 pointer-events-none ${
              isUser ? 'bg-gradient-to-br from-blue-400/20 to-blue-700/20' : 'bg-gradient-to-br from-purple-400/10 to-blue-400/10'
            }`} />
            {/* Enhanced Message Content */}
            <div className="text-sm leading-relaxed whitespace-pre-wrap relative z-10">
              {message.content}
            </div>

            {/* Enhanced AI Message Metadata */}
            {isAI && (message.user_intent || message.processing_time || message.function_calls?.length) && (
              <div className="mt-3 pt-3 border-t border-gray-100/50 relative z-10">
                <div className="flex flex-wrap gap-2 text-xs">
                  {/* User Intent */}
                  {message.user_intent && (
                    <motion.span 
                      className="bg-gradient-to-r from-blue-50 to-purple-50 text-blue-700 px-3 py-1.5 rounded-full border border-blue-100/50 shadow-sm"
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.1 }}
                    >
                      🎯 {getUserIntentDisplay(message.user_intent)}
                    </motion.span>
                  )}
                  
                  {/* Processing Time */}
                  {message.processing_time && (
                    <motion.span 
                      className="bg-gradient-to-r from-green-50 to-emerald-50 text-green-700 px-3 py-1.5 rounded-full border border-green-100/50 shadow-sm"
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.2 }}
                    >
                      ⚡ {formatProcessingTime(message.processing_time)}
                    </motion.span>
                  )}
                  
                  {/* Function Calls */}
                  {message.function_calls && message.function_calls.length > 0 && (
                    <motion.span 
                      className="bg-gradient-to-r from-orange-50 to-yellow-50 text-orange-700 px-3 py-1.5 rounded-full border border-orange-100/50 shadow-sm"
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ delay: 0.3 }}
                    >
                      🔧 {message.function_calls.length} API call{message.function_calls.length > 1 ? 's' : ''}
                    </motion.span>
                  )}
                </div>
              </div>
            )}

            {/* Enhanced Timestamp */}
            {showTimestamp && (
              <div className={`
                text-xs mt-3 font-medium relative z-10
                ${isUser ? 'text-blue-100/80' : 'text-gray-500'}
              `}>
                {formatTimestamp(message.timestamp)}
              </div>
            )}
          </motion.div>
        </div>

        {/* Expanded Metadata (for development/debugging) */}
        {showMetadata && (message.function_calls?.length || message.metadata) && (
          <motion.div
            className="mt-2 ml-10 text-xs"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
          >
            {/* Function Calls Details */}
            {message.function_calls && message.function_calls.length > 0 && (
              <div className="bg-gray-50 rounded p-2 mb-2">
                <div className="font-medium text-gray-600 mb-1">API Calls:</div>
                {message.function_calls.map((call, index) => (
                  <div key={index} className="text-gray-500 mb-1">
                    <span className="font-mono">{call.function || call.name}</span>
                    {call.parameters && (
                      <div className="ml-2 text-gray-400">
                        {JSON.stringify(call.parameters, null, 2)}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}

            {/* Additional Metadata */}
            {message.metadata && (
              <div className="bg-gray-50 rounded p-2">
                <div className="font-medium text-gray-600 mb-1">Metadata:</div>
                <pre className="text-gray-500 overflow-x-auto">
                  {JSON.stringify(message.metadata, null, 2)}
                </pre>
              </div>
            )}
          </motion.div>
        )}
      </div>
    </motion.div>
  );
};

export default ChatMessage;