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
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <div className={`max-w-[80%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* Avatar */}
        <div className={`flex items-end space-x-2 ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
          <div className={`
            w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0
            ${isUser 
              ? 'bg-blue-600 text-white' 
              : 'bg-gradient-to-br from-purple-500 to-blue-600 text-white'
            }
          `}>
            {isUser ? (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
              </svg>
            ) : (
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M12.316 3.051a1 1 0 01.633 1.265l-4 12a1 1 0 11-1.898-.632l4-12a1 1 0 011.265-.633zM5.707 6.293a1 1 0 010 1.414L3.414 10l2.293 2.293a1 1 0 11-1.414 1.414l-3-3a1 1 0 010-1.414l3-3a1 1 0 011.414 0zm8.586 0a1 1 0 011.414 0l3 3a1 1 0 010 1.414l-3 3a1 1 0 11-1.414-1.414L16.586 10l-2.293-2.293a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
            )}
          </div>

          {/* Message Bubble */}
          <div className={`
            rounded-lg px-4 py-2 max-w-full break-words
            ${isUser 
              ? 'bg-blue-600 text-white rounded-br-sm' 
              : 'bg-white border border-gray-200 text-gray-800 rounded-bl-sm shadow-sm'
            }
          `}>
            {/* Message Content */}
            <div className="text-sm leading-relaxed whitespace-pre-wrap">
              {message.content}
            </div>

            {/* AI Message Metadata */}
            {isAI && (message.user_intent || message.processing_time || message.function_calls?.length) && (
              <div className="mt-2 pt-2 border-t border-gray-100">
                <div className="flex flex-wrap gap-2 text-xs text-gray-500">
                  {/* User Intent */}
                  {message.user_intent && (
                    <span className="bg-gray-100 px-2 py-1 rounded-full">
                      🎯 {getUserIntentDisplay(message.user_intent)}
                    </span>
                  )}
                  
                  {/* Processing Time */}
                  {message.processing_time && (
                    <span className="bg-gray-100 px-2 py-1 rounded-full">
                      ⚡ {formatProcessingTime(message.processing_time)}
                    </span>
                  )}
                  
                  {/* Function Calls */}
                  {message.function_calls && message.function_calls.length > 0 && (
                    <span className="bg-gray-100 px-2 py-1 rounded-full">
                      🔧 {message.function_calls.length} API call{message.function_calls.length > 1 ? 's' : ''}
                    </span>
                  )}
                </div>
              </div>
            )}

            {/* Timestamp */}
            {showTimestamp && (
              <div className={`
                text-xs mt-2 
                ${isUser ? 'text-blue-100' : 'text-gray-400'}
              `}>
                {formatTimestamp(message.timestamp)}
              </div>
            )}
          </div>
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