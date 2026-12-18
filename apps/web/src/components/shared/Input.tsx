import React from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helpText?: string;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  variant?: 'default' | 'modern';
  fullWidth?: boolean;
}

const Input: React.FC<InputProps> = ({
  label,
  error,
  helpText,
  leftIcon,
  rightIcon,
  variant = 'modern',
  fullWidth = true,
  className = '',
  id,
  ...props
}) => {
  const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;
  
  const baseClasses = 'transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:border-transparent';
  
  const variantClasses = {
    default: 'border border-gray-300 rounded-lg bg-white text-gray-900 placeholder-gray-500',
    modern: 'input-modern border border-white/20 rounded-xl bg-white/5 text-[var(--text-primary)] placeholder-[var(--text-secondary)] backdrop-blur-sm'
  };
  
  const errorClasses = error ? 'border-red-500 focus:ring-red-500' : '';
  
  const paddingClasses = {
    default: 'px-3 py-2',
    withLeftIcon: 'pl-11 pr-3 py-3',
    withRightIcon: 'pl-3 pr-11 py-3',
    withBothIcons: 'pl-11 pr-11 py-3'
  };
  
  const getPaddingClass = () => {
    if (leftIcon && rightIcon) return paddingClasses.withBothIcons;
    if (leftIcon) return paddingClasses.withLeftIcon;
    if (rightIcon) return paddingClasses.withRightIcon;
    return paddingClasses.default;
  };
  
  return (
    <div className={fullWidth ? 'w-full' : ''}>
      {label && (
        <label htmlFor={inputId} className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
          {label}
        </label>
      )}
      <div className="relative">
        {leftIcon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <div className="w-5 h-5 text-[var(--text-secondary)]">
              {leftIcon}
            </div>
          </div>
        )}
        <input
          id={inputId}
          className={`
            ${baseClasses}
            ${variantClasses[variant]}
            ${getPaddingClass()}
            ${errorClasses}
            ${fullWidth ? 'w-full' : ''}
            ${className}
          `}
          {...props}
        />
        {rightIcon && (
          <div className="absolute inset-y-0 right-0 pr-3 flex items-center">
            <div className="w-5 h-5 text-[var(--text-secondary)]">
              {rightIcon}
            </div>
          </div>
        )}
      </div>
      {error && (
        <p className="mt-1 text-sm text-red-500 flex items-center">
          <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
          </svg>
          {error}
        </p>
      )}
      {helpText && !error && (
        <p className="mt-1 text-sm text-[var(--text-secondary)]">{helpText}</p>
      )}
    </div>
  );
};

export default Input;