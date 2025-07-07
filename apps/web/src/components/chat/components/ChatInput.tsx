import { memo, useState, useCallback, useRef, type KeyboardEvent } from 'react';

interface ChatInputProps {
  onSendMessage: (content: string) => boolean;
  disabled: boolean;
  isConnecting: boolean;
  isAuthenticated: boolean;
  placeholder?: string;
}

const ChatInput = memo(({
  onSendMessage,
  disabled,
  isConnecting,
  isAuthenticated,
  placeholder = 'Ask me about products...',
}: ChatInputProps) => {
  const [message, setMessage] = useState('');
  const [isSending, setIsSending] = useState(false);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = useCallback(async () => {
    const content = message.trim();
    if (!content || disabled || isSending) return;

    setIsSending(true);
    
    try {
      const success = onSendMessage(content);
      if (success) {
        setMessage('');
        // Reset textarea height
        if (inputRef.current) {
          inputRef.current.style.height = 'auto';
        }
      }
    } finally {
      setIsSending(false);
    }
  }, [message, disabled, isSending, isAuthenticated, onSendMessage]);

  const handleKeyDown = useCallback((e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }, [handleSend]);

  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);
    
    // Auto-resize textarea
    const textarea = e.target;
    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
  }, []);

  const isDisabled = disabled || isSending || isConnecting;
  const showSendButton = message.trim().length > 0 && !isDisabled;

  return (
    <div className="border-t border-[var(--border-primary)] bg-gradient-to-t from-[var(--bg-card)] to-[var(--bg-card)]/95 backdrop-blur-sm p-5">
      {/* Login prompt when not authenticated - optional for enhanced experience */}
      {!isAuthenticated && (
        <div className="mb-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200/60 rounded-xl p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              </div>
              <span className="text-sm text-blue-700 font-semibold">Sign in for personalized experience</span>
            </div>
            <button
              onClick={() => window.location.href = '/login'}
              className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-sm font-semibold py-2 px-4 rounded-lg transition-all duration-200 hover:scale-105 active:scale-95 shadow-md hover:shadow-lg"
            >
              Sign In
            </button>
          </div>
        </div>
      )}

      <form 
        onSubmit={(e) => {
          e.preventDefault();
          if (message.trim()) {
            handleSend();
          }
        }}
      >
        <div className="flex items-end space-x-3">
          {/* Message input */}
          <div className="flex-1 relative">
            <textarea
              ref={inputRef}
              value={message}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={isDisabled}
              rows={1}
              className={`
                w-full resize-none rounded-xl border-2 border-[var(--border-primary)]
                bg-[var(--bg-glass)] text-[var(--text-primary)] text-sm
                px-4 py-3 pr-14
                focus:outline-none focus:border-[var(--accent-electric)] focus:ring-2 focus:ring-[var(--accent-electric)]/20
                placeholder-[var(--text-muted)]
                transition-all duration-300 ease-out
                ${isDisabled ? 'opacity-50 cursor-not-allowed' : 'hover:border-[var(--accent-electric)]/50'}
                scrollbar-thin scrollbar-thumb-[var(--border-primary)] scrollbar-track-transparent
                shadow-sm hover:shadow-md focus:shadow-lg
              `}
              style={{
                maxHeight: '120px',
                minHeight: '48px',
              }}
            />

            {/* Character count (optional) */}
            {message.length > 0 && (
              <div className="absolute bottom-1 right-1 text-xs text-[var(--text-muted)] bg-[var(--bg-card)] px-1 rounded">
                {message.length}
              </div>
            )}
          </div>

          {/* Send button */}
          <button
            type="submit"
            disabled={!showSendButton}
            className={`
              p-3.5 rounded-xl transition-all duration-300 ease-out flex-shrink-0 relative overflow-hidden
              ${showSendButton
                ? 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] hover:from-[var(--accent-electric)]/90 hover:to-[var(--accent-purple)]/90 text-white shadow-lg hover:shadow-xl transform hover:scale-105 active:scale-95'
                : 'bg-[var(--bg-glass)] border-2 border-[var(--border-primary)] text-[var(--text-muted)] cursor-not-allowed opacity-60'
              }
            `}
            aria-label="Send message"
          >
            {isSending ? (
              // Loading spinner
              <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            ) : (
              // Send icon
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            )}
          </button>
        </div>
      </form>

      {/* Help text */}
      <div className="mt-2 text-xs text-[var(--text-muted)] text-center">
        {isDisabled ? (
          isConnecting ? (
            'Connecting to AI assistant...'
          ) : (
            'Connect to start chatting'
          )
        ) : (
          'Press Enter to send, Shift+Enter for new line'
        )}
      </div>
    </div>
  );
});

ChatInput.displayName = 'ChatInput';

export default ChatInput;