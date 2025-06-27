import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  variant?: 'default' | 'glass' | 'elevated' | 'outlined';
  padding?: 'sm' | 'md' | 'lg' | 'xl' | 'none';
  hoverable?: boolean;
  clickable?: boolean;
  onClick?: () => void;
  style?: React.CSSProperties;
}

const Card: React.FC<CardProps> = ({
  children,
  className = '',
  variant = 'default',
  padding = 'md',
  hoverable = false,
  clickable = false,
  onClick,
  style
}) => {
  const baseClasses = 'rounded-2xl transition-all duration-300';
  
  const variantClasses = {
    default: 'bg-[var(--bg-card)] border border-white/10',
    glass: 'glass border border-white/10 backdrop-blur-xl',
    elevated: 'bg-[var(--bg-card)] shadow-xl border border-white/5',
    outlined: 'border-2 border-[var(--accent-electric)]/20 bg-transparent'
  };
  
  const paddingClasses = {
    none: '',
    sm: 'p-4',
    md: 'p-6',
    lg: 'p-8',
    xl: 'p-12'
  };
  
  const interactiveClasses = {
    hoverable: hoverable ? 'hover:scale-[1.02] hover:shadow-2xl' : '',
    clickable: clickable ? 'cursor-pointer hover:scale-[1.02] hover:shadow-2xl active:scale-[0.98]' : ''
  };
  
  return (
    <div
      className={`
        ${baseClasses}
        ${variantClasses[variant]}
        ${paddingClasses[padding]}
        ${interactiveClasses.hoverable}
        ${interactiveClasses.clickable}
        ${className}
      `}
      style={style}
      onClick={clickable ? onClick : undefined}
      role={clickable ? 'button' : undefined}
      tabIndex={clickable ? 0 : undefined}
    >
      {children}
    </div>
  );
};

export default Card;