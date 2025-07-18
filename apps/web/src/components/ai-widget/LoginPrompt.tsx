/**
 * Login Prompt Component
 * 
 * Displays authentication requirement for unauthenticated users
 * with options to login or register
 */

import React from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

interface LoginPromptProps {
  onClose: () => void;
  branding: {
    logo?: string;
    primaryColor?: string;
    companyName?: string;
  };
}

export const LoginPrompt: React.FC<LoginPromptProps> = ({
  onClose,
  branding
}) => {
  const navigate = useNavigate();

  const handleLogin = () => {
    // Store current page to return after login
    sessionStorage.setItem('nova_ai_return_url', window.location.pathname);
    navigate('/login');
  };

  const handleRegister = () => {
    // Store current page to return after registration
    sessionStorage.setItem('nova_ai_return_url', window.location.pathname);
    navigate('/register');
  };

  return (
    <motion.div
      className="fixed bottom-20 right-4 w-96 bg-white rounded-lg shadow-xl border border-gray-200 overflow-hidden"
      initial={{ opacity: 0, scale: 0.8, y: 20 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.8, y: 20 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
    >
      {/* Header */}
      <div className={`bg-[${branding.primaryColor}] text-white p-4 flex items-center justify-between`}>
        <div className="flex items-center space-x-3">
          {branding.logo && (
            <img src={branding.logo} alt="Nova AI" className="w-8 h-8 rounded-xl object-cover" />
          )}
          <div>
            <h3 className="font-semibold text-sm">{branding.companyName} AI Assistant</h3>
            <p className="text-xs opacity-90">Authentication Required</p>
          </div>
        </div>
        
        <button
          onClick={onClose}
          className="p-1 hover:bg-white/20 rounded transition-colors"
          aria-label="Close"
        >
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
          </svg>
        </button>
      </div>

      {/* Content */}
      <div className="p-6">
        {/* Lock Icon */}
        <div className="text-center mb-6">
          <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
          </div>
          
          <h4 className="font-semibold text-gray-800 mb-2">
            Login Required
          </h4>
          
          <p className="text-sm text-gray-600 leading-relaxed">
            To chat with our AI assistant and get personalized help with your orders, 
            products, and recommendations, please sign in to your account.
          </p>
        </div>

        {/* Benefits List */}
        <div className="mb-6">
          <h5 className="font-medium text-gray-700 mb-3 text-sm">With an account, you can:</h5>
          <ul className="space-y-2 text-sm text-gray-600">
            <li className="flex items-center">
              <svg className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              Get help with your orders and returns
            </li>
            <li className="flex items-center">
              <svg className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              Receive personalized product recommendations
            </li>
            <li className="flex items-center">
              <svg className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              Save your conversation history
            </li>
            <li className="flex items-center">
              <svg className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              Manage your cart and wishlist
            </li>
          </ul>
        </div>

        {/* Action Buttons */}
        <div className="space-y-3">
          <button
            onClick={handleLogin}
            className={`
              w-full bg-[${branding.primaryColor}] text-white py-3 px-4 rounded-lg
              font-medium text-sm hover:opacity-90 transition-opacity
              focus:outline-none focus:ring-4 focus:ring-blue-300
            `}
          >
            Sign In to Your Account
          </button>
          
          <button
            onClick={handleRegister}
            className="w-full bg-gray-100 text-gray-700 py-3 px-4 rounded-lg font-medium text-sm hover:bg-gray-200 transition-colors focus:outline-none focus:ring-4 focus:ring-gray-300"
          >
            Create New Account
          </button>
        </div>

        {/* Guest Option Note */}
        <div className="mt-4 pt-4 border-t border-gray-100">
          <p className="text-xs text-gray-500 text-center">
            Looking for general product information? Try our{' '}
            <button 
              className="text-blue-600 hover:text-blue-800 underline"
              onClick={() => {
                // Navigate to product search or general help page
                navigate('/products');
                onClose();
              }}
            >
              product catalog
            </button>
            {' '}or{' '}
            <button 
              className="text-blue-600 hover:text-blue-800 underline"
              onClick={() => {
                // Navigate to help/FAQ page
                navigate('/help');
                onClose();
              }}
            >
              help center
            </button>
          </p>
        </div>
      </div>
    </motion.div>
  );
};

export default LoginPrompt;