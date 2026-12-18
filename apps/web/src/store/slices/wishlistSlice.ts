import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import type { WishlistItem, Product } from '../../types';
import { wishlistService } from '../../services/wishlistService';

interface WishlistState {
  items: WishlistItem[];
  isLoading: boolean;
  error: string | null;
}

const initialState: WishlistState = {
  items: [],
  isLoading: false,
  error: null,
};

export const addToWishlist = (product: Product) => 
  (dispatch: any, getState: any) => {
    // Create local item immediately for instant UI response
    const localWishlistItem: WishlistItem = {
      id: `local-${Date.now()}`,
      product: product,
      addedAt: new Date().toISOString()
    };
    
    // Update local state immediately
    dispatch(wishlistSlice.actions.addToWishlistLocal(localWishlistItem));
    
    // Sync to server in background without blocking UI
    setTimeout(async () => {
      try {
        await wishlistService.addToWishlist(product);
        console.log('Wishlist synced to server successfully');
      } catch (error: any) {
        console.warn('Wishlist API failed, keeping local version');
      }
    }, 100);
  };

export const removeFromWishlist = (productId: string) => 
  (dispatch: any, getState: any) => {
    // Update local state immediately
    dispatch(wishlistSlice.actions.removeFromWishlistLocal(productId));
    
    // Sync to server in background without blocking UI
    setTimeout(async () => {
      try {
        await wishlistService.removeFromWishlist(productId);
        console.log('Wishlist item removed from server successfully');
      } catch (error: any) {
        console.warn('Wishlist remove API failed, keeping local removal');
      }
    }, 100);
  };

export const loadWishlist = createAsyncThunk(
  'wishlist/loadWishlist',
  async (_, { rejectWithValue }) => {
    try {
      const wishlist = await wishlistService.getWishlist();
      return wishlist;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to load wishlist');
    }
  }
);

export const clearWishlist = createAsyncThunk(
  'wishlist/clearWishlist',
  async (_, { rejectWithValue }) => {
    try {
      await wishlistService.clearWishlist();
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to clear wishlist');
    }
  }
);

const wishlistSlice = createSlice({
  name: 'wishlist',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    addToWishlistLocal: (state, action) => {
      const exists = state.items.find(item => item.product.id === action.payload.product.id);
      if (!exists) {
        state.items.push(action.payload);
      }
    },
    removeFromWishlistLocal: (state, action) => {
      state.items = state.items.filter(item => item.product.id !== action.payload);
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loadWishlist.fulfilled, (state, action) => {
        state.items = action.payload.items;
      })
      .addCase(clearWishlist.fulfilled, (state) => {
        state.items = [];
      });
  },
});

export const { clearError, addToWishlistLocal, removeFromWishlistLocal } = wishlistSlice.actions;
export default wishlistSlice.reducer;