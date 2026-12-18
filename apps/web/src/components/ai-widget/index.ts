/**
 * Nova AI Widget - Export Module
 * 
 * Central export file for all Nova AI Widget components and utilities
 */

// Main Widget Component
export { default as NovaAIWidget } from './NovaAIWidget';

// Core Components
export { FloatingButton } from './FloatingButton';
export { ChatWindow } from './ChatWindow';
export { ChatMessage } from './ChatMessage';
export { MessageInput } from './MessageInput';
export { TypingIndicator } from './TypingIndicator';
export { ConnectionStatus } from './ConnectionStatus';
export { LoginPrompt } from './LoginPrompt';
export { ProductRecommendations } from './ProductRecommendations';

// WebSocket and Context
export { WebSocketManager } from './WebSocketManager';
export { AIWidgetProvider, useAIWidget } from './AIWidgetContext';

// Type Exports
export type { MessageInputRef } from './MessageInput';
export type { ConnectionState } from './WebSocketManager';

// Re-export main component as default
export { NovaAIWidget as default } from './NovaAIWidget';