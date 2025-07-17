/**
 * Message Input Component
 * 
 * Chat input field with send button, emoji support, and keyboard shortcuts
 * Features: auto-resize, character limit, typing indicators
 */

import React, { useState, useRef, useEffect, forwardRef, useImperativeHandle } from 'react';
import { motion } from 'framer-motion';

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
  placeholder = "Type your message...",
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
      const newHeight = Math.min(textarea.scrollHeight, 120); // Max 120px height
      textarea.style.height = `${newHeight}px`;
    }
  };

  /**
   * Handle input change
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
   * Handle key press events
   */
  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter') {
      if (allowMultiline && e.shiftKey) {
        // Allow new line with Shift+Enter
        return;
      } else {
        // Send message with Enter
        e.preventDefault();
        handleSendMessage();
      }
    }
  };

  /**
   * Send message
   */
  const handleSendMessage = () => {
    const trimmedMessage = message.trim();
    
    if (trimmedMessage && !disabled) {
      onSendMessage(trimmedMessage);
      setMessage('');
      setIsTyping(false);
      
      // Clear typing timeout
      if (typingTimeoutRef.current) {
        window.clearTimeout(typingTimeoutRef.current);
      }
      
      // Focus back to input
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
      {/* Input Container */}
      <div className={`
        flex items-end space-x-2 p-3 bg-gray-50 rounded-lg border
        ${disabled ? 'bg-gray-100 border-gray-200' : 'border-gray-300 focus-within:border-blue-500'}
        transition-colors duration-200
      `}>
        {/* Text Input */}
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleInputChange}
            onKeyPress={handleKeyPress}
            placeholder={placeholder}
            disabled={disabled}
            rows={1}
            className={`
              w-full resize-none border-none outline-none bg-transparent
              text-sm leading-relaxed placeholder-gray-400
              ${disabled ? 'text-gray-400 cursor-not-allowed' : 'text-gray-700'}
            `}
            style={{
              minHeight: '20px',
              maxHeight: '120px'
            }}
          />
          
          {/* Character Count */}
          {showCharacterCount && (
            <div className={`
              absolute -bottom-5 right-0 text-xs
              ${isNearLimit ? 'text-red-500' : 'text-gray-400'}
            `}>
              {characterCount}/{maxLength}
            </div>
          )}
        </div>

        {/* Send Button */}
        <motion.button
          onClick={handleSendMessage}
          disabled={!canSend}
          className={`
            flex items-center justify-center w-8 h-8 rounded-full
            transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-blue-300
            ${canSend 
              ? 'bg-blue-600 hover:bg-blue-700 text-white cursor-pointer' 
              : 'bg-gray-300 text-gray-500 cursor-not-allowed'
            }
          `}
          whileHover={canSend ? { scale: 1.05 } : {}}
          whileTap={canSend ? { scale: 0.95 } : {}}
          aria-label="Send message"
        >
          {disabled ? (
            // Loading spinner when disabled
            <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          ) : (
            // Send arrow icon
            <svg 
              className="w-4 h-4" 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          )}
        </motion.button>
      </div>

      {/* Input Hints */}
      {!disabled && (
        <div className="flex justify-between items-center mt-2 text-xs text-gray-400">
          <span>
            {allowMultiline ? 'Press Shift+Enter for new line' : ''}
          </span>
          {isTyping && (
            <motion.span
              className="text-blue-500 flex items-center"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <span className="mr-1">Typing</span>
              <div className="flex space-x-1">
                <div className="w-1 h-1 bg-blue-500 rounded-full animate-bounce"></div>
                <div className="w-1 h-1 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-1 h-1 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </motion.span>
          )}
        </div>
      )}
    </div>
  );
});

MessageInput.displayName = 'MessageInput';

export default MessageInput;