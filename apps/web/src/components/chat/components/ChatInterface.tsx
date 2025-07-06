import { memo } from 'react';
import type { User } from '../../../types';
import type { ChatMessage } from '../../../store/slices/chatSlice';
import ChatHeader from './ChatHeader';
import ChatMessages from './ChatMessages';
import ChatInput from './ChatInput';
import ConnectionStatus from './ConnectionStatus';

interface ChatInterfaceProps {
  messages: ChatMessage[];
  isConnected: boolean;
  isConnecting: boolean;
  isTyping: boolean;
  error: string | null;
  connectionAttempts: number;
  user: User | null;
  isAuthenticated: boolean;
  onSendMessage: (content: string) => boolean;
  onClose: () => void;
  onReconnect: () => Promise<void>;
  onClearError: () => void;
  settings: {
    soundEnabled: boolean;
    notificationsEnabled: boolean;
    autoConnect: boolean;
  };
}

const ChatInterface = memo(({
  messages,
  isConnected,
  isConnecting,
  isTyping,
  error,
  connectionAttempts,
  user,
  isAuthenticated,
  onSendMessage,
  onClose,
  onReconnect,
  onClearError,
  settings,
}: ChatInterfaceProps) => {
  return (
    <>
      {/* Chat interface - responsive positioning with larger size */}
      <div className="fixed bottom-24 right-6 z-[9998] w-[28rem] h-[38rem] max-w-[calc(100vw-3rem)] max-h-[calc(100vh-8rem)] sm:max-w-[28rem] sm:max-h-[38rem] md:w-[28rem] md:h-[38rem] lg:w-[30rem] lg:h-[40rem]">
        <div className="flex flex-col h-full bg-[var(--bg-card)] backdrop-blur-xl border border-[var(--border-primary)] rounded-2xl shadow-2xl shadow-black/10 overflow-hidden ring-1 ring-white/20 transform transition-all duration-300 hover:shadow-3xl"
             style={{
               boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25), 0 0 0 1px rgba(255, 255, 255, 0.1), 0 4px 6px -1px rgba(0, 0, 0, 0.1)'
             }}>
          {/* Header */}
          <ChatHeader
            isConnected={isConnected}
            isConnecting={isConnecting}
            user={user}
            isAuthenticated={isAuthenticated}
            onClose={onClose}
          />

          {/* Connection Status Bar (if there are issues) */}
          {(error || isConnecting || !isConnected) && (
            <ConnectionStatus
              isConnected={isConnected}
              isConnecting={isConnecting}
              error={error}
              connectionAttempts={connectionAttempts}
              onReconnect={onReconnect}
              onClearError={onClearError}
            />
          )}

          {/* Messages Area */}
          <div className="flex-1 flex flex-col min-h-0">
            <ChatMessages
              messages={messages}
              isTyping={isTyping}
              isConnected={isConnected}
              user={user}
              isAuthenticated={isAuthenticated}
            />
          </div>

          {/* Input Area */}
          <ChatInput
            onSendMessage={onSendMessage}
            disabled={!isConnected}
            isConnecting={isConnecting}
            isAuthenticated={isAuthenticated}
            placeholder={
              !isConnected
                ? isConnecting
                  ? 'Connecting...'
                  : 'Not connected - click to reconnect'
                : isAuthenticated
                ? 'Ask me about products...'
                : 'Hi! Ask me about our products...'
            }
          />
        </div>
      </div>

      {/* Mobile overlay (full screen on small devices) */}
      <div className="fixed inset-0 z-[9997] bg-black/50 backdrop-blur-sm sm:hidden">
        <div className="flex flex-col h-full bg-[var(--bg-primary)] overflow-hidden">
          {/* Header */}
          <ChatHeader
            isConnected={isConnected}
            isConnecting={isConnecting}
            user={user}
            isAuthenticated={isAuthenticated}
            onClose={onClose}
          />

          {/* Connection Status Bar (if there are issues) */}
          {(error || isConnecting || !isConnected) && (
            <ConnectionStatus
              isConnected={isConnected}
              isConnecting={isConnecting}
              error={error}
              connectionAttempts={connectionAttempts}
              onReconnect={onReconnect}
              onClearError={onClearError}
            />
          )}

          {/* Messages Area */}
          <div className="flex-1 flex flex-col min-h-0">
            <ChatMessages
              messages={messages}
              isTyping={isTyping}
              isConnected={isConnected}
              user={user}
              isAuthenticated={isAuthenticated}
            />
          </div>

          {/* Input Area */}
          <ChatInput
            onSendMessage={onSendMessage}
            disabled={!isConnected}
            isConnecting={isConnecting}
            isAuthenticated={isAuthenticated}
            placeholder={
              !isConnected
                ? isConnecting
                  ? 'Connecting...'
                  : 'Not connected - tap to reconnect'
                : isAuthenticated
                ? 'Ask me about products...'
                : 'Hi! Ask me about our products...'
            }
          />
        </div>
      </div>
    </>
  );
});

ChatInterface.displayName = 'ChatInterface';

export default ChatInterface;