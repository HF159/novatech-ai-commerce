/**
 * Connection Status Component
 * 
 * Shows WebSocket connection status with visual indicators
 */

import React from 'react';
import { motion } from 'framer-motion';

interface ConnectionStatusProps {
  status: 'disconnected' | 'connecting' | 'connected' | 'error';
  showLabel?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export const ConnectionStatus: React.FC<ConnectionStatusProps> = ({
  status,
  showLabel = false,
  size = 'sm'
}) => {
  const getStatusConfig = () => {
    switch (status) {
      case 'connected':
        return {
          color: 'bg-green-400',
          label: 'Connected',
          icon: (
            <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
            </svg>
          )
        };
      case 'connecting':
        return {
          color: 'bg-yellow-400',
          label: 'Connecting',
          icon: (
            <svg className="w-3 h-3 text-white animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          )
        };
      case 'error':
        return {
          color: 'bg-red-400',
          label: 'Error',
          icon: (
            <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
          )
        };
      default:
        return {
          color: 'bg-gray-400',
          label: 'Disconnected',
          icon: (
            <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M13.477 14.89A6 6 0 015.11 6.524l8.367 8.368zm1.414-1.414L6.524 5.11a6 6 0 018.367 8.367zM18 10a8 8 0 11-16 0 8 8 0 0116 0z" clipRule="evenodd" />
            </svg>
          )
        };
    }
  };

  const sizeConfig = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8'
  };

  const config = getStatusConfig();

  return (
    <div className="flex items-center space-x-2">
      {/* Status Indicator */}
      <motion.div
        className={`
          ${sizeConfig[size]} rounded-full ${config.color} 
          flex items-center justify-center border border-white/20
          ${status === 'connecting' ? 'animate-pulse' : ''}
        `}
        animate={status === 'connecting' ? { scale: [1, 1.1, 1] } : {}}
        transition={{ duration: 1, repeat: Infinity }}
      >
        {config.icon}
      </motion.div>

      {/* Status Label */}
      {showLabel && (
        <span className={`
          text-xs font-medium
          ${status === 'connected' ? 'text-green-600' : 
            status === 'connecting' ? 'text-yellow-600' :
            status === 'error' ? 'text-red-600' : 'text-gray-500'}
        `}>
          {config.label}
        </span>
      )}
    </div>
  );
};

export default ConnectionStatus;