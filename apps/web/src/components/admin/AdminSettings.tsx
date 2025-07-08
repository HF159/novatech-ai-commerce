import React, { useState, useEffect } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { adminService } from '../../services/adminService';

const AdminSettings: React.FC = () => {
  const dispatch = useAppDispatch();
  const [activeTab, setActiveTab] = useState<'general' | 'security' | 'appearance' | 'maintenance'>('general');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [settings, setSettings] = useState<any>({
    store_name: '',
    store_description: '',
    store_email: '',
    store_phone: '',
    store_address: '',
    business_hours: '',
    timezone: '',
    currency: '',
    tax_rate: 0,
    shipping_cost: 0,
    maintenance_mode: false,
    maintenance_message: "We're currently performing scheduled maintenance to improve your shopping experience. We'll be back online shortly. Thank you for your patience!",
    maintenance_completion_time: '',
    two_factor_enabled: true,
    password_min_length: 8,
    session_timeout: 30,
    max_login_attempts: 5,
    theme: 'dark',
    logo_url: '',
    primary_color: '#3b82f6',
    secondary_color: '#8b5cf6'
  });

  // Load settings on component mount
  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      setLoading(true);
      const response = await adminService.getSettings();
      setSettings(response);
    } catch (error) {
      console.error('Failed to load settings:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Load Failed',
        message: 'Failed to load settings. Using default values.'
      }));
    } finally {
      setLoading(false);
    }
  };

  const handleSettingChange = (key: string, value: any) => {
    setSettings((prev: any) => ({
      ...prev,
      [key]: value
    }));
  };

  const handleSaveSettings = async () => {
    try {
      setSaving(true);
      await adminService.updateSettings(settings);
      
      dispatch(addToast({
        type: 'success',
        title: 'Settings Saved',
        message: 'Settings have been updated successfully!'
      }));
    } catch (error) {
      console.error('Failed to save settings:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Save Failed',
        message: 'Failed to save settings. Please try again.'
      }));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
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
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gradient mb-2">Site Settings ⚙️</h1>
            <p className="text-[var(--text-secondary)]">Configure system preferences and security settings</p>
          </div>
          <button
            onClick={handleSaveSettings}
            disabled={saving}
            className={`px-6 py-3 rounded-xl font-semibold transition-all duration-300 ${
              saving
                ? 'bg-gray-500 cursor-not-allowed'
                : 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] hover:from-[var(--accent-purple)] hover:to-[var(--accent-pink)] hover:scale-105'
            } text-white shadow-lg`}
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </button>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-2">
        <div className="flex space-x-2">
          {[
            { id: 'general', label: 'General Settings', icon: '🏪' },
            { id: 'security', label: 'Security', icon: '🔒' },
            { id: 'appearance', label: 'Appearance', icon: '🎨' },
            { id: 'maintenance', label: 'Maintenance', icon: '🔧' }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex-1 flex items-center justify-center space-x-2 px-6 py-3 rounded-xl font-medium transition-all duration-300 ${
                activeTab === tab.id
                  ? 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white'
                  : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
              }`}
            >
              <span>{tab.icon}</span>
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* General Settings Tab */}
      {activeTab === 'general' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Store Information</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Store Name</label>
                <input 
                  type="text" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  value={settings.store_name}
                  onChange={(e) => handleSettingChange('store_name', e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Store Email</label>
                <input 
                  type="email" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  value={settings.store_email}
                  onChange={(e) => handleSettingChange('store_email', e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Store Phone</label>
                <input 
                  type="tel" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm"
                  value={settings.store_phone}
                  onChange={(e) => handleSettingChange('store_phone', e.target.value)} 
                  defaultValue="+1 (555) 123-4567"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Currency</label>
                <select className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm">
                  <option value="USD">USD - US Dollar</option>
                  <option value="EUR">EUR - Euro</option>
                  <option value="GBP">GBP - British Pound</option>
                  <option value="CAD">CAD - Canadian Dollar</option>
                </select>
              </div>
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Store Address</label>
                <textarea 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  rows={3}
                  defaultValue="123 Tech Street, Silicon Valley, CA 94025, United States"
                ></textarea>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Business Hours</h2>
            <div className="space-y-4">
              {[
                { day: 'Monday', hours: '9:00 AM - 6:00 PM' },
                { day: 'Tuesday', hours: '9:00 AM - 6:00 PM' },
                { day: 'Wednesday', hours: '9:00 AM - 6:00 PM' },
                { day: 'Thursday', hours: '9:00 AM - 6:00 PM' },
                { day: 'Friday', hours: '9:00 AM - 6:00 PM' },
                { day: 'Saturday', hours: '10:00 AM - 4:00 PM' },
                { day: 'Sunday', hours: 'Closed' }
              ].map((schedule) => (
                <div key={schedule.day} className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                  <span className="font-medium text-[var(--text-primary)]">{schedule.day}</span>
                  <input 
                    type="text" 
                    className="glass border border-white/20 rounded-lg px-3 py-2 text-sm w-48" 
                    defaultValue={schedule.hours}
                  />
                </div>
              ))}
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Operational Settings</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Order Processing Time</label>
                <select className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm">
                  <option>1-2 business days</option>
                  <option>2-3 business days</option>
                  <option>3-5 business days</option>
                  <option>Same day</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Low Stock Threshold</label>
                <input 
                  type="number" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  defaultValue="10"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Tax Rate (%)</label>
                <input 
                  type="number" 
                  step="0.01" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  defaultValue="8.25"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Free Shipping Threshold</label>
                <input 
                  type="number" 
                  className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                  defaultValue="99"
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Security Tab */}
      {activeTab === 'security' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Authentication Settings</h2>
            <div className="space-y-6">
              <div className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                <div>
                  <h3 className="font-semibold text-[var(--text-primary)]">Two-Factor Authentication (2FA)</h3>
                  <p className="text-sm text-[var(--text-secondary)]">Require 2FA for all admin accounts</p>
                </div>
                <button
                  onClick={() => handleSettingChange('two_factor_enabled', !settings.two_factor_enabled)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none ${
                    settings.two_factor_enabled ? 'bg-[var(--accent-electric)]' : 'bg-gray-600'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      settings.two_factor_enabled ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Session Timeout (minutes)</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="30"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Password Expiry (days)</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="90"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Max Login Attempts</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="5"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Account Lockout Duration (minutes)</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="15"
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Password Policy</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Minimum Password Length</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="8"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Password History</label>
                  <input 
                    type="number" 
                    className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                    defaultValue="5"
                    placeholder="Number of previous passwords to remember"
                  />
                </div>
              </div>
              <div className="space-y-3">
                {[
                  'Require uppercase letters',
                  'Require lowercase letters',
                  'Require numbers',
                  'Require special characters',
                  'Prohibit common passwords'
                ].map((requirement) => (
                  <div key={requirement} className="flex items-center space-x-3">
                    <input type="checkbox" defaultChecked className="rounded border-white/20" />
                    <span className="text-sm text-[var(--text-primary)]">{requirement}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">SSL & Security Headers</h2>
            <div className="space-y-4">
              {[
                { name: 'Force HTTPS', description: 'Redirect all HTTP traffic to HTTPS', enabled: true },
                { name: 'HSTS Header', description: 'HTTP Strict Transport Security', enabled: true },
                { name: 'Content Security Policy', description: 'Prevent XSS attacks', enabled: true },
                { name: 'X-Frame-Options', description: 'Prevent clickjacking attacks', enabled: true }
              ].map((security) => (
                <div key={security.name} className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                  <div>
                    <h3 className="font-semibold text-[var(--text-primary)]">{security.name}</h3>
                    <p className="text-sm text-[var(--text-secondary)]">{security.description}</p>
                  </div>
                  <div className={`px-3 py-1 rounded-full text-xs font-bold ${
                    security.enabled ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                  }`}>
                    {security.enabled ? 'Enabled' : 'Disabled'}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Appearance Tab */}
      {activeTab === 'appearance' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Theme Settings</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Primary Color</label>
                <div className="flex items-center space-x-3">
                  <input type="color" defaultValue="#00d4ff" className="w-12 h-12 rounded-lg border border-white/20" />
                  <input type="text" defaultValue="#00d4ff" className="flex-1 glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Secondary Color</label>
                <div className="flex items-center space-x-3">
                  <input type="color" defaultValue="#6b46c1" className="w-12 h-12 rounded-lg border border-white/20" />
                  <input type="text" defaultValue="#6b46c1" className="flex-1 glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Accent Color</label>
                <div className="flex items-center space-x-3">
                  <input type="color" defaultValue="#f59e0b" className="w-12 h-12 rounded-lg border border-white/20" />
                  <input type="text" defaultValue="#f59e0b" className="flex-1 glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
                </div>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Logo & Branding</h2>
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Store Logo</label>
                <div className="flex items-center space-x-4">
                  <div className="w-20 h-20 glass rounded-xl border border-white/20 flex items-center justify-center">
                    <svg className="w-8 h-8 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                  <div className="flex-1">
                    <input type="file" accept="image/*" className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" />
                    <p className="text-xs text-[var(--text-secondary)] mt-2">Recommended: 200x200px, PNG or SVG format</p>
                  </div>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Favicon</label>
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 glass rounded-lg border border-white/20 flex items-center justify-center">
                    <div className="w-4 h-4 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded"></div>
                  </div>
                  <div className="flex-1">
                    <input type="file" accept="image/*" className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" />
                    <p className="text-xs text-[var(--text-secondary)] mt-2">Recommended: 32x32px, ICO or PNG format</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Layout Options</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Products Per Page</label>
                <select className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm">
                  <option value="12">12 products</option>
                  <option value="24">24 products</option>
                  <option value="36">36 products</option>
                  <option value="48">48 products</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Default View</label>
                <select className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm">
                  <option value="grid">Grid View</option>
                  <option value="list">List View</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Maintenance Tab */}
      {activeTab === 'maintenance' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Maintenance Mode</h2>
            <div className="space-y-6">
              <div className="flex items-center justify-between p-6 glass rounded-xl border border-white/10">
                <div>
                  <h3 className="text-lg font-semibold text-[var(--text-primary)]">Enable Maintenance Mode</h3>
                  <p className="text-sm text-[var(--text-secondary)]">
                    {settings.maintenance_mode 
                      ? 'Store is currently in maintenance mode. Only admins can access the site.'
                      : 'Store is live and accessible to all users.'
                    }
                  </p>
                </div>
                <button
                  onClick={() => handleSettingChange('maintenance_mode', !settings.maintenance_mode)}
                  className={`relative inline-flex h-8 w-14 items-center rounded-full transition-colors focus:outline-none ${
                    settings.maintenance_mode ? 'bg-red-500' : 'bg-[var(--accent-electric)]'
                  }`}
                >
                  <span
                    className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${
                      settings.maintenance_mode ? 'translate-x-7' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>

              {settings.maintenance_mode && (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Maintenance Message</label>
                    <textarea 
                      className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" 
                      rows={4}
                      value={settings.maintenance_message}
                      onChange={(e) => handleSettingChange('maintenance_message', e.target.value)}
                    ></textarea>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Estimated Completion Time</label>
                    <input 
                      type="datetime-local" 
                      className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm"
                      value={settings.maintenance_completion_time}
                      onChange={(e) => handleSettingChange('maintenance_completion_time', e.target.value)}
                    />
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">System Cleanup</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-6 glass rounded-xl border border-white/10">
                <h3 className="font-semibold text-[var(--text-primary)] mb-2">Clear Cache</h3>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Clear application cache to improve performance</p>
                <button className="btn-secondary px-4 py-2 text-sm">Clear Cache</button>
              </div>
              <div className="p-6 glass rounded-xl border border-white/10">
                <h3 className="font-semibold text-[var(--text-primary)] mb-2">Clean Logs</h3>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Remove old system logs (older than 30 days)</p>
                <button className="btn-secondary px-4 py-2 text-sm">Clean Logs</button>
              </div>
              <div className="p-6 glass rounded-xl border border-white/10">
                <h3 className="font-semibold text-[var(--text-primary)] mb-2">Optimize Database</h3>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Optimize database tables for better performance</p>
                <button className="btn-secondary px-4 py-2 text-sm">Optimize DB</button>
              </div>
              <div className="p-6 glass rounded-xl border border-white/10">
                <h3 className="font-semibold text-[var(--text-primary)] mb-2">Backup System</h3>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Create a full system backup</p>
                <button className="btn-primary px-4 py-2 text-sm">Create Backup</button>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">System Information</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Server Uptime:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">15 days, 4 hours</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">CPU Usage:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">23%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Memory Usage:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">67%</span>
                </div>
              </div>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Disk Space:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">45GB / 100GB</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Database Size:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">2.3GB</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Cache Size:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">156MB</span>
                </div>
              </div>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">PHP Version:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">8.2.0</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">MySQL Version:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">8.0.35</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-[var(--text-secondary)]">Last Backup:</span>
                  <span className="text-sm text-[var(--text-primary)] font-medium">2 hours ago</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Save Button */}
      <div className="flex justify-end">
        <button className="btn-primary px-8 py-3">
          Save All Settings
        </button>
      </div>
    </div>
  );
};

export default AdminSettings;