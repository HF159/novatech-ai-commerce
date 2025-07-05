import React, { useEffect } from 'react';
import { useAppDispatch, useAppSelector } from '../../store';
import { removeToast } from '../../store/slices/uiSlice';

const ToastContainer: React.FC = () => {
  const dispatch = useAppDispatch();
  const toasts = useAppSelector((state) => state.ui.toasts);

  useEffect(() => {
    toasts.forEach((toast) => {
      if (toast.duration && toast.duration > 0) {
        // Calculate duration based on message length for better readability
        const messageLength = (toast.title + (toast.message || '')).length;
        const baseDuration = toast.duration;
        const adjustedDuration = Math.max(baseDuration, Math.min(messageLength * 80, 15000)); // Min 80ms per char, max 15s
        
        const timer = setTimeout(() => {
          dispatch(removeToast(toast.id));
        }, adjustedDuration);

        return () => clearTimeout(timer);
      }
    });
  }, [toasts, dispatch]);

  if (toasts.length === 0) return null;

  return (
    <div className="fixed top-6 right-4 left-4 sm:left-auto sm:right-6 z-50 space-y-3 max-w-lg sm:min-w-80">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`
            w-full glass backdrop-blur-xl shadow-xl rounded-xl pointer-events-auto border animate-fade-in-right
            ${toast.type === 'success' ? 'border-l-4 border-green-500 bg-green-50/10' : ''}
            ${toast.type === 'error' ? 'border-l-4 border-red-500 bg-red-50/10' : ''}
            ${toast.type === 'warning' ? 'border-l-4 border-yellow-500 bg-yellow-50/10' : ''}
            ${toast.type === 'info' ? 'border-l-4 border-blue-500 bg-blue-50/10' : ''}
          `}
        >
          <div className="p-4">
            <div className="flex items-start">
              <div className="flex-shrink-0">
                {toast.type === 'success' && (
                  <svg className="h-6 w-6 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                )}
                {toast.type === 'error' && (
                  <svg className="h-6 w-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                )}
                {toast.type === 'warning' && (
                  <svg className="h-6 w-6 text-yellow-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16c-.77.833.192 2.5 1.732 2.5z" />
                  </svg>
                )}
                {toast.type === 'info' && (
                  <svg className="h-6 w-6 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                )}
              </div>
              <div className="ml-3 flex-1 pt-0.5 min-w-0">
                <p className="text-base font-semibold text-[var(--text-primary)] break-words">{toast.title}</p>
                {toast.message && (
                  <p className="mt-2 text-base text-[var(--text-secondary)] leading-relaxed break-words whitespace-pre-wrap">{toast.message}</p>
                )}
              </div>
              <div className="ml-4 flex-shrink-0 flex">
                <button
                  className="rounded-md inline-flex text-[var(--text-secondary)] hover:text-[var(--text-primary)] focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-[var(--accent-electric)] transition-colors duration-200"
                  onClick={() => dispatch(removeToast(toast.id))}
                >
                  <span className="sr-only">Close</span>
                  <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default ToastContainer;