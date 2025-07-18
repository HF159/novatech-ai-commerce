/**
 * Enhanced Message Input Component
 * 
 * Modern, creative input component with voice recognition, emoji picker, suggestions, and advanced features
 */

import React, { useState, useRef, useEffect, forwardRef, useImperativeHandle, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface MessageInputProps {
  onSendMessage: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
  maxLength?: number;
  showCharacterCount?: boolean;
  allowMultiline?: boolean;
}

export interface MessageInputRef {
  focus: () => void;
  clear: () => void;
  getValue: () => string;
  setValue: (value: string) => void;
}

export const MessageInput = forwardRef<MessageInputRef, MessageInputProps>(({
  onSendMessage,
  disabled = false,
  placeholder = "Ask me anything...",
  maxLength = 1000,
  showCharacterCount = false,
  allowMultiline = true
}, ref) => {
  const [message, setMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const typingTimeoutRef = useRef<number | null>(null);


  /**
   * Expose methods through ref
   */
  useImperativeHandle(ref, () => ({
    focus: () => textareaRef.current?.focus(),
    clear: () => setMessage(''),
    getValue: () => message,
    setValue: (value: string) => setMessage(value)
  }));

  /**
   * Auto-resize textarea based on content
   */
  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      const newHeight = Math.min(textarea.scrollHeight, 120);
      textarea.style.height = `${newHeight}px`;
    }
  };

  /**
   * Handle input change with enhanced features
   */
  const handleInputChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const value = e.target.value;
    
    if (value.length <= maxLength) {
      setMessage(value);
      
      // Handle typing indicator
      if (value.trim() && !isTyping) {
        setIsTyping(true);
      }
      
      // Reset typing timeout
      if (typingTimeoutRef.current) {
        window.clearTimeout(typingTimeoutRef.current);
      }
      
      typingTimeoutRef.current = window.setTimeout(() => {
        setIsTyping(false);
      }, 1000);
    }
  };

  /**
   * Handle key press events with shortcuts
   */
  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter') {
      if (allowMultiline && e.shiftKey) {
        return;
      } else {
        e.preventDefault();
        handleSendMessage();
      }
    }
    
    // Quick actions with Ctrl/Cmd
    if (e.ctrlKey || e.metaKey) {
      if (e.key === 'k') {
        e.preventDefault();
        // Toggle quick suggestions could be implemented here
      }
    }
  };

  /**
   * Send message with enhanced feedback
   */
  const handleSendMessage = () => {
    const trimmedMessage = message.trim();
    
    if (trimmedMessage && !disabled) {
      onSendMessage(trimmedMessage);
      setMessage('');
      setIsTyping(false);
      
      if (typingTimeoutRef.current) {
        window.clearTimeout(typingTimeoutRef.current);
      }
      
      setTimeout(() => textareaRef.current?.focus(), 100);
    }
  };



  /**
   * Auto-resize textarea when content changes
   */
  useEffect(() => {
    adjustTextareaHeight();
  }, [message]);

  /**
   * Cleanup timeout on unmount
   */
  useEffect(() => {
    return () => {
      if (typingTimeoutRef.current) {
        window.clearTimeout(typingTimeoutRef.current);
      }
    };
  }, []);

  const canSend = message.trim().length > 0 && !disabled;
  const characterCount = message.length;
  const isNearLimit = characterCount > maxLength * 0.8;

  return (
    <div className="relative">
      {/* Enhanced Input Container */}
      <div className={`
        relative flex items-end space-x-3 p-4 bg-gradient-to-r from-white via-blue-50/30 to-purple-50/30 rounded-2xl border-2 transition-all duration-300 backdrop-blur-sm
        ${disabled 
          ? 'bg-gray-100 border-gray-200' 
          : 'border-blue-200/50 hover:border-blue-300/70 focus-within:border-blue-400/80 focus-within:shadow-lg focus-within:shadow-blue-500/10'
        }
      `}>
        {/* Background effects */}
        <div className="absolute inset-0 bg-gradient-to-r from-blue-500/5 to-purple-500/5 rounded-2xl pointer-events-none" />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(59,130,246,0.03),transparent_70%)] rounded-2xl pointer-events-none" />
        
        {/* Floating particles */}
        <div className="absolute inset-0 overflow-hidden rounded-2xl pointer-events-none">
          {[...Array(3)].map((_, i) => (
            <div
              key={i}
              className="absolute w-1 h-1 bg-blue-400/20 rounded-full animate-float"
              style={{
                left: `${20 + i * 30}%`,
                top: `${30 + Math.random() * 40}%`,
                animationDelay: `${i * 0.5}s`,
                animationDuration: `${3 + Math.random()}s`
              }}
            />
          ))}
        </div>

        {/* Text Input */}
        <div className="flex-1 relative z-10">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleInputChange}
            onKeyDown={handleKeyPress}
            placeholder={placeholder}
            disabled={disabled}
            rows={1}
            className={`
              w-full resize-none border-none outline-none bg-transparent
              text-sm leading-relaxed placeholder-gray-500 font-medium
              ${disabled ? 'text-gray-400 cursor-not-allowed' : 'text-gray-800'}
            `}
            style={{
              minHeight: '24px',
              maxHeight: '120px'
            }}
          />
          
          {/* Enhanced Character Count */}
          {showCharacterCount && isNearLimit && (
            <motion.div 
              className="absolute -bottom-6 right-0 text-xs px-2 py-1 rounded-full bg-white/90 backdrop-blur-sm border border-gray-200 shadow-sm"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              style={{
                color: characterCount > maxLength * 0.9 ? '#ef4444' : '#6b7280'
              }}
            >
              {characterCount}/{maxLength}
            </motion.div>
          )}
        </div>

        {/* Enhanced Action Buttons */}
        <div className="flex items-center space-x-2 relative z-10">
          {/* Enhanced Send Button */}
          <motion.button
            type="submit"
            onClick={handleSendMessage}
            disabled={!canSend}
            className={`
              p-3 rounded-xl transition-all duration-300 ${
                canSend
                  ? 'bg-gradient-to-r from-blue-500 via-purple-500 to-indigo-600 text-white shadow-lg hover:shadow-xl hover:shadow-blue-500/25'
                  : 'bg-gray-100 text-gray-400 cursor-not-allowed'
              }
            `}
            whileHover={canSend ? { scale: 1.1 } : {}}
            whileTap={canSend ? { scale: 0.9 } : {}}
            aria-label="Send message"
          >
            <motion.svg 
              className="w-5 h-5" 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
              animate={canSend ? {
                rotate: [0, 15, 0],
                scale: [1, 1.1, 1]
              } : {}}
              transition={{
                duration: 0.5,
                repeat: Infinity,
                repeatDelay: 2
              }}
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </motion.svg>
          </motion.button>
        </div>
      </div>


    </div>
  );
});

MessageInput.displayName = 'MessageInput';

export default MessageInput;