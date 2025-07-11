import { createSlice, createAsyncThunk, createSelector, type PayloadAction } from '@reduxjs/toolkit';
import { categoryService } from '../../services/categoryService';
import type { Category } from '../../types/product';

interface CategoriesState {
  categories: Category[];
  isLoading: boolean;
  error: string | null;
  lastFetched: number | null;
}

const initialState: CategoriesState = {
  categories: [],
  isLoading: false,
  error: null,
  lastFetched: null,
};

// Async thunks
export const fetchCategories = createAsyncThunk(
  'categories/fetchCategories',
  async (useCache: boolean = true, { rejectWithValue }) => {
    try {
      const categories = await categoryService.getCategories(useCache);
      return categories;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch categories');
    }
  }
);

export const createCategory = createAsyncThunk(
  'categories/createCategory',
  async (categoryData: { name: string; description?: string; is_active?: boolean }, { rejectWithValue, dispatch }) => {
    try {
      const category = await categoryService.createCategory(categoryData);
      // Refresh categories after creating
      dispatch(fetchCategories(false));
      return category;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to create category');
    }
  }
);

export const updateCategory = createAsyncThunk(
  'categories/updateCategory',
  async ({ id, data }: { id: string | number; data: { name?: string; description?: string; is_active?: boolean } }, { rejectWithValue, dispatch }) => {
    try {
      const category = await categoryService.updateCategory(id, data);
      // Refresh categories after updating
      dispatch(fetchCategories(false));
      return category;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to update category');
    }
  }
);

export const deleteCategory = createAsyncThunk(
  'categories/deleteCategory',
  async (categoryId: string | number, { rejectWithValue, dispatch }) => {
    try {
      await categoryService.deleteCategory(categoryId);
      // Refresh categories after deleting
      dispatch(fetchCategories(false));
      return categoryId;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to delete category');
    }
  }
);

// Slice
const categoriesSlice = createSlice({
  name: 'categories',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearCache: (state) => {
      state.categories = [];
      state.lastFetched = null;
      // Also clear service cache
      categoryService.clearCache();
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch categories
      .addCase(fetchCategories.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchCategories.fulfilled, (state, action: PayloadAction<Category[]>) => {
        state.isLoading = false;
        state.categories = action.payload;
        state.lastFetched = Date.now();
        state.error = null;
      })
      .addCase(fetchCategories.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })

      // Create category
      .addCase(createCategory.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(createCategory.fulfilled, (state) => {
        state.isLoading = false;
        state.error = null;
        // Categories will be refreshed by the thunk
      })
      .addCase(createCategory.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })

      // Update category
      .addCase(updateCategory.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(updateCategory.fulfilled, (state) => {
        state.isLoading = false;
        state.error = null;
        // Categories will be refreshed by the thunk
      })
      .addCase(updateCategory.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })

      // Delete category
      .addCase(deleteCategory.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(deleteCategory.fulfilled, (state) => {
        state.isLoading = false;
        state.error = null;
        // Categories will be refreshed by the thunk
      })
      .addCase(deleteCategory.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });
  },
});

export const { clearError, clearCache } = categoriesSlice.actions;

// Base selectors
export const selectCategories = (state: { categories: CategoriesState }) => state.categories.categories;
export const selectCategoriesLoading = (state: { categories: CategoriesState }) => state.categories.isLoading;
export const selectCategoriesError = (state: { categories: CategoriesState }) => state.categories.error;

// Memoized selectors to prevent unnecessary re-renders
export const selectActiveCategories = createSelector(
  [selectCategories],
  (categories) => {
    // Return categories from database - let Laravel decide what to send
    if (!Array.isArray(categories)) return [];
    return categories.filter(cat => {
      // Ensure consistent boolean comparison to avoid memoization issues
      if (!cat) return false;
      const isActive = cat.isActive ?? true;
      return isActive === true;
    });
  }
);

export const selectAllCategories = createSelector(
  [selectCategories],
  (categories) => {
    // Return all categories from database
    if (!Array.isArray(categories)) return [];
    return categories;
  }
);

export const selectCategoryNames = createSelector(
  [selectActiveCategories],
  (categories) => {
    // Ensure we always return the same reference for the same data
    if (!Array.isArray(categories)) return [];
    return categories.map(cat => {
      // Use the correct property name from the Category interface
      const name = cat?.name || '';
      return typeof name === 'string' ? name : '';
    }).filter(Boolean);
  }
);

// Category count selectors
export const selectCategoriesCount = createSelector(
  [selectAllCategories],
  (categories) => categories.length
);

export const selectActiveCategoriesCount = createSelector(
  [selectActiveCategories],
  (categories) => categories.length
);

export default categoriesSlice.reducer;