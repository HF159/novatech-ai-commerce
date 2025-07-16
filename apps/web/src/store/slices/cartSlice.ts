import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import type { CartItem, Product } from '../../types';
import { cartService } from '../../services/cartService';
import { couponService, type AppliedCoupon } from '../../services/couponService';

interface CartState {
  items: CartItem[];
  subtotal: number;
  total: number;
  itemCount: number;
  isLoading: boolean;
  error: string | null;
  appliedCoupon: AppliedCoupon | null;
  discountAmount: number;
}

const initialState: CartState = {
  items: [],
  subtotal: 0,
  total: 0,
  itemCount: 0,
  isLoading: false,
  error: null,
  appliedCoupon: null,
  discountAmount: 0,
};

console.log('🛒 CART SLICE INITIALIZED with empty state');

// Coupon async thunks
export const applyCoupon = createAsyncThunk(
  'cart/applyCoupon',
  async (code: string, { dispatch, rejectWithValue }) => {
    try {
      const response = await couponService.applyCoupon(code);
      if (response.valid && response.coupon) {
        dispatch(applyCouponToCart({ 
          coupon: response.coupon
        }));
        return response;
      } else {
        return rejectWithValue(response.message || 'Failed to apply coupon');
      }
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to apply coupon');
    }
  }
);

export const removeCoupon = createAsyncThunk(
  'cart/removeCoupon',
  async (_, { dispatch, rejectWithValue }) => {
    try {
      await couponService.removeCoupon();
      dispatch(removeCouponFromCart());
      return { success: true };
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to remove coupon');
    }
  }
);

export const loadAppliedCoupon = createAsyncThunk(
  'cart/loadAppliedCoupon',
  async (_, { dispatch, rejectWithValue }) => {
    try {
      const response = await couponService.getAppliedCoupon();
      if (response.has_coupon && response.coupon) {
        // We need to fetch the full coupon details to get the discount_amount
        const validation = await couponService.validateCoupon(response.coupon.code);
        if (validation.valid && validation.coupon) {
          dispatch(applyCouponToCart({ 
            coupon: validation.coupon
          }));
        }
      }
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to load applied coupon');
    }
  }
);

// Simple action that only updates local state - no async thunk overhead
export const addToCartHybrid = ({ product, quantity = 1 }: { product: Product; quantity?: number }) => 
  (dispatch: any, getState: any) => {
    console.log('🛒 addToCartHybrid called:', product.name, 'quantity:', quantity);
    
    // Update local state immediately for instant UI feedback
    dispatch(cartSlice.actions.addItemToCartLocal({ product, quantity }));
    
    // Sync to server in background without causing re-renders
    setTimeout(async () => {
      try {
        console.log('🛒 Syncing to server...');
        await cartService.addToCart(product, quantity);
        console.log('🛒 Server sync successful');
      } catch (error) {
        console.error('🛒 Failed to sync cart to server:', error);
        // Don't throw error - local state already updated
      }
    }, 100); // Small delay to not block UI
  };

// Local cart actions for immediate UI response

// Keep async thunk for server sync (but don't use for immediate UI updates)
export const addToCart = createAsyncThunk(
  'cart/addToCart',
  async ({ product, quantity = 1 }: { product: Product; quantity?: number }, { rejectWithValue }) => {
    try {
      const cartItem = await cartService.addToCart(product, quantity);
      return cartItem;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to add item to cart');
    }
  }
);

export const removeFromCart = createAsyncThunk(
  'cart/removeFromCart',
  async (productId: string, { rejectWithValue }) => {
    try {
      await cartService.removeFromCart(productId);
      return productId;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to remove item from cart');
    }
  }
);

export const updateCartItemQuantity = createAsyncThunk(
  'cart/updateQuantity',
  async ({ productId, quantity }: { productId: string; quantity: number }, { rejectWithValue }) => {
    try {
      const updatedItem = await cartService.updateQuantity(productId, quantity);
      return updatedItem;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to update cart item');
    }
  }
);

export const clearCart = createAsyncThunk(
  'cart/clearCart',
  async (_, { rejectWithValue }) => {
    try {
      await cartService.clearCart();
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to clear cart');
    }
  }
);

export const loadCart = createAsyncThunk(
  'cart/loadCart',
  async (_, { rejectWithValue, getState }) => {
    try {
      const cart = await cartService.getCart();
      return cart;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to load cart');
    }
  }
);

// Load cart but preserve local items
export const loadCartSafe = createAsyncThunk(
  'cart/loadCartSafe',
  async (_, { rejectWithValue, getState, dispatch }) => {
    try {
      const state = getState() as any;
      const localItems = state.cart.items;
      const isAuthenticated = state.auth.isAuthenticated;
      
      console.log('🛒 loadCartSafe - Local items:', localItems.length, 'Auth:', isAuthenticated);
      
      // If not authenticated, just return local items
      if (!isAuthenticated) {
        console.log('🛒 loadCartSafe - Not authenticated, returning local items only');
        return localItems;
      }
      
      let serverCart = [];
      try {
        serverCart = await cartService.getCart();
        console.log('🛒 loadCartSafe - Server cart items:', serverCart.length);
        console.log('🛒 loadCartSafe - Server cart data:', serverCart);
        
        // Also load applied coupon if user is authenticated
        dispatch(loadAppliedCoupon());
      } catch (serverError) {
        console.warn('🛒 loadCartSafe - Server call failed, using local items only:', serverError);
        return localItems; // Return local items if server fails
      }
      
      // Merge local items with server items (prioritize local for recent additions)
      const mergedItems = [...localItems];
      
      serverCart.forEach(serverItem => {
        const existingLocal = mergedItems.find(local => local.product.id === serverItem.product.id);
        if (!existingLocal) {
          mergedItems.push(serverItem);
        }
      });
      
      console.log('🛒 loadCartSafe - Merged items:', mergedItems.length);
      return mergedItems;
    } catch (error: any) {
      console.error('🛒 loadCartSafe failed completely:', error);
      // Return local items as fallback
      const state = getState() as any;
      return state.cart.items || [];
    }
  }
);

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    // Local actions for immediate UI response
    addItemToCartLocal: (state, action) => {
      const { product, quantity = 1 } = action.payload;
      console.log('🛒 addItemToCartLocal called:', product.name, 'current items:', state.items.length);
      
      const existingItem = state.items.find(item => item.product.id === product.id);
      
      if (existingItem) {
        existingItem.quantity += quantity;
        console.log('🛒 Updated existing item, new quantity:', existingItem.quantity);
      } else {
        const newItem: CartItem = {
          id: `temp_${product.id}_${Date.now()}`,
          product,
          quantity,
          addedAt: new Date().toISOString(),
        };
        state.items.push(newItem);
        console.log('🛒 Added new item, total items now:', state.items.length);
      }
      cartSlice.caseReducers.calculateTotals(state);
      console.log('🛒 Final cart state - items:', state.items.length, 'total:', state.total);
    },
    removeItemFromCartLocal: (state, action) => {
      const productId = action.payload;
      state.items = state.items.filter(item => item.product.id !== productId);
      cartSlice.caseReducers.calculateTotals(state);
    },
    updateItemQuantityLocal: (state, action) => {
      const { productId, quantity } = action.payload;
      const item = state.items.find(item => item.product.id === productId);
      
      if (item) {
        if (quantity <= 0) {
          state.items = state.items.filter(item => item.product.id !== productId);
        } else {
          item.quantity = quantity;
        }
      }
      cartSlice.caseReducers.calculateTotals(state);
    },
    clearCartLocal: (state) => {
      state.items = [];
      state.total = 0;
      state.itemCount = 0;
    },
    clearError: (state) => {
      state.error = null;
    },
    calculateTotals: (state) => {
      state.itemCount = state.items.reduce((total, item) => total + item.quantity, 0);
      state.subtotal = state.items.reduce((total, item) => {
        const price = item.product.salePrice || item.product.price;
        return total + (price * item.quantity);
      }, 0);
      
      // Calculate discount based on current subtotal
      if (state.appliedCoupon) {
        if (state.appliedCoupon.discount_type === 'percentage') {
          // Recalculate percentage discount based on current subtotal
          state.discountAmount = Math.round((state.subtotal * state.appliedCoupon.discount_amount) / 100 * 100) / 100;
        } else if (state.appliedCoupon.discount_type === 'fixed') {
          // Use fixed discount amount but don't exceed subtotal
          state.discountAmount = Math.min(state.appliedCoupon.discount_amount, state.subtotal);
        } else {
          state.discountAmount = 0;
        }
      } else {
        state.discountAmount = 0;
      }
      
      state.total = state.subtotal - state.discountAmount;
    },
    applyCouponToCart: (state, action) => {
      const { coupon } = action.payload;
      state.appliedCoupon = {
        code: coupon.code,
        coupon_id: coupon.id,
        discount_amount: coupon.discount_amount, // Store the percentage or fixed amount, not the calculated discount
        discount_type: coupon.discount_type
      };
      cartSlice.caseReducers.calculateTotals(state);
    },
    removeCouponFromCart: (state) => {
      state.appliedCoupon = null;
      cartSlice.caseReducers.calculateTotals(state);
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(addToCart.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        state.isLoading = false;
        const existingItem = state.items.find(item => item.product.id === action.payload.product.id);
        if (existingItem) {
          existingItem.quantity += action.payload.quantity;
        } else {
          state.items.push(action.payload);
        }
        cartSlice.caseReducers.calculateTotals(state);
      })
      .addCase(addToCart.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(removeFromCart.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(removeFromCart.fulfilled, (state, action) => {
        state.isLoading = false;
        state.items = state.items.filter(item => item.product.id !== action.payload);
        cartSlice.caseReducers.calculateTotals(state);
      })
      .addCase(removeFromCart.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(updateCartItemQuantity.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(updateCartItemQuantity.fulfilled, (state, action) => {
        state.isLoading = false;
        const item = state.items.find(item => item.product.id === action.payload.product.id);
        if (item) {
          item.quantity = action.payload.quantity;
        }
        cartSlice.caseReducers.calculateTotals(state);
      })
      .addCase(updateCartItemQuantity.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(clearCart.fulfilled, (state) => {
        state.items = [];
        state.total = 0;
        state.itemCount = 0;
      })
      .addCase(loadCart.fulfilled, (state, action) => {
        state.items = action.payload;
        cartSlice.caseReducers.calculateTotals(state);
      })
      .addCase(loadCartSafe.fulfilled, (state, action) => {
        console.log('🛒 loadCartSafe.fulfilled - received items:', action.payload.length);
        console.log('🛒 loadCartSafe.fulfilled - previous items:', state.items.length);
        
        // If we're replacing items with fewer items, log this as suspicious
        if (state.items.length > 0 && action.payload.length === 0) {
          console.log('🚨 SUSPICIOUS: loadCartSafe.fulfilled is replacing', state.items.length, 'items with 0 items!');
          console.log('🚨 This might be why cart items disappear');
        }
        
        state.items = action.payload;
        cartSlice.caseReducers.calculateTotals(state);
        console.log('🛒 loadCartSafe.fulfilled - final items:', state.items.length);
      })
      .addCase(loadCartSafe.rejected, (state, action) => {
        console.log('🛒 loadCartSafe.rejected - keeping current items:', state.items.length);
        // Don't clear items on failure, keep current state
      });
  },
});

export const { 
  addItemToCartLocal, 
  removeItemFromCartLocal, 
  updateItemQuantityLocal, 
  clearCartLocal, 
  clearError, 
  calculateTotals,
  applyCouponToCart,
  removeCouponFromCart
} = cartSlice.actions;

export default cartSlice.reducer;