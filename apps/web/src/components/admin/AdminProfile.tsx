import React, { useState } from 'react';
import { Card, Button, Input } from '../shared';
import { useAppDispatch, useAppSelector } from '../../store';
import { addToast } from '../../store/slices/uiSlice';

interface ProfileSettings {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  role: string;
  avatar: string;
}

interface SecuritySettings {
  currentPassword: string;
  newPassword: string;
  confirmPassword: string;
  twoFactorEnabled: boolean;
}

interface NotificationSettings {
  emailNotifications: boolean;
  orderAlerts: boolean;
  inventoryAlerts: boolean;
  customerAlerts: boolean;
  systemUpdates: boolean;
  marketingEmails: boolean;
}

interface SystemPreferences {
  theme: 'light' | 'dark' | 'auto';
  timezone: string;
  dateFormat: string;
  currency: string;
  language: string;
  autoSave: boolean;
}

const AdminProfile: React.FC = () => {
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);

  const [activeTab, setActiveTab] = useState('profile');
  const [isLoading, setIsLoading] = useState(false);

  const [profileSettings, setProfileSettings] = useState<ProfileSettings>({
    firstName: user?.firstName || 'John',
    lastName: user?.lastName || 'Admin',
    email: user?.email || 'admin@example.com',
    phone: '+1 (555) 123-4567',
    role: user?.roles?.[0]?.name || 'admin',
    avatar: 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop'
  });

  const [securitySettings, setSecuritySettings] = useState<SecuritySettings>({
    currentPassword: '',
    newPassword: '',
    confirmPassword: '',
    twoFactorEnabled: false
  });

  const [notificationSettings, setNotificationSettings] = useState<NotificationSettings>({
    emailNotifications: true,
    orderAlerts: true,
    inventoryAlerts: true,
    customerAlerts: false,
    systemUpdates: true,
    marketingEmails: false
  });

  const [systemPreferences, setSystemPreferences] = useState<SystemPreferences>({
    theme: 'dark',
    timezone: 'UTC-5 (EST)',
    dateFormat: 'MM/DD/YYYY',
    currency: 'USD',
    language: 'English',
    autoSave: true
  });

  const handleSaveProfile = async () => {
    setIsLoading(true);
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      dispatch(addToast({
        type: 'success',
        title: 'Profile Updated',
        message: 'Your profile settings have been saved successfully.',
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
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      dispatch(addToast({
        type: 'success',
        title: 'Security Updated',
        message: 'Your security settings have been updated successfully.',
      }));
      
      setSecuritySettings({
        currentPassword: '',
        newPassword: '',
        confirmPassword: '',
        twoFactorEnabled: securitySettings.twoFactorEnabled
      });
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update security settings. Please try again.',
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const tabs = [
    { id: 'profile', label: 'Profile', icon: '👤' },
    { id: 'security', label: 'Security', icon: '🔒' },
    { id: 'notifications', label: 'Notifications', icon: '🔔' },
    { id: 'preferences', label: 'Preferences', icon: '⚙️' }
  ];

  return (
    <div className="space-y-8">
      {/* Premium Header */}
      <Card variant="glass" className="animate-fade-in-up">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex items-center space-x-4">
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                Admin Profile
              </h1>
              <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                <span>Account Settings</span>
                <span>•</span>
                <span className="text-green-400">Administrator</span>
                <span>•</span>
                <span>Last login: 2 hours ago</span>
              </div>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            <Button
              variant="secondary"
              icon={
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              }
            >
              Export Data
            </Button>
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
                <span>Profile Information</span>
              </h3>
              
              <div className="space-y-6">
                {/* Avatar Section */}
                <div className="flex items-center space-x-6">
                  <div className="relative">
                    <img
                      src={profileSettings.avatar}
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
                    <p className="text-sm text-[var(--text-secondary)] mb-3">Upload a new avatar for your profile</p>
                    <Button variant="ghost" size="sm">
                      Change Avatar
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
                      value={profileSettings.firstName}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, firstName: e.target.value }))}
                      fullWidth
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Last Name
                    </label>
                    <Input
                      type="text"
                      value={profileSettings.lastName}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, lastName: e.target.value }))}
                      fullWidth
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Email Address
                    </label>
                    <Input
                      type="email"
                      value={profileSettings.email}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, email: e.target.value }))}
                      fullWidth
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Phone Number
                    </label>
                    <Input
                      type="tel"
                      value={profileSettings.phone}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, phone: e.target.value }))}
                      fullWidth
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Role
                    </label>
                    <select
                      value={profileSettings.role}
                      onChange={(e) => setProfileSettings(prev => ({ ...prev, role: e.target.value }))}
                      className="input-modern w-full"
                    >
                      <option value="admin">Administrator</option>
                      <option value="manager">Manager</option>
                      <option value="moderator">Moderator</option>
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
                        Add an extra layer of security to your account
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
                    {isLoading ? 'Saving...' : 'Update Security'}
                  </Button>
                </div>
              </div>
            </Card>
          )}

          {activeTab === 'notifications' && (
            <Card variant="glass" className="animate-fade-in-up">
              <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                <span>🔔</span>
                <span>Notification Settings</span>
              </h3>
              
              <div className="space-y-4">
                {Object.entries(notificationSettings).map(([key, value]) => (
                  <div key={key} className="flex items-center justify-between p-4 glass rounded-xl">
                    <div>
                      <h4 className="font-medium text-[var(--text-primary)] capitalize">
                        {key.replace(/([A-Z])/g, ' $1').trim()}
                      </h4>
                      <p className="text-sm text-[var(--text-secondary)]">
                        {key === 'emailNotifications' && 'Receive email notifications for important updates'}
                        {key === 'orderAlerts' && 'Get notified about new orders and status changes'}
                        {key === 'inventoryAlerts' && 'Alerts for low stock and inventory issues'}
                        {key === 'customerAlerts' && 'Notifications about customer activity'}
                        {key === 'systemUpdates' && 'System maintenance and update notifications'}
                        {key === 'marketingEmails' && 'Marketing and promotional emails'}
                      </p>
                    </div>
                    <label className="relative inline-flex items-center cursor-pointer">
                      <input
                        type="checkbox"
                        checked={value}
                        onChange={(e) => setNotificationSettings(prev => ({ ...prev, [key]: e.target.checked }))}
                        className="sr-only peer"
                      />
                      <div className="w-11 h-6 bg-gray-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[var(--accent-electric)]"></div>
                    </label>
                  </div>
                ))}
              </div>
            </Card>
          )}

          {activeTab === 'preferences' && (
            <Card variant="glass" className="animate-fade-in-up">
              <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                <span>⚙️</span>
                <span>System Preferences</span>
              </h3>
              
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Theme
                    </label>
                    <select
                      value={systemPreferences.theme}
                      onChange={(e) => setSystemPreferences(prev => ({ ...prev, theme: e.target.value as any }))}
                      className="input-modern w-full"
                    >
                      <option value="light">Light</option>
                      <option value="dark">Dark</option>
                      <option value="auto">Auto</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Timezone
                    </label>
                    <select
                      value={systemPreferences.timezone}
                      onChange={(e) => setSystemPreferences(prev => ({ ...prev, timezone: e.target.value }))}
                      className="input-modern w-full"
                    >
                      <option value="UTC-5 (EST)">UTC-5 (EST)</option>
                      <option value="UTC-8 (PST)">UTC-8 (PST)</option>
                      <option value="UTC+0 (GMT)">UTC+0 (GMT)</option>
                      <option value="UTC+1 (CET)">UTC+1 (CET)</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Date Format
                    </label>
                    <select
                      value={systemPreferences.dateFormat}
                      onChange={(e) => setSystemPreferences(prev => ({ ...prev, dateFormat: e.target.value }))}
                      className="input-modern w-full"
                    >
                      <option value="MM/DD/YYYY">MM/DD/YYYY</option>
                      <option value="DD/MM/YYYY">DD/MM/YYYY</option>
                      <option value="YYYY-MM-DD">YYYY-MM-DD</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Currency
                    </label>
                    <select
                      value={systemPreferences.currency}
                      onChange={(e) => setSystemPreferences(prev => ({ ...prev, currency: e.target.value }))}
                      className="input-modern w-full"
                    >
                      <option value="USD">USD ($)</option>
                      <option value="EUR">EUR (€)</option>
                      <option value="GBP">GBP (£)</option>
                      <option value="CAD">CAD ($)</option>
                    </select>
                  </div>
                </div>

                <div className="flex items-center justify-between p-4 glass rounded-xl">
                  <div>
                    <h4 className="font-medium text-[var(--text-primary)]">Auto-Save</h4>
                    <p className="text-sm text-[var(--text-secondary)]">
                      Automatically save changes as you make them
                    </p>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input
                      type="checkbox"
                      checked={systemPreferences.autoSave}
                      onChange={(e) => setSystemPreferences(prev => ({ ...prev, autoSave: e.target.checked }))}
                      className="sr-only peer"
                    />
                    <div className="w-11 h-6 bg-gray-600 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-[var(--accent-electric)]"></div>
                  </label>
                </div>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default AdminProfile;