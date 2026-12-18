import React, { useState, useEffect } from 'react';
import { Card, Button, Input, LoadingSpinner } from '../shared';
import { useAppDispatch, useAppSelector } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { formatPrice } from '../../utils';
import { authService } from '../../services/authService';

interface ProfileInfo {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  dateOfBirth: string;
  gender: string;
  avatar: string;
}

interface SecuritySettings {
  currentPassword: string;
  newPassword: string;
  confirmPassword: string;
  twoFactorEnabled: boolean;
}

interface NotificationPreferences {
  orderUpdates: boolean;
  promotionalEmails: boolean;
  productRecommendations: boolean;
  securityAlerts: boolean;
  newsletter: boolean;
}

const UserProfile: React.FC = () => {
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);

  const [activeTab, setActiveTab] = useState('profile');
  const [isLoading, setIsLoading] = useState(false);

  const [profileInfo, setProfileInfo] = useState<ProfileInfo>({
    firstName: user?.firstName || 'John',
    lastName: user?.lastName || 'Doe',
    email: user?.email || 'user@example.com',
    phone: user?.phone || '+1 (555) 123-4567',
    dateOfBirth: '1990-01-01',
    gender: 'male',
    avatar: user?.avatar || 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop'
  });

  const [securitySettings, setSecuritySettings] = useState<SecuritySettings>({
    currentPassword: '',
    newPassword: '',
    confirmPassword: '',
    twoFactorEnabled: user?.twoFactorEnabled || false
  });

  const [notificationPreferences, setNotificationPreferences] = useState<NotificationPreferences>({
    orderUpdates: true,
    promotionalEmails: false,
    productRecommendations: true,
    securityAlerts: true,
    newsletter: false
  });

  const [userOrders, setUserOrders] = useState<any[]>([]);
  const [totalSpent, setTotalSpent] = useState(0);
  const [loadingOrders, setLoadingOrders] = useState(false);

  useEffect(() => {
    fetchUserOrders();
  }, []);

  const fetchUserOrders = async () => {
    setLoadingOrders(true);
    try {
      // TODO: Implement getUserOrders in authService when Laravel backend endpoint is ready
      // const orders = await authService.getUserOrders();
      // setUserOrders(orders);
      // setTotalSpent(orders.reduce((sum, order) => sum + (Number(order.total) || 0), 0));
      setUserOrders([]);
      setTotalSpent(0);
    } catch (error) {
      console.error('Failed to fetch user orders:', error);
    } finally {
      setLoadingOrders(false);
    }
  };

  const handleSaveProfile = async () => {
    setIsLoading(true);
    try {
      await authService.updateProfile({
        firstName: profileInfo.firstName,
        lastName: profileInfo.lastName,
        phone: profileInfo.phone,
        dateOfBirth: profileInfo.dateOfBirth,
        gender: profileInfo.gender
      });
      
      dispatch(addToast({
        type: 'success',
        title: 'Profile Updated',
        message: 'Your profile has been updated successfully.',
      }));
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update profile. Please try again.',
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const handleSaveSecurity = async () => {
    if (securitySettings.newPassword !== securitySettings.confirmPassword) {
      dispatch(addToast({
        type: 'error',
        title: 'Password Mismatch',
        message: 'New password and confirmation do not match.',
      }));
      return;
    }

    setIsLoading(true);
    try {
      await authService.changePassword({
        currentPassword: securitySettings.currentPassword,
        newPassword: securitySettings.newPassword
      });
      
      dispatch(addToast({
        type: 'success',
        title: 'Password Updated',
        message: 'Your password has been updated successfully.',
      }));
      
      setSecuritySettings({
        ...securitySettings,
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      });
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update password. Please try again.',
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const handleSaveNotifications = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      dispatch(addToast({
        type: 'success',
        title: 'Notifications Updated',
        message: 'Your notification preferences have been updated successfully.',
      }));
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update notification preferences. Please try again.',
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const tabs = [
    { id: 'profile', label: 'Profile', icon: '👤' },
    { id: 'orders', label: 'Orders', icon: '📦' },
    { id: 'security', label: 'Security', icon: '🔒' },
    { id: 'notifications', label: 'Notifications', icon: '🔔' }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-primary)] py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        {/* Premium Header */}
        <Card variant="glass" className="animate-fade-in-up">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
            <div className="flex items-center space-x-4">
              <div className="w-16 h-16 rounded-2xl overflow-hidden bg-white/10">
                <img
                  src={profileInfo.avatar}
                  alt="Profile"
                  className="w-full h-full object-cover"
                  onError={(e) => {
                    (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=64&h=64&fit=crop';
                  }}
                />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                  My Account
                </h1>
                <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                  <span>Welcome back, {profileInfo.firstName}!</span>
                  <span>•</span>
                  <span className="text-[var(--accent-electric)]">Member since 2023</span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="text-right">
                <p className="text-sm text-[var(--text-secondary)]">Total Spent</p>
                <p className="text-xl font-bold text-[var(--accent-electric)]">{formatPrice(totalSpent)}</p>
              </div>
              <div className="text-right">
                <p className="text-sm text-[var(--text-secondary)]">Orders</p>
                <p className="text-xl font-bold text-[var(--text-primary)]">{userOrders.length}</p>
              </div>
            </div>
          </div>
        </Card>

        {/* Profile Content */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Sidebar Navigation */}
          <Card variant="glass" className="lg:col-span-1 h-fit">
            <div className="space-y-2">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl text-left transition-all duration-300 ${
                    activeTab === tab.id
                      ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                      : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                  }`}
                >
                  <span className="text-lg">{tab.icon}</span>
                  <span className="font-medium">{tab.label}</span>
                </button>
              ))}
            </div>
          </Card>

          {/* Main Content */}
          <div className="lg:col-span-3">
            {activeTab === 'profile' && (
              <Card variant="glass" className="animate-fade-in-up">
                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                  <span>👤</span>
                  <span>Personal Information</span>
                </h3>
                
                <div className="space-y-6">
                  {/* Avatar Section */}
                  <div className="flex items-center space-x-6">
                    <div className="relative">
                      <img
                        src={profileInfo.avatar}
                        alt="Profile"
                        className="w-24 h-24 rounded-2xl object-cover"
                        onError={(e) => {
                          (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=96&h=96&fit=crop';
                        }}
                      />
                      <button className="absolute -bottom-2 -right-2 w-8 h-8 bg-[var(--accent-electric)] rounded-full flex items-center justify-center text-white shadow-lg hover:scale-110 transition-transform">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                        </svg>
                      </button>
                    </div>
                    <div>
                      <h4 className="font-semibold text-[var(--text-primary)]">Profile Picture</h4>
                      <p className="text-sm text-[var(--text-secondary)] mb-3">Update your profile photo</p>
                      <Button variant="ghost" size="sm">
                        Change Photo
                      </Button>
                    </div>
                  </div>

                  {/* Form Fields */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        First Name
                      </label>
                      <Input
                        type="text"
                        value={profileInfo.firstName}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, firstName: e.target.value }))}
                        fullWidth
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        Last Name
                      </label>
                      <Input
                        type="text"
                        value={profileInfo.lastName}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, lastName: e.target.value }))}
                        fullWidth
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        Email Address
                      </label>
                      <Input
                        type="email"
                        value={profileInfo.email}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, email: e.target.value }))}
                        fullWidth
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        Phone Number
                      </label>
                      <Input
                        type="tel"
                        value={profileInfo.phone}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, phone: e.target.value }))}
                        fullWidth
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        Date of Birth
                      </label>
                      <Input
                        type="date"
                        value={profileInfo.dateOfBirth}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, dateOfBirth: e.target.value }))}
                        fullWidth
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                        Gender
                      </label>
                      <select
                        value={profileInfo.gender}
                        onChange={(e) => setProfileInfo(prev => ({ ...prev, gender: e.target.value }))}
                        className="input-modern w-full"
                      >
                        <option value="male">Male</option>
                        <option value="female">Female</option>
                        <option value="other">Other</option>
                      </select>
                    </div>
                  </div>

                  <div className="flex justify-end">
                    <Button
                      variant="primary"
                      onClick={handleSaveProfile}
                      disabled={isLoading}
                      icon={
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                      }
                    >
                      {isLoading ? 'Saving...' : 'Save Changes'}
                    </Button>
                  </div>
                </div>
              </Card>
            )}

            {activeTab === 'orders' && (
              <Card variant="glass" className="animate-fade-in-up">
                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                  <span>📦</span>
                  <span>Order History</span>
                </h3>
                
                <div className="space-y-4">
                  {userOrders.length > 0 ? userOrders.map((order) => (
                    <div key={order.id} className="p-6 glass rounded-xl border border-white/10 hover:bg-white/5 transition-all">
                      <div className="flex items-center justify-between mb-4">
                        <div>
                          <h4 className="font-semibold text-[var(--text-primary)]">Order #{order.id.slice(-8)}</h4>
                          <p className="text-sm text-[var(--text-secondary)]">{new Date(order.createdAt).toLocaleDateString()}</p>
                        </div>
                        <div className="text-right">
                          <p className="font-bold text-[var(--accent-electric)]">{formatPrice(order.total)}</p>
                          <span className={`inline-block px-3 py-1 text-xs font-bold rounded-full mt-1 ${
                            order.status === 'delivered' ? 'bg-green-500 text-white' :
                            order.status === 'processing' ? 'bg-blue-500 text-white' :
                            order.status === 'shipped' ? 'bg-yellow-500 text-white' :
                            order.status === 'pending' ? 'bg-red-500 text-white' : 'bg-gray-500 text-white'
                          }`}>
                            {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                          </span>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        {order.items.slice(0, 3).map((item: any, index: number) => (
                          <div key={index} className="flex items-center space-x-3 text-sm">
                            <span className="w-2 h-2 bg-[var(--accent-electric)] rounded-full"></span>
                            <span className="text-[var(--text-primary)]">{item.productName}</span>
                            <span className="text-[var(--text-secondary)]">× {item.quantity}</span>
                          </div>
                        ))}
                        {order.items.length > 3 && (
                          <p className="text-xs text-[var(--text-secondary)] ml-5">
                            +{order.items.length - 3} more items
                          </p>
                        )}
                      </div>
                    </div>
                  )) : (
                    <div className="text-center py-12">
                      <svg className="w-16 h-16 mx-auto text-[var(--text-secondary)] opacity-50 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                      </svg>
                      <h4 className="text-lg font-semibold text-[var(--text-primary)] mb-2">No Orders Yet</h4>
                      <p className="text-[var(--text-secondary)]">Start shopping to see your orders here!</p>
                    </div>
                  )}
                </div>
              </Card>
            )}

            {activeTab === 'security' && (
              <Card variant="glass" className="animate-fade-in-up">
                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                  <span>🔒</span>
                  <span>Security Settings</span>
                </h3>
                
                <div className="space-y-6">
                  {/* Password Change */}
                  <div className="p-6 glass rounded-xl">
                    <h4 className="font-semibold text-[var(--text-primary)] mb-4">Change Password</h4>
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                          Current Password
                        </label>
                        <Input
                          type="password"
                          value={securitySettings.currentPassword}
                          onChange={(e) => setSecuritySettings(prev => ({ ...prev, currentPassword: e.target.value }))}
                          fullWidth
                        />
                      </div>
                      
                      <div>
                        <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                          New Password
                        </label>
                        <Input
                          type="password"
                          value={securitySettings.newPassword}
                          onChange={(e) => setSecuritySettings(prev => ({ ...prev, newPassword: e.target.value }))}
                          fullWidth
                        />
                      </div>
                      
                      <div>
                        <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                          Confirm New Password
                        </label>
                        <Input
                          type="password"
                          value={securitySettings.confirmPassword}
                          onChange={(e) => setSecuritySettings(prev => ({ ...prev, confirmPassword: e.target.value }))}
                          fullWidth
                        />
                      </div>
                    </div>
                  </div>

                  {/* Two-Factor Authentication */}
                  <div className="p-6 glass rounded-xl">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-semibold text-[var(--text-primary)]">Two-Factor Authentication</h4>
                        <p className="text-sm text-[var(--text-secondary)] mt-1">
                          Secure your account with an extra layer of protection
                        </p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={securitySettings.twoFactorEnabled}
                          onChange={(e) => setSecuritySettings(prev => ({ ...prev, twoFactorEnabled: e.target.checked }))}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-gray-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[var(--accent-electric)]"></div>
                      </label>
                    </div>
                  </div>

                  <div className="flex justify-end">
                    <Button
                      variant="primary"
                      onClick={handleSaveSecurity}
                      disabled={isLoading}
                      icon={
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                      }
                    >
                      {isLoading ? 'Updating...' : 'Update Security'}
                    </Button>
                  </div>
                </div>
              </Card>
            )}

            {activeTab === 'notifications' && (
              <Card variant="glass" className="animate-fade-in-up">
                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                  <span>🔔</span>
                  <span>Notification Preferences</span>
                </h3>
                
                <div className="space-y-4">
                  {Object.entries(notificationPreferences).map(([key, value]) => (
                    <div key={key} className="flex items-center justify-between p-4 glass rounded-xl">
                      <div>
                        <h4 className="font-medium text-[var(--text-primary)] capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}
                        </h4>
                        <p className="text-sm text-[var(--text-secondary)]">
                          {key === 'orderUpdates' && 'Get notified about order status changes'}
                          {key === 'promotionalEmails' && 'Receive special offers and promotions'}
                          {key === 'productRecommendations' && 'Get personalized product suggestions'}
                          {key === 'securityAlerts' && 'Important security notifications'}
                          {key === 'newsletter' && 'Monthly newsletter with latest updates'}
                        </p>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={value}
                          onChange={(e) => setNotificationPreferences(prev => ({ ...prev, [key]: e.target.checked }))}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-gray-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[var(--accent-electric)]"></div>
                      </label>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserProfile;