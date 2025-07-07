import { memo } from 'react';

interface ConnectionStatusProps {
  isConnected: boolean;
  isConnecting: boolean;
  error: string | null;
  connectionAttempts: number;
  onReconnect: () => Promise<void>;
  onClearError: () => void;
}

const ConnectionStatus = memo(({
  isConnected,
  isConnecting,
  error,
  connectionAttempts,
  onReconnect,
  onClearError,
}: ConnectionStatusProps) => {
  if (isConnected && !error) {
    return null; // Don't show anything when connected and no errors
  }

  const getStatusInfo = () => {
    if (error) {
      // Filter out authentication errors that users shouldn't see
      if (error.includes('Authentication failed') || error.includes('Invalid token') || error.includes('Not enough segments')) {
        return null; // Don't show auth errors to users
      }
      
      return {
        type: 'error',
        message: error,
        color: 'bg-red-500/10 border-red-500/20 text-red-400',
        icon: (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.268 18.5c-.77.833.192 2.5 1.732 2.5z" />
          </svg>
        ),
      };
    }

    if (isConnecting) {
      return {
        type: 'connecting',
        message: connectionAttempts > 1 
          ? `Reconnecting... (attempt ${connectionAttempts})`
          : 'Connecting to AI assistant...',
        color: 'bg-yellow-500/10 border-yellow-500/20 text-yellow-400',
        icon: (
          <svg className="w-4 h-4 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
        ),
      };
    }

    if (!isConnected) {
      return {
        type: 'disconnected',
        message: 'Disconnected from AI assistant',
        color: 'bg-gray-500/10 border-gray-500/20 text-gray-400',
        icon: (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636l-12.728 12.728m0-12.728l12.728 12.728" />
          </svg>
        ),
      };
    }

    return null;
  };

  const statusInfo = getStatusInfo();
  if (!statusInfo) return null;

  return (
    <div className={`px-4 py-3 border-b border-[var(--border-primary)] ${statusInfo.color}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          {statusInfo.icon}
          <span className="text-sm font-medium">
            {statusInfo.message}
          </span>
        </div>

        {/* Action buttons */}
        <div className="flex items-center space-x-2">
          {statusInfo.type === 'error' && (
            <>
              <button
                onClick={onClearError}
                className="text-xs px-2 py-1 rounded hover:bg-white/10 transition-colors duration-200"
              >
                Dismiss
              </button>
              <button
                onClick={onReconnect}
                className="text-xs px-2 py-1 bg-red-500/20 hover:bg-red-500/30 rounded transition-colors duration-200"
              >
                Retry
              </button>
            </>
          )}

          {statusInfo.type === 'disconnected' && (
            <button
              onClick={onReconnect}
              className="text-xs px-2 py-1 bg-gray-500/20 hover:bg-gray-500/30 rounded transition-colors duration-200"
            >
              Connect
            </button>
          )}

          {statusInfo.type === 'connecting' && connectionAttempts > 1 && (
            <div className="text-xs text-gray-500">
              {connectionAttempts}/5
            </div>
          )}
        </div>
      </div>

      {/* Progress bar for connecting state */}
      {isConnecting && (
        <div className="mt-2 w-full bg-white/10 rounded-full h-1 overflow-hidden">
          <div className="h-full bg-gradient-to-r from-yellow-400 to-yellow-500 rounded-full animate-pulse" style={{ width: `${Math.min((connectionAttempts / 5) * 100, 100)}%` }} />
        </div>
      )}
    </div>
  );
});

ConnectionStatus.displayName = 'ConnectionStatus';

export default ConnectionStatus;