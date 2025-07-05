import React, { useState, useEffect } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { adminService } from '../../services/adminService';

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  products_count: number;
  created_at: string;
  updated_at: string;
}

interface NewCategory {
  name: string;
  description: string;
}

const AdminCategories: React.FC = () => {
  const dispatch = useAppDispatch();
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<Category | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [newCategory, setNewCategory] = useState<NewCategory>({
    name: '',
    description: ''
  });

  // Fetch categories
  const fetchCategories = async () => {
    try {
      const response = await adminService.getAllCategories();
      setCategories(response.data || []);
    } catch (error) {
      console.error('Error fetching categories:', error);
      dispatch(addToast({ 
        type: 'error',
        title: 'Error',
        message: 'Failed to load categories. Please try again.'
      }));
    } finally {
      setIsLoading(false);
    }
  };

  // Add new category
  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCategory.name.trim()) {
      dispatch(addToast({ 
        type: 'error',
        title: 'Validation Error',
        message: 'Category name is required'
      }));
      return;
    }

    setIsSubmitting(true);
    try {
      const categoryData = {
        name: newCategory.name.trim(),
        description: newCategory.description.trim(),
        is_active: true
      };
      
      const response = await adminService.createCategory(categoryData);
      dispatch(addToast({ 
        type: 'success',
        title: 'Category Created',
        message: 'Category has been created successfully'
      }));
      setCategories(prev => [...prev, response.category]);
      setNewCategory({ name: '', description: '' });
      setShowAddModal(false);
    } catch (error: any) {
      console.error('Error creating category:', error);
      dispatch(addToast({ 
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to create category. Please try again.'
      }));
    } finally {
      setIsSubmitting(false);
    }
  };

  // Delete category
  const handleDeleteCategory = async () => {
    if (!selectedCategory) return;

    setIsSubmitting(true);
    try {
      await adminService.deleteCategory(selectedCategory.id);
      dispatch(addToast({ 
        type: 'success',
        title: 'Category Deleted',
        message: 'Category has been deleted successfully'
      }));
      setCategories(prev => prev.filter(cat => cat.id !== selectedCategory.id));
      setShowDeleteModal(false);
      setSelectedCategory(null);
    } catch (error: any) {
      console.error('Error deleting category:', error);
      dispatch(addToast({ 
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to delete category. Please try again.'
      }));
    } finally {
      setIsSubmitting(false);
    }
  };

  // Toggle category status
  const handleToggleStatus = async (category: Category) => {
    try {
      await adminService.updateCategory(category.id, {
        is_active: !category.is_active
      });
      dispatch(addToast({ 
        type: 'success',
        title: 'Category Updated',
        message: `Category ${!category.is_active ? 'activated' : 'deactivated'} successfully`
      }));
      setCategories(prev => 
        prev.map(cat => 
          cat.id === category.id 
            ? { ...cat, is_active: !category.is_active }
            : cat
        )
      );
    } catch (error: any) {
      console.error('Error updating category status:', error);
      dispatch(addToast({ 
        type: 'error',
        title: 'Error',
        message: 'Failed to update category status. Please try again.'
      }));
    }
  };

  useEffect(() => {
    fetchCategories();
  }, []);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <div className="relative">
          <div className="w-16 h-16 border-4 border-[var(--accent-electric)]/30 border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
          <div className="absolute inset-0 w-16 h-16 border-4 border-[var(--accent-purple)]/20 border-b-[var(--accent-purple)] rounded-full animate-spin" style={{animationDirection: 'reverse', animationDuration: '1.5s'}}></div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gradient">Category Management</h2>
          <p className="text-[var(--text-secondary)] mt-1">
            Manage product categories and organize your inventory
          </p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="btn-primary-gradient px-6 py-3 rounded-xl font-semibold transition-all duration-300 hover:scale-105"
        >
          <div className="flex items-center space-x-2">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
            </svg>
            <span>Add Category</span>
          </div>
        </button>
      </div>

      {/* Categories Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {categories.map((category) => (
          <div
            key={category.id}
            className="glass rounded-2xl p-6 border border-white/10 hover:border-[var(--accent-electric)]/50 transition-all duration-300"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-1">
                  {category.name}
                </h3>
                <p className="text-sm text-[var(--text-secondary)] mb-2">
                  {category.description || 'No description'}
                </p>
                <div className="flex items-center space-x-4 text-xs text-[var(--text-secondary)]">
                  <span className="flex items-center space-x-1">
                    <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                    </svg>
                    <span>{category.products_count} products</span>
                  </span>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => handleToggleStatus(category)}
                  className={`p-2 rounded-xl transition-all duration-300 ${
                    category.is_active
                      ? 'bg-green-500/20 text-green-400 hover:bg-green-500/30'
                      : 'bg-gray-500/20 text-gray-400 hover:bg-gray-500/30'
                  }`}
                  title={category.is_active ? 'Deactivate category' : 'Activate category'}
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={category.is_active ? "M5.636 5.636l12.728 12.728m0-12.728L5.636 18.364" : "M5 13l4 4L19 7"} />
                  </svg>
                </button>
                <button
                  onClick={() => {
                    setSelectedCategory(category);
                    setShowDeleteModal(true);
                  }}
                  className="p-2 rounded-xl bg-red-500/20 text-red-400 hover:bg-red-500/30 transition-all duration-300"
                  title="Delete category"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            </div>
            
            <div className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
              category.is_active
                ? 'bg-green-500/20 text-green-400'
                : 'bg-gray-500/20 text-gray-400'
            }`}>
              {category.is_active ? 'Active' : 'Inactive'}
            </div>
          </div>
        ))}

        {categories.length === 0 && (
          <div className="col-span-full text-center py-12">
            <svg className="w-12 h-12 text-[var(--text-secondary)] mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
            </svg>
            <p className="text-[var(--text-secondary)]">No categories found</p>
          </div>
        )}
      </div>

      {/* Add Category Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="glass rounded-2xl p-8 w-full max-w-md border border-white/20">
            <h3 className="text-xl font-semibold text-[var(--text-primary)] mb-6">Add New Category</h3>
            
            <form onSubmit={handleAddCategory} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                  Category Name *
                </label>
                <input
                  type="text"
                  value={newCategory.name}
                  onChange={(e) => setNewCategory(prev => ({ ...prev, name: e.target.value }))}
                  className="w-full px-4 py-3 glass rounded-xl border border-white/20 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300"
                  placeholder="Enter category name"
                  required
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                  Description
                </label>
                <textarea
                  value={newCategory.description}
                  onChange={(e) => setNewCategory(prev => ({ ...prev, description: e.target.value }))}
                  className="w-full px-4 py-3 glass rounded-xl border border-white/20 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300 resize-none"
                  placeholder="Enter category description"
                  rows={3}
                />
              </div>
              
              <div className="flex items-center space-x-3 pt-4">
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="flex-1 btn-primary-gradient py-3 rounded-xl font-semibold transition-all duration-300 hover:scale-105 disabled:opacity-50 disabled:hover:scale-100"
                >
                  {isSubmitting ? 'Creating...' : 'Create Category'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowAddModal(false);
                    setNewCategory({ name: '', description: '' });
                  }}
                  className="flex-1 px-6 py-3 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-all duration-300"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {showDeleteModal && selectedCategory && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="glass rounded-2xl p-8 w-full max-w-md border border-white/20">
            <h3 className="text-xl font-semibold text-[var(--text-primary)] mb-4">Delete Category</h3>
            <p className="text-[var(--text-secondary)] mb-6">
              Are you sure you want to delete the category <strong className="text-[var(--text-primary)]">"{selectedCategory.name}"</strong>? 
              {selectedCategory.products_count > 0 && (
                <span className="text-red-400 block mt-2">
                  Warning: This category has {selectedCategory.products_count} product(s). Deleting it may affect those products.
                </span>
              )}
            </p>
            
            <div className="flex items-center space-x-3">
              <button
                onClick={handleDeleteCategory}
                disabled={isSubmitting}
                className="flex-1 bg-red-500 hover:bg-red-600 text-white py-3 rounded-xl font-semibold transition-all duration-300 hover:scale-105 disabled:opacity-50 disabled:hover:scale-100"
              >
                {isSubmitting ? 'Deleting...' : 'Delete'}
              </button>
              <button
                onClick={() => {
                  setShowDeleteModal(false);
                  setSelectedCategory(null);
                }}
                className="flex-1 px-6 py-3 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-all duration-300"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminCategories;