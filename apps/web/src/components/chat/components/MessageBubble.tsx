import { memo } from 'react';
import type { User } from '../../../types';
import type { ChatMessage } from '../../../store/slices/chatSlice';
import ProductRecommendations from './ProductRecommendations';

interface MessageBubbleProps {
  message: ChatMessage;
  user: User | null;
}

const MessageBubble = memo(({ message, user }: MessageBubbleProps) => {
  const formatTime = (timestamp: string) => {
    try {
      return new Date(timestamp).toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
      });
    } catch {
      return '';
    }
  };

  const isFromUser = message.isFromUser || message.type === 'user_message';
  const isSystemMessage = message.type === 'system';
  const isErrorMessage = message.type === 'error';

  // System messages (centered, small text)
  if (isSystemMessage) {
    return (
      <div className="flex justify-center">
        <div className="bg-[var(--bg-glass)] border border-[var(--border-primary)] rounded-lg px-3 py-2 text-xs text-[var(--text-muted)] text-center max-w-xs">
          {message.content}
          {message.timestamp && (
            <div className="text-[0.65rem] text-[var(--text-muted)] mt-1 opacity-60">
              {formatTime(message.timestamp)}
            </div>
          )}
        </div>
      </div>
    );
  }

  // Error messages (centered, red styling)
  if (isErrorMessage) {
    return (
      <div className="flex justify-center">
        <div className="bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2 text-xs text-red-400 text-center max-w-xs">
          <div className="flex items-center justify-center space-x-1">
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.268 18.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            <span>{message.content || message.message}</span>
          </div>
          {message.timestamp && (
            <div className="text-[0.65rem] mt-1 opacity-60">
              {formatTime(message.timestamp)}
            </div>
          )}
        </div>
      </div>
    );
  }

  // User messages (right-aligned, blue styling)
  if (isFromUser) {
    return (
      <div className="flex justify-end">
        <div className="flex flex-col items-end max-w-[85%] space-y-1">
          <div className="bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] text-white rounded-2xl rounded-br-md px-4 py-3 shadow-sm">
            <p className="text-sm leading-relaxed break-words">
              {message.content}
            </p>
          </div>
          
          {/* Timestamp and read status */}
          <div className="flex items-center space-x-1 text-[0.65rem] text-[var(--text-muted)] px-1">
            <span>{formatTime(message.timestamp)}</span>
            {/* Read indicator (always show as read for user messages) */}
            <svg className="w-3 h-3 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
        </div>
      </div>
    );
  }

  // AI messages (left-aligned, with avatar and recommendations)
  return (
    <div className="flex justify-start">
      <div className="flex space-x-3 max-w-[85%]">
        {/* AI Avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] flex items-center justify-center text-white text-sm shadow-sm flex-shrink-0">
          🤖
        </div>

        {/* Message content */}
        <div className="flex flex-col space-y-2">
          {/* Text content */}
          {message.content && (
            <div className="bg-[var(--bg-glass)] border border-[var(--border-primary)] rounded-2xl rounded-tl-md px-4 py-3 shadow-sm">
              <p className="text-sm text-[var(--text-primary)] leading-relaxed break-words">
                {message.content}
              </p>
            </div>
          )}

          {/* Product recommendations */}
          {message.recommendations && message.recommendations.length > 0 && (
            <ProductRecommendations products={message.recommendations} />
          )}

          {/* Timestamp and processing info */}
          <div className="flex items-center space-x-2 text-[0.65rem] text-[var(--text-muted)] px-1">
            <span>{formatTime(message.timestamp)}</span>
            {message.processing_time && (
              <>
                <span>•</span>
                <span>{message.processing_time.toFixed(1)}s</span>
              </>
            )}
            {!message.isRead && (
              <div className="w-2 h-2 bg-[var(--accent-electric)] rounded-full" />
            )}
          </div>
        </div>
      </div>
    </div>
  );
});

MessageBubble.displayName = 'MessageBubble';

export default MessageBubble;