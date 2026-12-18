/**
 * Floating Action Button Component
 * 
 * Enhanced modern design with glassmorphism, gradient backgrounds, and premium animations
 */

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface FloatingButtonProps {
  isOpen: boolean;
  hasUnreadMessages: boolean;
  connectionStatus: 'disconnected' | 'connecting' | 'connected' | 'error';
  branding: {
    logo?: string;
    primaryColor?: string;
    companyName?: string;
  };
  onClick: () => void;
  isMinimized: boolean;
  onRestore: () => void;
  showNotification?: boolean;
}

export const FloatingButton: React.FC<FloatingButtonProps> = ({
  isOpen,
  hasUnreadMessages,
  connectionStatus,
  branding,
  onClick,
  isMinimized,
  onRestore,
  showNotification = false
}) => {
  /**
   * Get status indicator color and animation based on connection status
   */
  const getStatusIndicator = () => {
    switch (connectionStatus) {
      case 'connected':
        return {
          color: 'from-emerald-400 to-green-500',
          animation: 'animate-pulse',
          shadow: 'shadow-green-400/50'
        };
      case 'connecting':
        return {
          color: 'from-yellow-400 to-orange-500',
          animation: 'animate-bounce',
          shadow: 'shadow-yellow-400/50'
        };
      case 'error':
        return {
          color: 'from-red-400 to-rose-500',
          animation: 'animate-ping',
          shadow: 'shadow-red-400/50'
        };
      default:
        return {
          color: 'from-gray-400 to-gray-500',
          animation: '',
          shadow: 'shadow-gray-400/30'
        };
    }
  };

  /**
   * Get button styling based on state
   */
  const getButtonStyling = () => {
    const baseColor = branding.primaryColor || '#3B82F6';
    
    if (connectionStatus === 'error') {
      return {
        background: 'bg-gradient-to-br from-red-500 to-rose-600',
        hover: 'hover:from-red-600 hover:to-rose-700',
        glow: 'shadow-red-500/25'
      };
    }
    
    return {
      background: `bg-gradient-to-br from-blue-500 to-purple-600`,
      hover: 'hover:from-blue-600 hover:to-purple-700',
      glow: 'shadow-blue-500/25'
    };
  };

  /**
   * Handle button click - restore if minimized, otherwise toggle
   */
  const handleClick = () => {
    if (isMinimized) {
      onRestore();
    } else {
      onClick();
    }
  };

  const statusIndicator = getStatusIndicator();
  const buttonStyling = getButtonStyling();

  return (
    <div className="relative">
      {/* Enhanced Glow Effect Background */}
      <div className="absolute inset-0 rounded-full bg-gradient-to-br from-blue-400/30 to-purple-600/30 blur-2xl animate-pulse" />
      <div className="absolute inset-0 rounded-full bg-gradient-to-br from-cyan-400/20 to-pink-600/20 blur-xl animate-pulse" style={{ animationDelay: '1s' }} />
      
      {/* Enhanced Main Floating Button */}
      <motion.button
        onClick={handleClick}
        className={`
          relative flex items-center justify-center
          w-20 h-20 rounded-full shadow-2xl backdrop-blur-lg
          transition-all duration-500 ease-out
          focus:outline-none focus:ring-4 focus:ring-blue-400/30
          border-2 border-white/30
          ${buttonStyling.background}
          ${buttonStyling.hover}
          ${buttonStyling.glow}
          overflow-hidden group
          hover:shadow-3xl
        `}
        whileHover={{ 
          scale: 1.12,
          boxShadow: '0 30px 60px -15px rgba(0, 0, 0, 0.4), 0 0 0 8px rgba(102, 126, 234, 0.1)'
        }}
        whileTap={{ scale: 0.92 }}
        initial={{ scale: 0, rotate: -360, opacity: 0 }}
        animate={{ 
          scale: 1, 
          rotate: 0,
          opacity: 1,
          transition: { 
            type: "spring", 
            stiffness: 150, 
            damping: 12,
            delay: 0.1
          }
        }}
        aria-label={
          isMinimized 
            ? "Restore Nova AI chat"
            : isOpen 
              ? "Close Nova AI chat" 
              : "Open Nova AI chat"
        }
      >
        {/* Enhanced Animated Background Pattern */}
        <div className="absolute inset-0 bg-gradient-to-r from-white/15 via-transparent to-white/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
        <div className="absolute inset-0 bg-gradient-conic from-white/5 via-transparent to-white/5 opacity-0 group-hover:opacity-100 transition-opacity duration-700" />
        
        {/* Enhanced Floating Particles Effect */}
        <div className="absolute inset-0 overflow-hidden rounded-full">
          {[...Array(12)].map((_, i) => (
            <motion.div
              key={i}
              className="absolute w-1.5 h-1.5 bg-white/50 rounded-full"
              animate={{
                x: [0, Math.random() * 60 - 30],
                y: [0, Math.random() * 60 - 30],
                opacity: [0, 1, 0],
                scale: [0, 1.2, 0]
              }}
              transition={{
                duration: 2 + Math.random() * 3,
                repeat: Infinity,
                delay: Math.random() * 2,
                ease: "easeInOut"
              }}
              style={{
                left: `${Math.random() * 100}%`,
                top: `${Math.random() * 100}%`
              }}
            />
          ))}
        </div>
        
        {/* Orbital rings */}
        <div className="absolute inset-0 rounded-full border border-white/10 animate-spin" style={{ animationDuration: '8s' }} />
        <div className="absolute inset-2 rounded-full border border-white/5 animate-spin" style={{ animationDuration: '12s', animationDirection: 'reverse' }} />

        {/* Button Icon */}
        <div className="relative z-10">
          <AnimatePresence mode="wait">
            {isOpen && !isMinimized ? (
              // Enhanced Close icon when open
              <motion.svg
                key="close"
                className="w-9 h-9 text-white drop-shadow-2xl"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                initial={{ rotate: -360, opacity: 0, scale: 0.5 }}
                animate={{ rotate: 0, opacity: 1, scale: 1 }}
                exit={{ rotate: 360, opacity: 0, scale: 0.5 }}
                transition={{ duration: 0.6, ease: "easeInOut" }}
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M6 18L18 6M6 6l12 12" />
              </motion.svg>
            ) : branding.logo ? (
              // Custom logo when provided
              <motion.img
                key="logo"
                src={branding.logo}
                alt={`${branding.companyName} logo`}
                className="w-9 h-9 rounded-xl object-cover drop-shadow-lg"
                initial={{ rotate: 180, opacity: 0, scale: 0.8 }}
                animate={{ rotate: 0, opacity: 1, scale: 1 }}
                exit={{ rotate: -180, opacity: 0, scale: 0.8 }}
                transition={{ duration: 0.4, ease: "easeInOut" }}
              />
            ) : (
              // Enhanced Default chat icon with AI sparkle
              <motion.div
                key="chat"
                className="relative"
                initial={{ rotate: 360, opacity: 0, scale: 0.5 }}
                animate={{ rotate: 0, opacity: 1, scale: 1 }}
                exit={{ rotate: -360, opacity: 0, scale: 0.5 }}
                transition={{ duration: 0.6, ease: "easeInOut" }}
              >
                <svg
                  className="w-9 h-9 text-white drop-shadow-2xl"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
                {/* Enhanced AI Sparkle Effect */}
                <motion.div
                  className="absolute -top-2 -right-2 w-4 h-4 text-yellow-300"
                  animate={{
                    opacity: [0, 1, 0],
                    scale: [0.3, 1.2, 0.3],
                    rotate: [0, 180, 360]
                  }}
                  transition={{
                    duration: 3,
                    repeat: Infinity,
                    delay: 1,
                    ease: "easeInOut"
                  }}
                >
                  <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
                  </svg>
                </motion.div>
                
                {/* Additional sparkles */}
                <motion.div
                  className="absolute -bottom-1 -left-1 w-2 h-2 text-blue-300"
                  animate={{
                    opacity: [0, 0.8, 0],
                    scale: [0, 1, 0],
                    rotate: [0, 360]
                  }}
                  transition={{
                    duration: 2.5,
                    repeat: Infinity,
                    delay: 2
                  }}
                >
                  <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
                  </svg>
                </motion.div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Enhanced Connection Status Indicator */}
        <motion.div 
          className={`
            absolute -top-2 -right-2 w-6 h-6 rounded-full
            border-3 border-white shadow-xl
            bg-gradient-to-br ${statusIndicator.color}
            ${statusIndicator.animation}
            ${statusIndicator.shadow}
          `}
          animate={{
            scale: connectionStatus === 'connected' ? [1, 1.3, 1] : 1,
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        />
        
        {/* Status indicator glow */}
        <motion.div 
          className={`
            absolute -top-2 -right-2 w-6 h-6 rounded-full
            bg-gradient-to-br ${statusIndicator.color}
            blur-sm opacity-50
          `}
          animate={{
            scale: connectionStatus === 'connected' ? [1, 1.5, 1] : 1,
            opacity: connectionStatus === 'connected' ? [0.5, 0.8, 0.5] : 0.3
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        />

        {/* Enhanced Unread Messages Badge */}
        <AnimatePresence>
          {hasUnreadMessages && !isOpen && (
            <motion.div
              className="absolute -top-3 -left-3 bg-gradient-to-br from-red-500 to-pink-500 text-white text-sm rounded-full w-8 h-8 flex items-center justify-center font-bold border-3 border-white shadow-xl"
              initial={{ scale: 0, rotate: -360 }}
              animate={{ 
                scale: 1, 
                rotate: 0,
                boxShadow: [
                  '0 0 0 0 rgba(239, 68, 68, 0.7)',
                  '0 0 0 15px rgba(239, 68, 68, 0)',
                  '0 0 0 0 rgba(239, 68, 68, 0.7)'
                ]
              }}
              exit={{ scale: 0, rotate: 360 }}
              transition={{ 
                type: "spring", 
                stiffness: 300, 
                damping: 15,
                boxShadow: { duration: 2, repeat: Infinity }
              }}
            >
              <motion.span
                animate={{
                  scale: [1, 1.2, 1],
                  rotate: [0, 10, -10, 0]
                }}
                transition={{
                  duration: 0.5,
                  repeat: Infinity,
                  repeatDelay: 1
                }}
              >
                !
              </motion.span>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.button>

      {/* Enhanced Minimized State Label */}
      <AnimatePresence>
        {isMinimized && (
          <motion.div
            className="absolute bottom-full mb-4 right-0 pointer-events-none"
            initial={{ opacity: 0, y: 10, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.9 }}
            transition={{ duration: 0.3, ease: "easeOut" }}
          >
            <div className="bg-black/90 backdrop-blur-sm text-white text-sm px-4 py-2 rounded-xl shadow-2xl border border-white/10 whitespace-nowrap">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-gradient-to-r from-blue-400 to-purple-500 rounded-full animate-pulse" />
                <span className="font-medium">{branding.companyName || 'Nova AI'}</span>
                <span className="text-gray-300">(minimized)</span>
              </div>
              {/* Enhanced Arrow */}
              <div className="absolute top-full right-4 w-0 h-0 border-l-4 border-r-4 border-t-8 border-transparent border-t-black/90" />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Enhanced Hover Tooltip */}
      <AnimatePresence>
        {!isOpen && !isMinimized && !hasUnreadMessages && (
          <motion.div
            className="absolute bottom-full mb-4 right-0 pointer-events-none group"
            initial={{ opacity: 0, y: 10, scale: 0.9 }}
            animate={{ opacity: 0, y: 0, scale: 1 }}
            whileHover={{ opacity: 1 }}
            transition={{ duration: 0.3, ease: "easeOut" }}
          >
            <div className="bg-black/90 backdrop-blur-sm text-white text-sm px-4 py-3 rounded-xl shadow-2xl border border-white/10 whitespace-nowrap">
              <div className="flex items-center space-x-2">
                {connectionStatus === 'error' ? (
                  <>
                    <div className="w-2 h-2 bg-gradient-to-r from-red-400 to-rose-500 rounded-full animate-ping" />
                    <span className="text-red-300">Connection Error</span>
                    <span className="text-gray-300">- Click to retry</span>
                  </>
                ) : (
                  <>
                    <div className="w-2 h-2 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full animate-pulse" />
                    <span className="font-medium">Chat with {branding.companyName || 'Nova AI'}</span>
                    <span className="text-gray-300">AI</span>
                  </>
                )}
              </div>
              {/* Enhanced Arrow */}
              <div className="absolute top-full right-4 w-0 h-0 border-l-4 border-r-4 border-t-8 border-transparent border-t-black/90" />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Enhanced Pulse Animation for New Messages */}
      <AnimatePresence>
        {hasUnreadMessages && !isOpen && (
          <>
            {/* Outer Pulse Ring */}
            <motion.div
              className="absolute inset-0 rounded-full bg-gradient-to-br from-blue-400/40 to-purple-600/40 pointer-events-none"
              animate={{ 
                scale: [1, 1.4, 1],
                opacity: [0.6, 0.2, 0.6]
              }}
              transition={{ 
                duration: 2, 
                repeat: Infinity,
                ease: "easeInOut" 
              }}
            />
            {/* Inner Pulse Ring */}
            <motion.div
              className="absolute inset-0 rounded-full bg-gradient-to-br from-blue-500/50 to-purple-700/50 pointer-events-none"
              animate={{ 
                scale: [1, 1.2, 1],
                opacity: [0.8, 0.3, 0.8]
              }}
              transition={{ 
                duration: 1.5, 
                repeat: Infinity,
                ease: "easeInOut",
                delay: 0.2
              }}
            />
          </>
        )}
      </AnimatePresence>

      {/* Notification Badge (10 second timer) */}
      <AnimatePresence>
        {showNotification && !isOpen && !hasUnreadMessages && (
          <motion.div
            className="absolute -top-2 -right-2 bg-gradient-to-br from-orange-500 to-red-500 text-white text-xs rounded-full w-6 h-6 flex items-center justify-center font-bold border-2 border-white shadow-lg"
            initial={{ scale: 0, rotate: -180 }}
            animate={{ 
              scale: 1, 
              rotate: 0,
              boxShadow: [
                '0 0 0 0 rgba(249, 115, 22, 0.8)',
                '0 0 0 10px rgba(249, 115, 22, 0)',
                '0 0 0 0 rgba(249, 115, 22, 0.8)'
              ]
            }}
            exit={{ scale: 0, rotate: 180 }}
            transition={{ 
              type: "spring", 
              stiffness: 400, 
              damping: 20,
              boxShadow: {
                duration: 1.5,
                repeat: Infinity,
                ease: "easeInOut"
              }
            }}
          >
            !
          </motion.div>
        )}
      </AnimatePresence>

      {/* Breathing Animation Ring */}
      <motion.div
        className="absolute inset-0 rounded-full border-2 border-white/10 pointer-events-none"
        animate={{
          scale: [1, 1.05, 1],
          opacity: [0.2, 0.4, 0.2]
        }}
        transition={{
          duration: 4,
          repeat: Infinity,
          ease: "easeInOut"
        }}
      />
    </div>
  );
};