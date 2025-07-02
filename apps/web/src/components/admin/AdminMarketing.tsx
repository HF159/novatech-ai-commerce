import React, { useState } from 'react';

const AdminMarketing: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'coupons' | 'banners' | 'emails'>('coupons');

  const mockCoupons = [
    { id: 'SAVE20', code: 'SAVE20', discount: 20, type: 'percentage', uses: 142, limit: 1000, active: true, expires: '2024-03-01' },
    { id: 'WELCOME10', code: 'WELCOME10', discount: 10, type: 'fixed', uses: 89, limit: 500, active: true, expires: '2024-02-15' },
    { id: 'BLACKFRIDAY', code: 'BLACKFRIDAY', discount: 50, type: 'percentage', uses: 256, limit: 200, active: false, expires: '2024-01-30' },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <h1 className="text-3xl font-bold text-gradient mb-2">Marketing Tools 📢</h1>
        <p className="text-[var(--text-secondary)]">Create campaigns, manage coupons, and drive sales growth</p>
      </div>

      {/* Tab Navigation */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-2">
        <div className="flex space-x-2">
          {[
            { id: 'coupons', label: 'Coupons & Discounts', icon: '🎫' },
            { id: 'banners', label: 'Banners & Popups', icon: '🖼️' },
            { id: 'emails', label: 'Email Campaigns', icon: '📧' }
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

      {/* Coupons Tab */}
      {activeTab === 'coupons' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold text-[var(--text-primary)]">Create New Coupon</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Coupon Code</label>
                <input type="text" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" placeholder="SAVE20" />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Discount Type</label>
                <select className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                  <option>Percentage</option>
                  <option>Fixed Amount</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Discount Value</label>
                <input type="number" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" placeholder="20" />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Usage Limit</label>
                <input type="number" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" placeholder="1000" />
              </div>
            </div>
            <div className="mt-4">
              <button className="btn-primary px-6 py-2">Create Coupon</button>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Active Coupons</h2>
            <div className="space-y-4">
              {mockCoupons.map((coupon) => (
                <div key={coupon.id} className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-gradient-to-br from-pink-500 to-red-600 rounded-xl flex items-center justify-center text-white font-bold text-sm">
                      {coupon.discount}{coupon.type === 'percentage' ? '%' : '$'}
                    </div>
                    <div>
                      <div className="font-medium text-[var(--text-primary)]">{coupon.code}</div>
                      <div className="text-sm text-[var(--text-secondary)]">{coupon.uses}/{coupon.limit} uses • Expires {coupon.expires}</div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className={`px-3 py-1 rounded-full text-xs font-bold ${
                      coupon.active ? 'bg-green-500/20 text-green-400' : 'bg-gray-500/20 text-gray-400'
                    }`}>
                      {coupon.active ? 'Active' : 'Inactive'}
                    </div>
                    <button className="text-sm text-[var(--accent-electric)] hover:text-[var(--accent-purple)]">Edit</button>
                    <button className="text-sm text-red-400 hover:text-red-300">Delete</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Banners Tab */}
      {activeTab === 'banners' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Create Banner Campaign</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Banner Title</label>
                  <input type="text" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" placeholder="Black Friday Sale!" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Banner Type</label>
                  <select className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                    <option>Top Banner</option>
                    <option>Popup Modal</option>
                    <option>Side Banner</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Banner Content</label>
                <textarea className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" rows={3} placeholder="Get 50% off on all products..."></textarea>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Background Color</label>
                  <input type="color" className="w-full h-10 glass border border-white/20 rounded-lg" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Text Color</label>
                  <input type="color" className="w-full h-10 glass border border-white/20 rounded-lg" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Button Color</label>
                  <input type="color" className="w-full h-10 glass border border-white/20 rounded-lg" />
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <button className="btn-primary px-6 py-2">Create Banner</button>
                <button className="btn-secondary px-6 py-2">Preview</button>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              { title: 'Welcome Banner', type: 'Top Banner', active: true, views: 12500, clicks: 892 },
              { title: 'Black Friday Popup', type: 'Popup Modal', active: true, views: 8760, clicks: 1205 },
              { title: 'Product Showcase', type: 'Side Banner', active: false, views: 3421, clicks: 234 },
            ].map((banner, index) => (
              <div key={index} className="glass border border-white/20 backdrop-blur-xl rounded-xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="font-semibold text-[var(--text-primary)]">{banner.title}</h3>
                  <div className={`px-2 py-1 rounded-full text-xs font-bold ${
                    banner.active ? 'bg-green-500/20 text-green-400' : 'bg-gray-500/20 text-gray-400'
                  }`}>
                    {banner.active ? 'Active' : 'Inactive'}
                  </div>
                </div>
                <div className="text-sm text-[var(--text-secondary)] mb-4">{banner.type}</div>
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-[var(--text-secondary)]">Views:</span>
                    <span className="text-[var(--text-primary)] font-medium">{banner.views.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-[var(--text-secondary)]">Clicks:</span>
                    <span className="text-[var(--text-primary)] font-medium">{banner.clicks.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-[var(--text-secondary)]">CTR:</span>
                    <span className="text-[var(--accent-electric)] font-medium">{(((Number(banner.clicks) || 0) / (Number(banner.views) || 1)) * 100).toFixed(1)}%</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Email Campaigns Tab */}
      {activeTab === 'emails' && (
        <div className="space-y-6">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Send Newsletter</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Subject Line</label>
                <input type="text" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" placeholder="🔥 Exclusive Deals Just for You!" />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Email Content</label>
                <textarea className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" rows={6} placeholder="Hi {customer_name},

We're excited to share some exclusive deals..."></textarea>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Target Audience</label>
                  <select className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                    <option>All Customers</option>
                    <option>VIP Customers</option>
                    <option>New Subscribers</option>
                    <option>Inactive Users</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Send Time</label>
                  <select className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                    <option>Send Now</option>
                    <option>Schedule for Later</option>
                  </select>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <button className="btn-primary px-6 py-2">Send Campaign</button>
                <button className="btn-secondary px-6 py-2">Save as Draft</button>
                <button className="btn-secondary px-6 py-2">Preview</button>
              </div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Recent Campaigns</h2>
            <div className="space-y-4">
              {[
                { subject: 'Welcome to TechNova!', sent: 1250, opened: 892, clicked: 234, date: '2024-01-15' },
                { subject: 'Black Friday Mega Sale', sent: 5420, opened: 3210, clicked: 1028, date: '2024-01-10' },
                { subject: 'New iPhone 15 Pro in Stock', sent: 2890, opened: 1995, clicked: 567, date: '2024-01-08' },
              ].map((campaign, index) => (
                <div key={index} className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                  <div>
                    <div className="font-medium text-[var(--text-primary)]">{campaign.subject}</div>
                    <div className="text-sm text-[var(--text-secondary)]">Sent on {campaign.date}</div>
                  </div>
                  <div className="flex items-center space-x-6 text-sm">
                    <div className="text-center">
                      <div className="font-medium text-[var(--text-primary)]">{campaign.sent.toLocaleString()}</div>
                      <div className="text-[var(--text-secondary)]">Sent</div>
                    </div>
                    <div className="text-center">
                      <div className="font-medium text-[var(--text-primary)]">{campaign.opened.toLocaleString()}</div>
                      <div className="text-[var(--text-secondary)]">Opened</div>
                    </div>
                    <div className="text-center">
                      <div className="font-medium text-[var(--text-primary)]">{campaign.clicked.toLocaleString()}</div>
                      <div className="text-[var(--text-secondary)]">Clicked</div>
                    </div>
                    <div className="text-center">
                      <div className="font-medium text-[var(--accent-electric)]">{(((Number(campaign.clicked) || 0) / (Number(campaign.sent) || 1)) * 100).toFixed(1)}%</div>
                      <div className="text-[var(--text-secondary)]">CTR</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminMarketing;