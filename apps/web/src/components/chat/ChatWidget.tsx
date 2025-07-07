import { useEffect, useCallback } from 'react';
import { useAppDispatch, useAppSelector } from '../../store';
import { useWebSocket } from '../../hooks/useWebSocket';
import {
  toggleChat,
  openChat,
  closeChat,
  setConnectionStatus,
  setConnecting,
  addMessage,
  setChatError,
  clearError,
  selectChatState,
} from '../../store/slices/chatSlice';
import ChatToggleButton from './components/ChatToggleButton';
import ChatInterface from './components/ChatInterface';

const ChatWidget = () => {
  const dispatch = useAppDispatch();
  const chatState = useAppSelector(selectChatState);
  const { isAuthenticated, user } = useAppSelector((state) => state.auth);

  // WebSocket integration with options
  const {
    isConnected,
    isConnecting,
    error,
    messages,
    sendMessage,
    connect,
    disconnect,
    clearError: clearWebSocketError,
  } = useWebSocket({
    autoConnect: isAuthenticated && chatState.settings.autoConnect, // Only auto-connect when logged in
    onMessage: useCallback((message: any) => {
      dispatch(addMessage(message));
    }, [dispatch]),
    onConnectionChange: useCallback((connected: boolean) => {
      dispatch(setConnectionStatus(connected));
    }, [dispatch]),
    onError: useCallback((errorMessage: string) => {
      dispatch(setChatError(errorMessage));
    }, [dispatch]),
  });

  // Sync WebSocket connection state with Redux
  useEffect(() => {
    dispatch(setConnecting(isConnecting));
  }, [isConnecting, dispatch]);

  // Handle chat toggle
  const handleToggleChat = useCallback(() => {
    dispatch(toggleChat());
    
    // Auto-connect when opening chat if not connected AND user is logged in
    if (!chatState.isOpen && !isConnected && !isConnecting && isAuthenticated) {
      connect().catch(() => {
        // Error already handled by onError callback
      });
    }
  }, [dispatch, chatState.isOpen, isConnected, isConnecting, connect, isAuthenticated]);

  // Handle closing chat
  const handleCloseChat = useCallback(() => {
    dispatch(closeChat());
  }, [dispatch]);

  // Handle sending messages
  const handleSendMessage = useCallback((content: string) => {
    if (!content.trim()) return false;
    
    // Add user message to Redux store immediately
    const userMessage = {
      type: 'user_message' as const,
      content: content.trim(),
      user_id: user?.id?.toString() || `guest_${Date.now()}`,
      timestamp: new Date().toISOString()
    };
    dispatch(addMessage(userMessage));
    
    const success = sendMessage(content);
    if (!success) {
      dispatch(setChatError('Failed to send message. Please check your connection.'));
    }
    return success;
  }, [sendMessage, dispatch, user?.id]);

  // Handle reconnection
  const handleReconnect = useCallback(async () => {
    dispatch(clearError());
    clearWebSocketError();
    
    try {
      await connect();
    } catch (err) {
      // Error already handled by onError callback
    }
  }, [dispatch, clearWebSocketError, connect]);

  // Handle error clearing
  const handleClearError = useCallback(() => {
    dispatch(clearError());
    clearWebSocketError();
  }, [dispatch, clearWebSocketError]);

  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (isConnected) {
        disconnect();
      }
    };
  }, [isConnected, disconnect]);

  return (
    <div className="chat-widget-container">
      {/* Floating toggle button */}
      <ChatToggleButton
        isOpen={chatState.isOpen}
        isConnected={isConnected}
        isConnecting={isConnecting}
        hasUnreadMessages={chatState.unreadCount > 0}
        unreadCount={chatState.unreadCount}
        hasError={!!chatState.error || !!error}
        onClick={handleToggleChat}
      />

      {/* Chat interface overlay */}
      {chatState.isOpen && (
        <ChatInterface
          messages={chatState.messages}
          isConnected={isConnected}
          isConnecting={isConnecting}
          isTyping={chatState.isTyping}
          error={chatState.error || error}
          connectionAttempts={chatState.connectionAttempts}
          user={user}
          isAuthenticated={isAuthenticated}
          onSendMessage={handleSendMessage}
          onClose={handleCloseChat}
          onReconnect={handleReconnect}
          onClearError={handleClearError}
          settings={chatState.settings}
        />
      )}
    </div>
  );
};

export default ChatWidget;