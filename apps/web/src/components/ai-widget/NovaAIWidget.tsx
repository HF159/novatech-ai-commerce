/**
 * Nova AI Widget - Main Component
 * 
 * Intelligent chat assistant designed for e-commerce platforms
 * Features: Real-time WebSocket communication, authentication integration,
 * proactive engagement, and seamless Laravel backend connectivity
 */

import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import type { RootState } from '../../store';
import { useAuth } from '../../hooks/useAuth';
import './NovaAIWidget.css';
import { ChatWindow } from './ChatWindow';
import { FloatingButton } from './FloatingButton';
import { LoginPrompt } from './LoginPrompt';
import { WebSocketManager } from './WebSocketManager';
import { globalWebSocketManager } from './GlobalWebSocketManager';
import { AIWidgetProvider } from './AIWidgetContext';
import ErrorBoundary from '../shared/ErrorBoundary';

interface NovaAIWidgetProps {
  /** Widget positioning */
  position?: 'bottom-right' | 'bottom-left' | 'top-right' | 'top-left';
  /** Custom styling theme */
  theme?: 'light' | 'dark' | 'auto';
  /** Proactive engagement settings */
  proactiveEngagement?: {
    enabled: boolean;
    delaySeconds: number;
    message: string;
  };
  /** Widget configuration */
  config?: {
    apiUrl?: string;
    websocketUrl?: string;
    maxRetries?: number;
    reconnectDelay?: number;
  };
  /** Custom branding */
  branding?: {
    logo?: string;
    primaryColor?: string;
    secondaryColor?: string;
    companyName?: string;
  };
}

interface WidgetState {
  isOpen: boolean;
  isMinimized: boolean;
  connectionStatus: 'disconnected' | 'connecting' | 'connected' | 'error';
  hasUnreadMessages: boolean;
  showProactivePrompt: boolean;
  showNotification: boolean;
}

export const NovaAIWidget: React.FC<NovaAIWidgetProps> = ({
  position = 'bottom-right',
  theme = 'auto',
  proactiveEngagement = {
    enabled: true,
    delaySeconds: 30,
    message: "Hi! I'm your AI shopping assistant. Need help finding something?"
  },
  config = {},
  branding = {}
}) => {
  const dispatch = useDispatch();
  const { user, isAuthenticated, token } = useAuth();
  
  // Widget state
  const [widgetState, setWidgetState] = useState<WidgetState>({
    isOpen: false,
    isMinimized: false,
    connectionStatus: 'disconnected',
    hasUnreadMessages: false,
    showProactivePrompt: false,
    showNotification: false
  });

  // WebSocket manager reference
  const wsManagerRef = useRef<WebSocketManager | null>(null);
  
  // Proactive engagement timer
  const proactiveTimerRef = useRef<number | null>(null);
  
  // Notification timer (10 seconds)
  const notificationTimerRef = useRef<number | null>(null);
  
  // Page visibility and user activity tracking
  const lastActivityRef = useRef<number>(Date.now());
  const isPageVisibleRef = useRef<boolean>(true);

  // Default configuration (memoized to prevent infinite loops)
  const defaultConfig = useMemo(() => ({
    apiUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
    websocketUrl: import.meta.env.VITE_WS_URL || 'ws://localhost:3001',
    maxRetries: 3,
    reconnectDelay: 5000,
    ...config
  }), [config]);

  // Default branding (memoized to prevent infinite loops)
  const defaultBranding = useMemo(() => ({
    logo: '/Flux_Dev_a_surreal_and_vibrant_cinematic_photograph_featuring__0.jpg',
    primaryColor: '#3B82F6',
    secondaryColor: '#1E40AF',
    companyName: 'Nova AI',
    ...branding
  }), [branding]);

  /**
   * Initialize WebSocket connection when widget opens and user is authenticated
   */
  const initializeWebSocket = useCallback(async () => {
    if (!isAuthenticated || !token || !user?.id) {
      return;
    }

    try {
      setWidgetState(prev => ({ ...prev, connectionStatus: 'connecting' }));

      // Initialize global WebSocket manager (singleton)
      await globalWebSocketManager.initialize({
        url: defaultConfig.websocketUrl,
        token,
        userId: user?.id?.toString() || '',
        maxRetries: defaultConfig.maxRetries,
        reconnectDelay: defaultConfig.reconnectDelay,
      });

      // Set up event listeners for UI updates
      const handleConnectionStateChanged = (status: any) => {
        setWidgetState(prev => ({ ...prev, connectionStatus: status }));
      };

      const handleError = (error: Error) => {
        console.error('🚨 WebSocket error:', error);
        setWidgetState(prev => ({ ...prev, connectionStatus: 'error' }));
      };

      const handleMessage = (message: any) => {
        // Handle incoming messages
        setWidgetState(prev => ({ 
          ...prev, 
          hasUnreadMessages: prev.isOpen ? prev.hasUnreadMessages : true
        }));
      };

      globalWebSocketManager.on('connectionStateChanged', handleConnectionStateChanged);
      globalWebSocketManager.on('error', handleError);
      globalWebSocketManager.on('message', handleMessage);

      // Get current connection state
      const connectionState = globalWebSocketManager.getConnectionState();
      setWidgetState(prev => ({ ...prev, connectionStatus: connectionState.connectionStatus }));

    } catch (error) {
      console.error('❌ Failed to initialize WebSocket:', error);
      setWidgetState(prev => ({ ...prev, connectionStatus: 'error' }));
    }
  }, [isAuthenticated, token, user?.id, defaultConfig]);

  /**
   * Handle widget toggle (open/close)
   */
  const handleToggleWidget = useCallback(() => {
    if (!isAuthenticated) {
      // Show login prompt for unauthenticated users
      setWidgetState(prev => ({ 
        ...prev, 
        isOpen: true,
        hasUnreadMessages: false,
        showNotification: false
      }));
      return;
    }

    setWidgetState(prev => ({
      ...prev,
      isOpen: !prev.isOpen,
      hasUnreadMessages: prev.isOpen ? prev.hasUnreadMessages : false,
      showProactivePrompt: false,
      showNotification: false
    }));
  }, [isAuthenticated]);

  /**
   * Handle widget minimize
   */
  const handleMinimize = useCallback(() => {
    setWidgetState(prev => ({ 
      ...prev, 
      isMinimized: true,
      isOpen: false 
    }));
  }, []);

  /**
   * Handle widget restore from minimized state
   */
  const handleRestore = useCallback(() => {
    setWidgetState(prev => ({ 
      ...prev, 
      isMinimized: false,
      isOpen: true 
    }));
  }, []);

  /**
   * Handle proactive engagement display
   */
  const handleShowProactivePrompt = useCallback(() => {
    if (!isAuthenticated || widgetState.isOpen || widgetState.showProactivePrompt) {
      return;
    }

    setWidgetState(prev => ({ ...prev, showProactivePrompt: true }));
  }, [isAuthenticated, widgetState.isOpen, widgetState.showProactivePrompt]);

  /**
   * Handle proactive prompt dismissal
   */
  const handleDismissProactivePrompt = useCallback(() => {
    setWidgetState(prev => ({ ...prev, showProactivePrompt: false }));
  }, []);

  /**
   * Handle notification dismissal
   */
  const handleDismissNotification = useCallback(() => {
    setWidgetState(prev => ({ ...prev, showNotification: false }));
  }, []);

  /**
   * Show notification badge
   */
  const showNotificationBadge = useCallback(() => {
    if (!widgetState.isOpen && !widgetState.showNotification) {
      setWidgetState(prev => ({ ...prev, showNotification: true }));
    }
  }, [widgetState.isOpen, widgetState.showNotification]);

  /**
   * Track user activity for proactive engagement
   */
  const trackUserActivity = useCallback(() => {
    lastActivityRef.current = Date.now();
  }, []);

  /**
   * Handle page visibility changes
   */
  const handleVisibilityChange = useCallback(() => {
    isPageVisibleRef.current = !document.hidden;
    
    if (isPageVisibleRef.current) {
      trackUserActivity();
    }
  }, [trackUserActivity]);

  /**
   * Set up proactive engagement timer
   */
  useEffect(() => {
    if (!proactiveEngagement.enabled || !isAuthenticated) {
      return;
    }

    const startProactiveTimer = () => {
      if (proactiveTimerRef.current) {
        window.clearTimeout(proactiveTimerRef.current);
      }

      proactiveTimerRef.current = window.setTimeout(() => {
        const timeSinceLastActivity = Date.now() - lastActivityRef.current;
        const isInactive = timeSinceLastActivity >= (proactiveEngagement.delaySeconds * 1000);
        
        if (isInactive && isPageVisibleRef.current && !widgetState.isOpen) {
          handleShowProactivePrompt();
        } else if (!isInactive) {
          // Restart timer if user became active
          startProactiveTimer();
        }
      }, proactiveEngagement.delaySeconds * 1000);
    };

    startProactiveTimer();

    return () => {
      if (proactiveTimerRef.current) {
        window.clearTimeout(proactiveTimerRef.current);
      }
    };
  }, [
    proactiveEngagement.enabled, 
    proactiveEngagement.delaySeconds, 
    isAuthenticated, 
    widgetState.isOpen, 
    handleShowProactivePrompt
  ]);

  /**
   * Set up notification timer (10 seconds)
   */
  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }

    // Clear existing timer
    if (notificationTimerRef.current) {
      window.clearTimeout(notificationTimerRef.current);
    }

    // Set up notification timer
    notificationTimerRef.current = window.setTimeout(() => {
      showNotificationBadge();
    }, 10000); // 10 seconds

    return () => {
      if (notificationTimerRef.current) {
        window.clearTimeout(notificationTimerRef.current);
      }
    };
  }, [isAuthenticated, showNotificationBadge]);

  /**
   * Set up event listeners for user activity and page visibility
   */
  useEffect(() => {
    // Activity tracking events
    const activityEvents = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click'];
    
    activityEvents.forEach(event => {
      document.addEventListener(event, trackUserActivity, { passive: true });
    });

    // Page visibility tracking
    document.addEventListener('visibilitychange', handleVisibilityChange);

    return () => {
      activityEvents.forEach(event => {
        document.removeEventListener(event, trackUserActivity);
      });
      document.removeEventListener('visibilitychange', handleVisibilityChange);
    };
  }, [trackUserActivity, handleVisibilityChange]);

  /**
   * Initialize WebSocket when user is authenticated (once per session)
   */
  useEffect(() => {
    if (isAuthenticated && token && user?.id) {
      initializeWebSocket();
    }
  }, [isAuthenticated, token, user?.id]);

  /**
   * Cleanup on page unload only
   */
  useEffect(() => {
    const handleBeforeUnload = () => {
      // Only destroy connection when user leaves the website
      globalWebSocketManager.destroy();
    };

    window.addEventListener('beforeunload', handleBeforeUnload);
    
    return () => {
      window.removeEventListener('beforeunload', handleBeforeUnload);
      // Don't disconnect WebSocket on component unmount
      // Connection should persist across widget open/close
      if (proactiveTimerRef.current) {
        window.clearTimeout(proactiveTimerRef.current);
      }
      if (notificationTimerRef.current) {
        window.clearTimeout(notificationTimerRef.current);
      }
    };
  }, []);

  /**
   * Generate CSS custom properties for theming
   */
  const cssCustomProperties = {
    '--nova-ai-primary-color': defaultBranding.primaryColor,
    '--nova-ai-secondary-color': defaultBranding.secondaryColor,
  } as React.CSSProperties;

  /**
   * Position classes for widget placement
   */
  const positionClasses = {
    'bottom-right': 'bottom-4 right-4',
    'bottom-left': 'bottom-4 left-4',
    'top-right': 'top-4 right-4',
    'top-left': 'top-4 left-4',
  };

  return (
    <ErrorBoundary>
      <AIWidgetProvider 
        config={defaultConfig}
        branding={defaultBranding}
        theme={theme}
        wsManager={wsManagerRef.current}
      >
        <div 
          className={`nova-ai-widget fixed z-50 ${positionClasses[position]}`}
          style={cssCustomProperties}
          data-theme={theme}
        >
          {/* Ambient Background Effects */}
          <div className="absolute inset-0 pointer-events-none">
            {/* Floating particles */}
            {[...Array(8)].map((_, i) => (
              <div
                key={i}
                className="absolute w-1 h-1 bg-blue-400/20 rounded-full animate-float"
                style={{
                  left: `${Math.random() * 100}%`,
                  top: `${Math.random() * 100}%`,
                  animationDelay: `${Math.random() * 3}s`,
                  animationDuration: `${3 + Math.random() * 2}s`
                }}
              />
            ))}
            
            {/* Gradient orbs */}
            <div className="absolute -top-10 -right-10 w-20 h-20 bg-gradient-to-br from-blue-400/10 to-purple-500/10 rounded-full blur-xl animate-pulse-slow" />
            <div className="absolute -bottom-10 -left-10 w-16 h-16 bg-gradient-to-br from-purple-400/10 to-pink-500/10 rounded-full blur-xl animate-pulse-slow" style={{ animationDelay: '1s' }} />
          </div>

          {/* Floating Action Button */}
          <FloatingButton
            isOpen={widgetState.isOpen}
            hasUnreadMessages={widgetState.hasUnreadMessages}
            connectionStatus={widgetState.connectionStatus}
            branding={defaultBranding}
            onClick={handleToggleWidget}
            isMinimized={widgetState.isMinimized}
            onRestore={handleRestore}
            showNotification={widgetState.showNotification}
          />

          {/* Enhanced Proactive Engagement Prompt */}
          {widgetState.showProactivePrompt && !widgetState.isOpen && (
            <div className="absolute bottom-20 right-0 mb-2">
              <div className="relative">
                {/* Glow effect */}
                <div className="absolute inset-0 bg-gradient-to-r from-blue-500/20 to-purple-500/20 rounded-2xl blur-lg animate-pulse" />
                
                <div className="relative bg-white/95 backdrop-blur-xl rounded-2xl shadow-2xl border border-white/30 p-5 max-w-xs animate-fade-in">
                  {/* Background pattern */}
                  <div className="absolute inset-0 bg-gradient-to-br from-blue-50/50 to-purple-50/30 rounded-2xl" />
                  
                  <div className="relative z-10">
                    <div className="flex justify-between items-start mb-3">
                      <div className="flex items-center space-x-2">
                        <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center shadow-lg">
                          <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                          </svg>
                        </div>
                        <div>
                          <h4 className="font-semibold text-gray-800 text-sm">{defaultBranding.companyName}</h4>
                          <p className="text-xs text-gray-500">AI Assistant</p>
                        </div>
                      </div>
                      <button
                        onClick={handleDismissProactivePrompt}
                        className="p-1 hover:bg-gray-100 rounded-full transition-colors"
                        aria-label="Dismiss prompt"
                      >
                        <svg className="w-4 h-4 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                        </svg>
                      </button>
                    </div>
                    
                    <p className="text-sm text-gray-700 mb-4 leading-relaxed">
                      {proactiveEngagement.message}
                    </p>
                    
                    <div className="flex space-x-2">
                      <button
                        onClick={handleToggleWidget}
                        className="flex-1 bg-gradient-to-r from-blue-500 to-purple-600 text-white px-4 py-2 rounded-xl text-sm font-medium hover:from-blue-600 hover:to-purple-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                      >
                        Start Chat
                      </button>
                      <button
                        onClick={handleDismissProactivePrompt}
                        className="px-3 py-2 text-gray-500 hover:text-gray-700 text-sm transition-colors"
                      >
                        Later
                      </button>
                    </div>
                  </div>
                </div>
                
                {/* Enhanced Arrow */}
                <div className="absolute top-full right-8 -mt-1">
                  <div className="w-0 h-0 border-l-6 border-r-6 border-t-8 border-l-transparent border-r-transparent border-t-white/95" />
                </div>
              </div>
            </div>
          )}

          {/* Chat Window */}
          {widgetState.isOpen && (
            <>
              {!isAuthenticated ? (
                <LoginPrompt 
                  onClose={() => setWidgetState(prev => ({ ...prev, isOpen: false }))}
                  branding={defaultBranding}
                />
              ) : (
                <ChatWindow
                  isOpen={widgetState.isOpen}
                  connectionStatus={widgetState.connectionStatus}
                  onClose={() => setWidgetState(prev => ({ ...prev, isOpen: false }))}
                  onMinimize={handleMinimize}
                  wsManager={wsManagerRef.current}
                  user={user}
                  branding={defaultBranding}
                />
              )}
            </>
          )}
        </div>
      </AIWidgetProvider>
    </ErrorBoundary>
  );
};

export default NovaAIWidget;