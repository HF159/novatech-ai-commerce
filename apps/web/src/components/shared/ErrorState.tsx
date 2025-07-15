import React from 'react';
import { Button } from './index';

export interface ErrorStateProps {
  title?: string;
  message?: string;
  actionText?: string;
  onAction?: () => void;
  variant?: 'default' | 'network' | 'notFound' | 'unauthorized';
  className?: string;
}

const ErrorState: React.FC<ErrorStateProps> = ({
  title,
  message,
  actionText = 'Try Again',
  onAction,
  variant = 'default',
  className = ''
}) => {
  const getErrorContent = () => {
    switch (variant) {
      case 'network':
        return {
          title: title || 'Network Error',
          message: message || 'Unable to connect to the server. Please check your internet connection and try again.',
          icon: (
            <svg className="w-16 h-16 text-[var(--error)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.268 18.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          )
        };
      
      case 'notFound':
        return {
          title: title || 'Not Found',
          message: message || 'The content you are looking for could not be found.',
          icon: (
            <svg className="w-16 h-16 text-[var(--text-secondary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          )
        };
      
      case 'unauthorized':
        return {
          title: title || 'Access Denied',
          message: message || 'You do not have permission to access this resource.',
          icon: (
            <svg className="w-16 h-16 text-[var(--warning)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
          )
        };
      
      default:
        return {
          title: title || 'Something went wrong',
          message: message || 'An unexpected error occurred. Please try again later.',
          icon: (
            <svg className="w-16 h-16 text-[var(--error)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L4.268 18.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          )
        };
    }
  };

  const errorContent = getErrorContent();

  return (
    <div className={`flex flex-col items-center justify-center text-center space-y-6 py-12 px-4 ${className}`}>
      <div className="relative">
        <div className="absolute inset-0 bg-gradient-to-br from-[var(--error)]/10 to-[var(--warning)]/10 rounded-3xl rotate-12 animate-pulse"></div>
        <div className="relative bg-[var(--bg-card)] rounded-2xl p-6 border border-[var(--border-primary)]">
          {errorContent.icon}
        </div>
      </div>
      
      <div className="space-y-4 max-w-md">
        <h3 className="text-2xl font-bold text-[var(--text-primary)]">
          {errorContent.title}
        </h3>
        <p className="text-[var(--text-secondary)] leading-relaxed">
          {errorContent.message}
        </p>
      </div>

      {onAction && (
        <Button
          onClick={onAction}
          variant="primary"
          leftIcon={
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
          }
        >
          {actionText}
        </Button>
      )}
    </div>
  );
};

export default ErrorState;