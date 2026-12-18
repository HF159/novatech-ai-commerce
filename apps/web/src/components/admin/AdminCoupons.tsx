import React, { useState, useEffect } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { couponService } from '../../services/couponService';

interface Coupon {
  id: number;
  code: string;
  discount_type: 'percentage' | 'fixed';
  discount_amount: number;
  usage_limit: number | null;
  used_count: number;
  expires_at: string | null;
  description: string | null;
  is_active: boolean;
  created_at: string;
}

interface CreateCouponForm {
  code: string;
  discount_type: 'percentage' | 'fixed';
  discount_amount: number;
  usage_limit: number;
  expires_at: string;
  description: string;
}

const AdminCoupons: React.FC = () => {
  const dispatch = useAppDispatch();
  const [coupons, setCoupons] = useState<Coupon[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [creating, setCreating] = useState(false);
  const [deleting, setDeleting] = useState<number | null>(null);
  
  const [formData, setFormData] = useState<CreateCouponForm>({
    code: '',
    discount_type: 'percentage',
    discount_amount: 0,
    usage_limit: 1,
    expires_at: '',
    description: ''
  });

  const fetchCoupons = async () => {
    try {
      const data = await couponService.getAllCoupons();
      // The admin endpoint returns the full coupon record (is_active, created_at, ...)
      setCoupons((data.coupons.data || []) as unknown as Coupon[]);
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to fetch coupons'
      }));
    } finally {
      setLoading(false);
    }
  };

  const handleCreateCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);

    try {
      await couponService.createCoupon(formData);
      dispatch(addToast({
        type: 'success',
        title: 'Success',
        message: 'Coupon created successfully'
      }));
      setShowCreateForm(false);
      setFormData({
        code: '',
        discount_type: 'percentage',
        discount_amount: 0,
        usage_limit: 1,
        expires_at: '',
        description: ''
      });
      fetchCoupons();
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to create coupon'
      }));
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteCoupon = async (id: number) => {
    if (!confirm('Are you sure you want to delete this coupon?')) {
      return;
    }

    setDeleting(id);

    try {
      await couponService.deleteCoupon(id);
      dispatch(addToast({
        type: 'success',
        title: 'Success',
        message: 'Coupon deleted successfully'
      }));
      fetchCoupons();
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to delete coupon'
      }));
    } finally {
      setDeleting(null);
    }
  };

  const handleQuickCreate = async () => {
    setCreating(true);

    try {
      const data = await couponService.quickCreateCoupon({
        discount_amount: 10,
        discount_type: 'percentage',
        expires_in_hours: 24,
        description: 'Quick 10% discount'
      });
      
      dispatch(addToast({
        type: 'success',
        title: 'Success',
        message: `Quick coupon created: ${data.coupon.code}`
      }));
      fetchCoupons();
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to create quick coupon'
      }));
    } finally {
      setCreating(false);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'No expiration';
    return new Date(dateString).toLocaleString();
  };

  const getCouponStatus = (coupon: Coupon) => {
    if (!coupon.is_active) return 'Inactive';
    if (coupon.expires_at && new Date(coupon.expires_at) < new Date()) return 'Expired';
    if (coupon.usage_limit && coupon.used_count >= coupon.usage_limit) return 'Used Up';
    return 'Active';
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Active': return 'bg-gradient-to-r from-green-500/20 to-emerald-600/20 text-green-400 border border-green-500/30';
      case 'Expired': return 'bg-gradient-to-r from-red-500/20 to-red-600/20 text-red-400 border border-red-500/30';
      case 'Used Up': return 'bg-gradient-to-r from-orange-500/20 to-orange-600/20 text-orange-400 border border-orange-500/30';
      case 'Inactive': return 'bg-gradient-to-r from-gray-500/20 to-gray-600/20 text-gray-400 border border-gray-500/30';
      default: return 'bg-gradient-to-r from-gray-500/20 to-gray-600/20 text-gray-400 border border-gray-500/30';
    }
  };

  useEffect(() => {
    fetchCoupons();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="glass p-8 rounded-2xl animate-pulse-glow">
          <div className="flex items-center space-x-4">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[var(--accent-electric)]"></div>
            <div className="text-xl text-gradient font-semibold">Loading coupons...</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Premium Header */}
      <div className="glass p-8 rounded-3xl border border-white/10 backdrop-blur-xl">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-6 lg:space-y-0">
          <div className="flex items-center space-x-4">
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient">Coupon Management</h1>
              <p className="text-[var(--text-secondary)] mt-1">Create, manage and track discount coupons</p>
            </div>
          </div>
          
          <div className="flex flex-col sm:flex-row space-y-3 sm:space-y-0 sm:space-x-4">
            <button
              onClick={handleQuickCreate}
              disabled={creating}
              className="px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-2xl font-semibold hover:scale-105 hover:shadow-lg transition-all duration-300 disabled:opacity-50 disabled:scale-100 flex items-center space-x-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              <span>{creating ? 'Creating...' : 'Quick Create (10% Off)'}</span>
            </button>
            <button
              onClick={() => setShowCreateForm(true)}
              className="px-6 py-3 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white rounded-2xl font-semibold hover:scale-105 hover:shadow-lg transition-all duration-300 flex items-center space-x-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              <span>Create Custom Coupon</span>
            </button>
          </div>
        </div>
      </div>

      {/* Premium Create Coupon Form Modal */}
      {showCreateForm && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="glass p-8 rounded-3xl border border-white/20 backdrop-blur-xl w-full max-w-2xl mx-4 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center space-x-4">
                <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-2xl flex items-center justify-center shadow-lg">
                  <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                  </svg>
                </div>
                <h2 className="text-2xl font-bold text-gradient">Create New Coupon</h2>
              </div>
              <button
                onClick={() => setShowCreateForm(false)}
                className="p-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-red-400 transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <form onSubmit={handleCreateCoupon} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Coupon Code
                  </label>
                  <input
                    type="text"
                    value={formData.code}
                    onChange={(e) => setFormData({...formData, code: e.target.value})}
                    className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300"
                    placeholder="Leave empty for auto-generation"
                  />
                  <p className="text-xs text-[var(--text-secondary)]">Auto-generated if left empty</p>
                </div>

                <div className="space-y-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Discount Type
                  </label>
                  <select
                    value={formData.discount_type}
                    onChange={(e) => setFormData({...formData, discount_type: e.target.value as 'percentage' | 'fixed'})}
                    className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300"
                  >
                    <option value="percentage">Percentage (%)</option>
                    <option value="fixed">Fixed Amount ($)</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Discount Amount
                  </label>
                  <div className="relative">
                    <input
                      type="number"
                      value={formData.discount_amount}
                      onChange={(e) => setFormData({...formData, discount_amount: parseFloat(e.target.value) || 0})}
                      className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300"
                      min="0"
                      step="0.01"
                      required
                      placeholder="10"
                    />
                    <div className="absolute right-3 top-1/2 transform -translate-y-1/2 text-[var(--text-secondary)]">
                      {formData.discount_type === 'percentage' ? '%' : '$'}
                    </div>
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Usage Limit
                  </label>
                  <input
                    type="number"
                    value={formData.usage_limit}
                    onChange={(e) => setFormData({...formData, usage_limit: parseInt(e.target.value) || 1})}
                    className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300"
                    min="1"
                    required
                    placeholder="1"
                  />
                  <p className="text-xs text-[var(--text-secondary)]">How many times this coupon can be used</p>
                </div>

                <div className="space-y-2 md:col-span-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Expiration Date & Time
                  </label>
                  <input
                    type="datetime-local"
                    value={formData.expires_at}
                    onChange={(e) => setFormData({...formData, expires_at: e.target.value})}
                    className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300"
                  />
                  <p className="text-xs text-[var(--text-secondary)]">Leave empty for no expiration</p>
                </div>

                <div className="space-y-2 md:col-span-2">
                  <label className="block text-sm font-semibold text-[var(--text-primary)] mb-2">
                    Description
                  </label>
                  <textarea
                    value={formData.description}
                    onChange={(e) => setFormData({...formData, description: e.target.value})}
                    className="w-full px-4 py-3 glass rounded-2xl border border-white/20 bg-white/10 text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)]/50 transition-all duration-300 resize-none"
                    rows={3}
                    placeholder="Optional description for this coupon..."
                  />
                </div>
              </div>

              <div className="flex flex-col sm:flex-row justify-end space-y-3 sm:space-y-0 sm:space-x-4 pt-6 border-t border-white/10">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="px-6 py-3 glass rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10 transition-all duration-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={creating}
                  className="px-6 py-3 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white rounded-2xl font-semibold hover:scale-105 hover:shadow-lg transition-all duration-300 disabled:opacity-50 disabled:scale-100 flex items-center space-x-2"
                >
                  {creating ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      <span>Creating...</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                      </svg>
                      <span>Create Coupon</span>
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Premium Coupons Table */}
      <div className="glass rounded-3xl border border-white/10 backdrop-blur-xl overflow-hidden">
        {coupons.length === 0 ? (
          <div className="p-16 text-center">
            <div className="w-24 h-24 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-3xl flex items-center justify-center mx-auto mb-6">
              <svg className="w-12 h-12 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-2">No Coupons Yet</h3>
            <p className="text-[var(--text-secondary)] mb-6">Create your first coupon to start offering discounts to customers</p>
            <button
              onClick={() => setShowCreateForm(true)}
              className="px-6 py-3 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white rounded-2xl font-semibold hover:scale-105 hover:shadow-lg transition-all duration-300"
            >
              Create First Coupon
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="px-8 py-6 text-left text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Coupon Details
                  </th>
                  <th className="px-8 py-6 text-left text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Discount
                  </th>
                  <th className="px-8 py-6 text-left text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Usage
                  </th>
                  <th className="px-8 py-6 text-left text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-8 py-6 text-left text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Expires
                  </th>
                  <th className="px-8 py-6 text-right text-sm font-bold text-[var(--text-primary)] uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/10">
                {coupons.map((coupon, index) => {
                  const status = getCouponStatus(coupon);
                  return (
                    <tr 
                      key={coupon.id} 
                      className="hover:bg-white/5 transition-all duration-300 group animate-fade-in-up"
                      style={{ animationDelay: `${index * 0.1}s` }}
                    >
                      <td className="px-8 py-6">
                        <div className="flex items-center space-x-4">
                          <div className="w-12 h-12 bg-gradient-to-br from-yellow-500/20 to-orange-600/20 rounded-2xl flex items-center justify-center">
                            <svg className="w-6 h-6 text-yellow-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
                            </svg>
                          </div>
                          <div>
                            <div className="text-lg font-bold text-[var(--text-primary)] group-hover:text-[var(--accent-electric)] transition-colors duration-300">
                              {coupon.code}
                            </div>
                            {coupon.description && (
                              <div className="text-sm text-[var(--text-secondary)] mt-1 max-w-xs truncate">
                                {coupon.description}
                              </div>
                            )}
                          </div>
                        </div>
                      </td>
                      <td className="px-8 py-6">
                        <div className="flex items-center space-x-2">
                          <div className={`px-3 py-1 rounded-xl text-sm font-semibold ${
                            coupon.discount_type === 'percentage' 
                              ? 'bg-gradient-to-r from-green-500/20 to-emerald-600/20 text-green-400' 
                              : 'bg-gradient-to-r from-blue-500/20 to-indigo-600/20 text-blue-400'
                          }`}>
                            {coupon.discount_type === 'percentage' 
                              ? `${coupon.discount_amount}%` 
                              : `$${coupon.discount_amount}`}
                          </div>
                        </div>
                      </td>
                      <td className="px-8 py-6">
                        <div className="flex items-center space-x-3">
                          <div className="text-[var(--text-primary)] font-semibold">
                            {coupon.used_count} / {coupon.usage_limit || '∞'}
                          </div>
                          {coupon.usage_limit && (
                            <div className="w-20 bg-white/10 rounded-full h-2">
                              <div 
                                className="bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] h-2 rounded-full transition-all duration-500"
                                style={{ width: `${Math.min((coupon.used_count / coupon.usage_limit) * 100, 100)}%` }}
                              ></div>
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="px-8 py-6">
                        <span className={`px-4 py-2 text-sm font-semibold rounded-2xl ${getStatusColor(status)}`}>
                          {status}
                        </span>
                      </td>
                      <td className="px-8 py-6">
                        <div className="text-[var(--text-primary)] font-medium">
                          {formatDate(coupon.expires_at)}
                        </div>
                      </td>
                      <td className="px-8 py-6 text-right">
                        <button
                          onClick={() => handleDeleteCoupon(coupon.id)}
                          disabled={deleting === coupon.id}
                          className="p-3 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-red-400 hover:border-red-500/30 hover:bg-red-500/10 transition-all duration-300 disabled:opacity-50 group"
                        >
                          {deleting === coupon.id ? (
                            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-red-400"></div>
                          ) : (
                            <svg className="w-5 h-5 group-hover:scale-110 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                            </svg>
                          )}
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default AdminCoupons;