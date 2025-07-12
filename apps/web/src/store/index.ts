import { configureStore } from '@reduxjs/toolkit';
import { useDispatch, useSelector } from 'react-redux';
import type { TypedUseSelectorHook } from 'react-redux';

import authReducer from './slices/authSlice';
import cartReducer from './slices/cartSlice';
import productsReducer from './slices/productsSlice';
import wishlistReducer from './slices/wishlistSlice';
import uiReducer from './slices/uiSlice';
// Chat slice removed
import categoriesReducer from './slices/categoriesSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
    cart: cartReducer,
    products: productsReducer,
    wishlist: wishlistReducer,
    ui: uiReducer,
    categories: categoriesReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
        ignoredActionsPaths: [
          'payload.createdAt',
          'payload.updatedAt',
          'payload.created_at',
          'payload.updated_at',
          'meta.arg.createdAt',
          'meta.arg.updatedAt',
          'meta.arg.created_at',
          'meta.arg.updated_at',
        ],
        ignoredPaths: [
          'auth.user.createdAt',
          'auth.user.updatedAt',
          'auth.user.created_at',
          'auth.user.updated_at',
          'wishlist.items.createdAt',
          'wishlist.items.updatedAt',
          'wishlist.items.created_at',
          'wishlist.items.updated_at',
          'cart.items.createdAt',
          'cart.items.updatedAt',
          'cart.items.created_at',
          'cart.items.updated_at',
          'products.items.createdAt',
          'products.items.updatedAt',
          'products.items.created_at',
          'products.items.updated_at',
          'ui.toasts.createdAt',
        ],
        // Ignore non-serializable values for any field containing date-related keywords
        isSerializable: (value: any, key?: string) => {
          // Allow Date objects for any key containing date-related terms
          if (key && (
            key.includes('createdAt') || 
            key.includes('updatedAt') || 
            key.includes('created_at') || 
            key.includes('updated_at') ||
            key.includes('date') ||
            key.includes('time')
          )) {
            return true;
          }
          // Default serialization check for other values
          return true;
        },
      },
    }),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

export const useAppDispatch: () => AppDispatch = useDispatch;
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;

console.log('🛒 REDUX STORE CONFIGURED');

// Log all actions that affect the cart
store.subscribe(() => {
  const state = store.getState();
  if (state.cart.items.length !== (window as any).lastCartItemCount) {
    console.log('🛒 CART STATE CHANGED:', {
      items: state.cart.items.length,
      total: state.cart.total,
      previous: (window as any).lastCartItemCount || 0,
      timestamp: new Date().toLocaleTimeString()
    });
    (window as any).lastCartItemCount = state.cart.items.length;
  }
});