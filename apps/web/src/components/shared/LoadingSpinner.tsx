import React from 'react';

interface LoadingSpinnerProps {
  message?: string;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  overlay?: boolean;
  className?: string;
  variant?: 'spinner' | 'dots' | 'pulse' | 'skeleton';
  color?: 'primary' | 'secondary' | 'accent';
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ 
  message = 'Loading...', 
  size = 'md',
  overlay = false,
  className = '',
  variant = 'spinner',
  color = 'primary'
}) => {
  const sizeClasses = {
    sm: 'h-4 w-4',
    md: 'h-8 w-8',
    lg: 'h-12 w-12',
    xl: 'h-16 w-16'
  };

  const colorClasses = {
    primary: 'var(--accent-electric)',
    secondary: 'var(--accent-purple)',
    accent: 'var(--accent-neon)'
  };

  const renderSpinner = () => {
    switch (variant) {
      case 'dots':
        return (
          <div className="flex space-x-1">
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className={`${size === 'sm' ? 'w-2 h-2' : size === 'md' ? 'w-3 h-3' : 'w-4 h-4'} rounded-full animate-bounce`}
                style={{ 
                  backgroundColor: colorClasses[color],
                  animationDelay: `${i * 0.2}s`
                }}
              />
            ))}
          </div>
        );
      
      case 'pulse':
        return (
          <div 
            className={`${sizeClasses[size]} rounded-full animate-pulse`}
            style={{ backgroundColor: colorClasses[color] }}
          />
        );
      
      case 'skeleton':
        return (
          <div className="animate-pulse space-y-2">
            <div className="h-4 bg-white/20 rounded w-3/4"></div>
            <div className="h-4 bg-white/20 rounded w-1/2"></div>
            <div className="h-4 bg-white/20 rounded w-5/6"></div>
          </div>
        );
      
      default:
        return (
          <div className="relative">
            <div 
              className={`${sizeClasses[size]} border-4 rounded-full animate-spin`}
              style={{ 
                borderColor: `${colorClasses[color]}20`,
                borderTopColor: colorClasses[color]
              }}
            />
            <div 
              className={`absolute top-0 left-0 ${sizeClasses[size]} border-4 border-transparent rounded-full animate-spin`}
              style={{ 
                borderTopColor: colorClasses[color],
                animationDirection: 'reverse',
                animationDuration: '0.75s'
              }}
            />
          </div>
        );
    }
  };

  const spinner = (
    <div className={`flex flex-col items-center justify-center space-y-3 ${className}`}>
      {renderSpinner()}
      {message && variant !== 'skeleton' && (
        <span className="text-[var(--text-primary)] font-medium animate-pulse text-center">
          {message}
        </span>
      )}
    </div>
  );

  if (overlay) {
    return (
      <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
        <div className="glass rounded-2xl p-8 border border-white/10 backdrop-blur-xl">
          {spinner}
        </div>
      </div>
    );
  }

  return spinner;
};

export default LoadingSpinner;