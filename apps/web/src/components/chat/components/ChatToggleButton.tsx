import { memo } from 'react';

interface ChatToggleButtonProps {
  isOpen: boolean;
  isConnected: boolean;
  isConnecting: boolean;
  hasUnreadMessages: boolean;
  unreadCount: number;
  hasError: boolean;
  onClick: () => void;
}

const ChatToggleButton = memo(({
  isOpen,
  isConnected,
  isConnecting,
  hasUnreadMessages,
  unreadCount,
  hasError,
  onClick,
}: ChatToggleButtonProps) => {
  // Determine button state and styling
  const getButtonStatus = () => {
    if (hasError) return 'error';
    if (isConnecting) return 'connecting';
    if (isConnected) return 'connected';
    return 'disconnected';
  };

  const buttonStatus = getButtonStatus();

  // Status-based styling
  const getStatusStyles = () => {
    switch (buttonStatus) {
      case 'error':
        return 'bg-gradient-to-br from-red-500 to-red-600 shadow-red-500/30';
      case 'connecting':
        return 'bg-gradient-to-br from-yellow-500 to-orange-500 shadow-yellow-500/30';
      case 'connected':
        return 'bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] shadow-[var(--accent-electric)]/30';
      case 'disconnected':
        return 'bg-gradient-to-br from-gray-500 to-gray-600 shadow-gray-500/30';
      default:
        return 'bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] shadow-[var(--accent-electric)]/30';
    }
  };

  // Pulse animation for connecting state
  const getAnimationClasses = () => {
    if (isConnecting) {
      return 'animate-pulse';
    }
    if (hasUnreadMessages && !isOpen) {
      return 'animate-bounce';
    }
    return '';
  };

  // Icon based on state
  const getIcon = () => {
    if (isOpen) {
      return (
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
        </svg>
      );
    }

    if (hasError) {
      return (
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.268 18.5c-.77.833.192 2.5 1.732 2.5z" />
        </svg>
      );
    }

    if (isConnecting) {
      return (
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
        </svg>
      );
    }

    // Default chat icon
    return (
      <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
      </svg>
    );
  };

  return (
    <div className="fixed bottom-6 right-6 z-[9999]">
      {/* Main toggle button */}
      <button
        onClick={onClick}
        className={`
          relative w-16 h-16 rounded-full text-white font-bold
          transition-all duration-300 ease-out
          hover:scale-110 hover:shadow-2xl active:scale-95
          backdrop-blur-xl border-2 border-white/30 ring-1 ring-white/10
          ${getStatusStyles()}
          ${getAnimationClasses()}
        `}
        aria-label={isOpen ? 'Close AI Chat' : 'Open AI Chat'}
        aria-expanded={isOpen}
        style={{
          boxShadow: '0 20px 60px rgba(0, 0, 0, 0.2), 0 0 0 1px rgba(255, 255, 255, 0.1), inset 0 1px 0 rgba(255, 255, 255, 0.2)',
        }}
      >
        {/* Icon */}
        <div className="flex items-center justify-center w-full h-full text-xl">
          {getIcon()}
        </div>

        {/* Unread message badge */}
        {hasUnreadMessages && !isOpen && (
          <div className="absolute -top-2 -right-2 min-w-[24px] h-6 bg-red-500 rounded-full flex items-center justify-center text-white text-xs font-bold shadow-lg border-2 border-white">
            {unreadCount > 99 ? '99+' : unreadCount}
          </div>
        )}

        {/* Connection status indicator */}
        <div className="absolute -bottom-1 -right-1 w-4 h-4 rounded-full border-2 border-white">
          <div
            className={`w-full h-full rounded-full transition-colors duration-300 ${
              isConnected
                ? 'bg-green-500'
                : hasError
                ? 'bg-red-500'
                : isConnecting
                ? 'bg-yellow-500'
                : 'bg-gray-400'
            }`}
          />
        </div>

        {/* Ripple effect for interactions */}
        <div className="absolute inset-0 rounded-full opacity-0 hover:opacity-20 transition-opacity duration-300 bg-white" />
      </button>

      {/* Status tooltip (appears on hover) */}
      <div className="absolute bottom-full right-0 mb-2 opacity-0 hover:opacity-100 transition-opacity duration-200 pointer-events-none">
        <div className="bg-black/80 text-white text-sm px-3 py-2 rounded-lg whitespace-nowrap backdrop-blur-sm">
          {hasError
            ? 'Connection Error'
            : isConnecting
            ? 'Connecting...'
            : isConnected
            ? 'AI Assistant Ready'
            : 'Click to Connect'}
        </div>
        {/* Tooltip arrow */}
        <div className="absolute top-full right-4 w-0 h-0 border-l-4 border-r-4 border-t-4 border-transparent border-t-black/80" />
      </div>
    </div>
  );
});

ChatToggleButton.displayName = 'ChatToggleButton';

export default ChatToggleButton;