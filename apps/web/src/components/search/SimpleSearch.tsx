import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

interface SimpleSearchProps {
  placeholder?: string;
  className?: string;
  onSearch?: (query: string) => void;
  onClose?: () => void;
  autoFocus?: boolean;
}

const SimpleSearch: React.FC<SimpleSearchProps> = ({
  placeholder = "Search products...",
  className = "",
  onSearch,
  onClose,
  autoFocus = false
}) => {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      console.log('🔍 Searching for:', query);
      navigate(`/products?q=${encodeURIComponent(query)}`);
      onSearch?.(query);
      onClose?.();
    }
  };

  return (
    <div className={`relative ${className}`}>
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative bg-white/10 backdrop-blur-xl border border-white/20 rounded-full focus-within:border-blue-400 transition-all duration-300">
          <div className="flex items-center">
            {/* Search Icon */}
            <div className="pl-4 pr-3">
              <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            
            {/* Search Input */}
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={placeholder}
              autoFocus={autoFocus}
              className="flex-1 py-3 px-2 bg-transparent text-white placeholder-gray-400 text-sm focus:outline-none"
            />
            
            {/* Search Button */}
            <button
              type="submit"
              className="m-1.5 px-6 py-2 bg-gradient-to-r from-blue-500 to-purple-500 text-white text-sm font-semibold rounded-full hover:from-purple-500 hover:to-pink-500 transition-all duration-300"
            >
              Search
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default SimpleSearch;