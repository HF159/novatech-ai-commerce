/**
 * AI Widget Context Provider
 * 
 * Provides shared context and state management for the Nova AI Widget
 * including configuration, WebSocket manager, and global widget state
 */

import React, { createContext, useContext } from 'react';
import type { ReactNode } from 'react';
import { WebSocketManager } from './WebSocketManager';

interface AIWidgetConfig {
  apiUrl?: string;
  websocketUrl?: string;
  maxRetries?: number;
  reconnectDelay?: number;
}

interface AIWidgetBranding {
  logo?: string;
  primaryColor?: string;
  secondaryColor?: string;
  companyName?: string;
}

interface AIWidgetContextType {
  config: AIWidgetConfig;
  branding: AIWidgetBranding;
  theme: 'light' | 'dark' | 'auto';
  wsManager: WebSocketManager | null;
}

const AIWidgetContext = createContext<AIWidgetContextType | undefined>(undefined);

interface AIWidgetProviderProps {
  children: ReactNode;
  config: AIWidgetConfig;
  branding: AIWidgetBranding;
  theme: 'light' | 'dark' | 'auto';
  wsManager: WebSocketManager | null;
}

export const AIWidgetProvider: React.FC<AIWidgetProviderProps> = ({
  children,
  config,
  branding,
  theme,
  wsManager
}) => {
  const contextValue: AIWidgetContextType = {
    config,
    branding,
    theme,
    wsManager
  };

  return (
    <AIWidgetContext.Provider value={contextValue}>
      {children}
    </AIWidgetContext.Provider>
  );
};

/**
 * Hook to use AI Widget context
 */
export const useAIWidget = (): AIWidgetContextType => {
  const context = useContext(AIWidgetContext);
  
  if (context === undefined) {
    throw new Error('useAIWidget must be used within an AIWidgetProvider');
  }
  
  return context;
};

export default AIWidgetContext;