import { memo, useEffect, useRef } from 'react';
import type { User } from '../../../types';
import type { ChatMessage } from '../../../store/slices/chatSlice';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';

interface ChatMessagesProps {
  messages: ChatMessage[];
  isTyping: boolean;
  isConnected: boolean;
  user: User | null;
  isAuthenticated: boolean;
}

const ChatMessages = memo(({
  messages,
  isTyping,
  isConnected,
  user,
  isAuthenticated,
}: ChatMessagesProps) => {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, isTyping]);

  // Welcome message when no messages exist
  const renderWelcomeMessage = () => {
    if (messages.length > 0) return null;

    return (
      <div className="flex flex-col items-center justify-center h-full text-center p-6 space-y-6">
        {/* AI Avatar */}
        <div className="w-20 h-20 rounded-full bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] flex items-center justify-center text-white text-3xl shadow-xl">
          🤖
        </div>

        {/* Welcome text */}
        <div className="space-y-3">
          <h3 className="text-xl font-bold text-[var(--text-primary)]">
            AI Shopping Assistant
          </h3>
          <p className="text-sm text-[var(--text-secondary)] max-w-sm leading-relaxed">
            {isAuthenticated && user && user.firstName 
              ? `Hi ${user.firstName}! I'm here to help you find the perfect products.`
              : "I'm your personal shopping assistant, ready to help you find exactly what you need."
            }
          </p>
        </div>

        {/* Auth status and instructions */}
        {isAuthenticated && user ? (
          <div className="space-y-3 w-full max-w-sm">
            <div className="flex items-center justify-center space-x-2 text-sm text-green-600 bg-green-50 border border-green-200 rounded-lg px-4 py-2">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span>Signed in as {user.firstName}</span>
            </div>
            <p className="text-sm text-[var(--text-muted)]">
              Ask me about products, deals, or anything you're looking for!
            </p>
          </div>
        ) : (
          <div className="space-y-4 w-full max-w-sm">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center space-x-2 text-blue-700 mb-2">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <span className="font-medium">Sign in required</span>
              </div>
              <p className="text-sm text-blue-600 mb-3">
                To get personalized recommendations and use all features, please sign in to your account.
              </p>
              <button
                onClick={() => window.location.href = '/login'}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition-colors duration-200"
              >
                Sign In
              </button>
            </div>
            <p className="text-xs text-[var(--text-muted)]">
              You can browse products without signing in, but you'll need an account for personalized assistance.
            </p>
          </div>
        )}

        {/* Connection status */}
        {!isConnected && (
          <div className="text-xs text-[var(--text-muted)] bg-yellow-500/10 border border-yellow-500/20 rounded-lg px-3 py-2">
            ⚠️ Not connected - trying to reconnect...
          </div>
        )}
      </div>
    );
  };

  // Empty state when messages exist but list is empty
  const renderEmptyState = () => {
    if (messages.length > 0) return null;

    return renderWelcomeMessage();
  };

  return (
    <div
      ref={containerRef}
      className="flex-1 overflow-y-auto scroll-smooth scrollbar-thin scrollbar-thumb-[var(--border-primary)] scrollbar-track-transparent hover:scrollbar-thumb-[var(--accent-electric)]/50 transition-colors duration-200"
    >
      {/* Messages container */}
      <div className="min-h-full flex flex-col">
        {messages.length === 0 ? (
          renderEmptyState()
        ) : (
          <div className="flex-1 p-4 space-y-4">
            {messages.map((message) => (
              <MessageBubble
                key={message.id}
                message={message}
                user={user}
              />
            ))}

            {/* Typing indicator */}
            {isTyping && (
              <div className="flex justify-start">
                <TypingIndicator />
              </div>
            )}

            {/* Scroll anchor */}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>
    </div>
  );
});

ChatMessages.displayName = 'ChatMessages';

export default ChatMessages;