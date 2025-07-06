import { memo } from 'react';

const TypingIndicator = memo(() => {
  return (
    <div className="flex items-center space-x-2">
      {/* AI Avatar */}
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] flex items-center justify-center text-white text-sm shadow-sm flex-shrink-0">
        🤖
      </div>

      {/* Typing animation */}
      <div className="bg-[var(--bg-glass)] border border-[var(--border-primary)] rounded-2xl px-4 py-3 shadow-sm">
        <div className="flex items-center space-x-1">
          <span className="text-xs text-[var(--text-secondary)]">AI is typing</span>
          <div className="flex space-x-1 ml-2">
            <div className="w-1.5 h-1.5 bg-[var(--accent-electric)] rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
            <div className="w-1.5 h-1.5 bg-[var(--accent-electric)] rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
            <div className="w-1.5 h-1.5 bg-[var(--accent-electric)] rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
          </div>
        </div>
      </div>
    </div>
  );
});

TypingIndicator.displayName = 'TypingIndicator';

export default TypingIndicator;