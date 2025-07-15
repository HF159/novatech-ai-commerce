import React from 'react';

export const getCategoryIcon = (categoryName: string): React.ReactNode => {
  const name = categoryName.toLowerCase();
  
  if (name.includes('laptop')) {
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
      />
    );
  } else if (name.includes('smartphone') || name.includes('phone') || name.includes('mobile')) {
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z"
      />
    );
  } else if (name.includes('gaming') || name.includes('game')) {
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1.01M15 10h1.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    );
  } else if (name.includes('audio') || name.includes('headphone') || name.includes('speaker')) {
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z"
      />
    );
  } else if (name.includes('accessories') || name.includes('accessory')) {
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v14a2 2 0 01-2 2h-4zM7 21h10a2 2 0 002-2v-9a2 2 0 00-2-2H9a2 2 0 00-2 2v9a2 2 0 002 2z"
      />
    );
  } else {
    // Default category icon
    return (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"
      />
    );
  }
};

export const getCategoryEmoji = (categoryName: string): string => {
  const name = categoryName.toLowerCase();
  
  if (name.includes('smartphone') || name.includes('phone') || name.includes('mobile')) {
    return '📱';
  } else if (name.includes('laptop')) {
    return '💻';
  } else if (name.includes('gaming') || name.includes('game')) {
    return '🎮';
  } else if (name.includes('audio') || name.includes('headphone') || name.includes('speaker')) {
    return '🎧';
  } else if (name.includes('accessories') || name.includes('accessory')) {
    return '🔌';
  } else {
    return '📦';
  }
};