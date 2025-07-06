import { memo } from 'react';
import type { User } from '../../../types';

interface ChatHeaderProps {
  isConnected: boolean;
  isConnecting: boolean;
  user: User | null;
  isAuthenticated: boolean;
  onClose: () => void;
}

const ChatHeader = memo(({
  isConnected,
  isConnecting,
  user,
  isAuthenticated,
  onClose,
}: ChatHeaderProps) => {
  const getStatusText = () => {
    if (isConnecting) return 'Connecting...';
    if (!isConnected) return 'Disconnected';
    if (isAuthenticated && user) return `Hi, ${user.firstName || 'there'}!`;
    return 'AI Shopping Assistant';
  };

  const getStatusColor = () => {
    if (isConnecting) return 'text-yellow-400';
    if (!isConnected) return 'text-red-400';
    return 'text-green-400';
  };

  return (
    <div className="flex items-center justify-between p-5 bg-gradient-to-r from-[var(--accent-electric)]/20 via-[var(--accent-purple)]/10 to-[var(--accent-electric)]/20 border-b border-[var(--border-primary)] backdrop-blur-sm relative overflow-hidden">
      {/* Animated background pattern */}
      <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)]/5 to-[var(--accent-purple)]/5 animate-pulse"></div>
      <div className="absolute inset-0 opacity-30"></div>
      
      <div className="relative z-10 flex items-center justify-between w-full">
      {/* Left section - Title and status */}
      <div className="flex items-center space-x-3">
        {/* AI Avatar */}
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] flex items-center justify-center text-white text-lg font-bold shadow-xl ring-2 ring-white/20 backdrop-blur-sm">
          🤖
        </div>
        
        {/* Title and status */}
        <div className="flex flex-col">
          <h3 className="text-base font-bold text-[var(--text-primary)] leading-tight">
            AI Shopping Assistant
          </h3>
          <div className="flex items-center space-x-2">
            {/* Connection indicator */}
            <div className={`w-2.5 h-2.5 rounded-full shadow-sm ${
              isConnected ? 'bg-green-400 shadow-green-400/50' : isConnecting ? 'bg-yellow-400 shadow-yellow-400/50' : 'bg-red-400 shadow-red-400/50'
            } ${isConnecting ? 'animate-pulse' : ''}`} />
            
            {/* Status text */}
            <span className={`text-sm font-medium ${getStatusColor()}`}>
              {getStatusText()}
            </span>
          </div>
        </div>
      </div>

      {/* Right section - Controls */}
      <div className="flex items-center space-x-1">
        {/* Minimize button */}
        <button
          className="p-2.5 rounded-xl hover:bg-white/10 transition-all duration-200 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:scale-105 active:scale-95"
          aria-label="Minimize chat"
          onClick={onClose}
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        {/* Settings button (future feature) */}
        <button
          className="p-2.5 rounded-xl hover:bg-white/10 transition-all duration-200 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:scale-105 active:scale-95 opacity-50 cursor-not-allowed"
          aria-label="Chat settings"
          disabled
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </button>

        {/* Close button */}
        <button
          onClick={onClose}
          className="p-2.5 rounded-xl hover:bg-red-500/20 transition-all duration-200 text-[var(--text-secondary)] hover:text-red-400 group hover:scale-105 active:scale-95"
          aria-label="Close chat"
        >
          <svg className="w-4 h-4 group-hover:rotate-90 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
      </div>
    </div>
  );
});

ChatHeader.displayName = 'ChatHeader';

export default ChatHeader;