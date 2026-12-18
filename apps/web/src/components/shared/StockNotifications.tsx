import React, { useEffect } from 'react';
import { useRealTimeStock } from '../../hooks/useRealTimeStock';

interface StockNotificationsProps {
  productIds: string[];
  position?: 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';
  maxNotifications?: number;
}

const StockNotifications: React.FC<StockNotificationsProps> = ({
  productIds,
  position = 'top-right',
  maxNotifications = 5
}) => {
  const { notifications, isConnected, removeNotification } = useRealTimeStock(productIds);

  // Auto-remove notifications after 8 seconds
  useEffect(() => {
    const timers: number[] = [];
    
    notifications.forEach(notification => {
      const timer = setTimeout(() => {
        removeNotification(notification.id);
      }, 8000);
      timers.push(timer);
    });

    return () => {
      timers.forEach(timer => clearTimeout(timer));
    };
  }, [notifications, removeNotification]);

  const positionClasses = {
    'top-right': 'top-4 right-4',
    'top-left': 'top-4 left-4',
    'bottom-right': 'bottom-4 right-4',
    'bottom-left': 'bottom-4 left-4'
  };

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'out_of_stock':
        return (
          <div className="w-6 h-6 bg-red-500 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </div>
        );
      case 'low_stock':
        return (
          <div className="w-6 h-6 bg-yellow-500 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
        );
      case 'restocked':
        return (
          <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
        );
      default:
        return (
          <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        );
    }
  };

  const getNotificationColors = (type: string) => {
    switch (type) {
      case 'out_of_stock':
        return 'border-red-500/30 bg-red-500/10 text-red-300';
      case 'low_stock':
        return 'border-yellow-500/30 bg-yellow-500/10 text-yellow-300';
      case 'restocked':
        return 'border-green-500/30 bg-green-500/10 text-green-300';
      default:
        return 'border-blue-500/30 bg-blue-500/10 text-blue-300';
    }
  };

  if (notifications.length === 0) return null;

  return (
    <div className={`fixed ${positionClasses[position]} z-50 space-y-3 w-96 max-w-sm`}>
      {/* Connection Status */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2 text-xs">
          <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'} animate-pulse`}></div>
          <span className="text-[var(--text-secondary)]">
            {isConnected ? 'Live Stock Updates' : 'Disconnected'}
          </span>
        </div>
      </div>

      {/* Notifications */}
      {notifications.slice(0, maxNotifications).map((notification, index) => (
        <div
          key={notification.id}
          className={`
            relative backdrop-blur-xl border rounded-2xl p-4 shadow-lg
            animate-fade-in-right transition-all duration-300 hover:scale-105
            ${getNotificationColors(notification.type)}
          `}
          style={{ animationDelay: `${index * 0.1}s` }}
          role="alert"
          aria-live="polite"
        >
          {/* Close Button */}
          <button
            onClick={() => removeNotification(notification.id)}
            className="absolute top-2 right-2 p-1 rounded-full hover:bg-white/10 transition-colors duration-200"
            aria-label="Close notification"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>

          {/* Notification Content */}
          <div className="flex items-start space-x-3 pr-6">
            {getNotificationIcon(notification.type)}
            
            <div className="flex-1 min-w-0">
              <p className="text-base font-medium leading-snug break-words whitespace-pre-wrap">
                {notification.message}
              </p>
              <p className="text-sm opacity-70 mt-2">
                {new Date(notification.timestamp).toLocaleTimeString()}
              </p>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-white/20 rounded-b-2xl overflow-hidden">
            <div 
              className="h-full bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] animate-pulse"
            />
          </div>
        </div>
      ))}
      
    </div>
  );
};

export default StockNotifications;