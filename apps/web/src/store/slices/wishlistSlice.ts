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

export const addToWishlist = createAsyncThunk(
  'wishlist/addToWishlist',
  async (product: Product, { rejectWithValue, getState }) => {
    try {
      const wishlistItem = await wishlistService.addToWishlist(product);
      return wishlistItem;
    } catch (error: any) {
      console.warn('Wishlist API failed, using local fallback');
      
      // Create a local wishlist item as fallback
      const fallbackWishlistItem: WishlistItem = {
        id: `local-${Date.now()}`,
        product: product,
        addedAt: new Date().toISOString()
      };
      
      // Return the fallback item instead of rejecting
      return fallbackWishlistItem;
    }
  }
);

export const removeFromWishlist = createAsyncThunk(
  'wishlist/removeFromWishlist',
  async (productId: string, { rejectWithValue }) => {
    try {
      await wishlistService.removeFromWishlist(productId);
      return productId;
    } catch (error: any) {
      console.warn('Wishlist remove API failed, removing locally');
      // Still return the productId to remove it locally
      return productId;
    }
  }
);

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
  },
  extraReducers: (builder) => {
    builder
      .addCase(addToWishlist.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(addToWishlist.fulfilled, (state, action) => {
        state.isLoading = false;
        const exists = state.items.find(item => item.product.id === action.payload.product.id);
        if (!exists) {
          state.items.push(action.payload);
        }
      })
      .addCase(addToWishlist.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(removeFromWishlist.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(removeFromWishlist.fulfilled, (state, action) => {
        state.isLoading = false;
        state.items = state.items.filter(item => item.product.id !== action.payload);
      })
      .addCase(removeFromWishlist.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(loadWishlist.fulfilled, (state, action) => {
        state.items = action.payload.items;
      })
      .addCase(clearWishlist.fulfilled, (state) => {
        state.items = [];
      });
  },
});

export const { clearError } = wishlistSlice.actions;
export default wishlistSlice.reducer;