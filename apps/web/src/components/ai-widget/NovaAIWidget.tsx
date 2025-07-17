/**
 * Nova AI Widget - Main Component
 * 
 * Intelligent chat assistant designed for e-commerce platforms
 * Features: Real-time WebSocket communication, authentication integration,
 * proactive engagement, and seamless Laravel backend connectivity
 */

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import type { RootState } from '../../store';
import { useAuth } from '../../hooks/useAuth';
import './NovaAIWidget.css';
import { ChatWindow } from './ChatWindow';
import { FloatingButton } from './FloatingButton';
import { LoginPrompt } from './LoginPrompt';
import { WebSocketManager } from './WebSocketManager';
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
    showProactivePrompt: false
  });

  // WebSocket manager reference
  const wsManagerRef = useRef<WebSocketManager | null>(null);
  
  // Proactive engagement timer
  const proactiveTimerRef = useRef<number | null>(null);
  
  // Page visibility and user activity tracking
  const lastActivityRef = useRef<number>(Date.now());
  const isPageVisibleRef = useRef<boolean>(true);

  // Default configuration
  const defaultConfig = {
    apiUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
    websocketUrl: import.meta.env.VITE_WS_URL || 'ws://192.168.10.104:8003',
    maxRetries: 3,
    reconnectDelay: 5000,
    ...config
  };

  // Default branding
  const defaultBranding = {
    logo: '/nova-ai-logo.svg',
    primaryColor: '#3B82F6',
    secondaryColor: '#1E40AF',
    companyName: 'Nova AI',
    ...branding
  };

  /**
   * Initialize WebSocket connection when widget opens and user is authenticated
   */
  const initializeWebSocket = useCallback(async () => {
    if (!isAuthenticated || !token || !widgetState.isOpen) {
      return;
    }

    try {
      setWidgetState(prev => ({ ...prev, connectionStatus: 'connecting' }));

      // Create WebSocket manager if not exists
      if (!wsManagerRef.current) {
        wsManagerRef.current = new WebSocketManager({
          url: defaultConfig.websocketUrl,
          token,
          userId: user?.id?.toString() || '',
          maxRetries: defaultConfig.maxRetries,
          reconnectDelay: defaultConfig.reconnectDelay,
        });

        // Set up event listeners
        wsManagerRef.current.on('connected', () => {
          setWidgetState(prev => ({ ...prev, connectionStatus: 'connected' }));
        });

        wsManagerRef.current.on('disconnected', () => {
          setWidgetState(prev => ({ ...prev, connectionStatus: 'disconnected' }));
        });

        wsManagerRef.current.on('error', (error: Error) => {
          console.error('WebSocket error:', error);
          setWidgetState(prev => ({ ...prev, connectionStatus: 'error' }));
        });

        wsManagerRef.current.on('message', (message: any) => {
          // Handle incoming messages
          if (!widgetState.isOpen) {
            setWidgetState(prev => ({ ...prev, hasUnreadMessages: true }));
          }
        });
      }

      // Connect to WebSocket
      await wsManagerRef.current.connect();

    } catch (error) {
      console.error('Failed to initialize WebSocket:', error);
      setWidgetState(prev => ({ ...prev, connectionStatus: 'error' }));
    }
  }, [isAuthenticated, token, user?.id, widgetState.isOpen, defaultConfig]);

  /**
   * Handle widget toggle (open/close)
   */
  const handleToggleWidget = useCallback(() => {
    if (!isAuthenticated) {
      // Show login prompt for unauthenticated users
      setWidgetState(prev => ({ 
        ...prev, 
        isOpen: true,
        hasUnreadMessages: false 
      }));
      return;
    }

    setWidgetState(prev => ({
      ...prev,
      isOpen: !prev.isOpen,
      hasUnreadMessages: prev.isOpen ? prev.hasUnreadMessages : false,
      showProactivePrompt: false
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
   * Initialize WebSocket when widget opens and user is authenticated
   */
  useEffect(() => {
    if (widgetState.isOpen && isAuthenticated) {
      initializeWebSocket();
    }
  }, [widgetState.isOpen, isAuthenticated, initializeWebSocket]);

  /**
   * Cleanup WebSocket on component unmount
   */
  useEffect(() => {
    return () => {
      if (wsManagerRef.current) {
        wsManagerRef.current.disconnect();
        wsManagerRef.current = null;
      }
      if (proactiveTimerRef.current) {
        window.clearTimeout(proactiveTimerRef.current);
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
          {/* Floating Action Button */}
          <FloatingButton
            isOpen={widgetState.isOpen}
            hasUnreadMessages={widgetState.hasUnreadMessages}
            connectionStatus={widgetState.connectionStatus}
            branding={defaultBranding}
            onClick={handleToggleWidget}
            isMinimized={widgetState.isMinimized}
            onRestore={handleRestore}
          />

          {/* Proactive Engagement Prompt */}
          {widgetState.showProactivePrompt && !widgetState.isOpen && (
            <div className="absolute bottom-16 right-0 mb-2">
              <div className="bg-white rounded-lg shadow-lg border p-4 max-w-xs animate-fade-in">
                <div className="flex justify-between items-start">
                  <p className="text-sm text-gray-700 flex-1 mr-2">
                    {proactiveEngagement.message}
                  </p>
                  <button
                    onClick={handleDismissProactivePrompt}
                    className="text-gray-400 hover:text-gray-600 flex-shrink-0"
                    aria-label="Dismiss prompt"
                  >
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                    </svg>
                  </button>
                </div>
                <button
                  onClick={handleToggleWidget}
                  className="mt-2 w-full bg-blue-600 text-white px-3 py-1 rounded text-sm hover:bg-blue-700 transition-colors"
                >
                  Start Chat
                </button>
              </div>
              {/* Arrow pointing to button */}
              <div className="absolute top-full right-6 -mt-1">
                <div className="w-0 h-0 border-l-8 border-r-8 border-t-8 border-l-transparent border-r-transparent border-t-white"></div>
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