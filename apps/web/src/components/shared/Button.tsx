import React from 'react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  children?: React.ReactNode;
  isLoading?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  /** Shorthand for leftIcon */
  icon?: React.ReactNode;
  fullWidth?: boolean;
}

const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  children,
  isLoading = false,
  leftIcon,
  rightIcon,
  icon,
  fullWidth = false,
  className = '',
  disabled,
  ...props
}) => {
  leftIcon = leftIcon ?? icon;
  const baseClasses = 'inline-flex items-center justify-center font-semibold transition-all duration-300 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-[var(--bg-primary)] disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100';
  
  const variantClasses = {
    primary: 'btn-primary-gradient text-white shadow-lg hover:shadow-xl',
    secondary: 'btn-secondary',
    outline: 'glass border border-[var(--accent-electric)]/50 text-[var(--accent-electric)] hover:text-white hover:bg-[var(--accent-electric)]/10',
    ghost: 'text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5',
    danger: 'bg-red-600 text-white shadow-lg hover:bg-red-500 hover:shadow-xl'
  };
  
  const sizeClasses = {
    sm: 'px-4 py-2 text-sm rounded-lg',
    md: 'px-6 py-3 text-base rounded-xl',
    lg: 'px-8 py-4 text-lg rounded-2xl'
  };
  
  const iconSizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-5 h-5',
    lg: 'w-6 h-6'
  };

  return (
    <button
      className={`${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]} ${fullWidth ? 'w-full' : ''} ${className}`}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading ? (
        <div className={`${iconSizeClasses[size]} border-2 border-white/20 rounded-full animate-spin border-t-white mr-2`} />
      ) : leftIcon ? (
        <span className={`${iconSizeClasses[size]} mr-2`}>{leftIcon}</span>
      ) : null}
      
      {children != null && <span>{children}</span>}
      
      {rightIcon && !isLoading && (
        <span className={`${iconSizeClasses[size]} ml-2`}>{rightIcon}</span>
      )}
    </button>
  );
};

export default Button;