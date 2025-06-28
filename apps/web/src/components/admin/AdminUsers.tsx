import React, { useState } from 'react';

const AdminUsers: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'users' | 'roles' | 'permissions' | 'audit'>('users');
  const [showCreateModal, setShowCreateModal] = useState(false);

  const mockUsers = [
    {
      id: 1,
      firstName: 'John',
      lastName: 'Doe',
      email: 'john.doe@technova.com',
      role: 'Super Admin',
      status: 'active',
      lastLogin: '2024-01-15T10:30:00Z',
      createdAt: '2023-12-01T09:00:00Z',
      twoFactorEnabled: true,
      permissions: ['all']
    },
    {
      id: 2,
      firstName: 'Jane',
      lastName: 'Smith',
      email: 'jane.smith@technova.com',
      role: 'Admin',
      status: 'active',
      lastLogin: '2024-01-14T15:45:00Z',
      createdAt: '2023-11-15T14:30:00Z',
      twoFactorEnabled: true,
      permissions: ['products', 'orders', 'customers']
    },
    {
      id: 3,
      firstName: 'Mike',
      lastName: 'Johnson',
      email: 'mike.johnson@technova.com',
      role: 'Manager',
      status: 'suspended',
      lastLogin: '2024-01-10T09:20:00Z',
      createdAt: '2023-10-20T11:15:00Z',
      twoFactorEnabled: false,
      permissions: ['orders', 'customers']
    }
  ];

  const mockRoles = [
    {
      id: 1,
      name: 'Super Admin',
      description: 'Full system access with all permissions',
      permissions: ['all'],
      userCount: 1,
      color: 'from-red-500 to-pink-600'
    },
    {
      id: 2,
      name: 'Admin',
      description: 'Administrative access to most features',
      permissions: ['products', 'orders', 'customers', 'analytics', 'marketing'],
      userCount: 5,
      color: 'from-[var(--accent-electric)] to-[var(--accent-purple)]'
    },
    {
      id: 3,
      name: 'Manager',
      description: 'Limited administrative access',
      permissions: ['orders', 'customers'],
      userCount: 3,
      color: 'from-green-500 to-emerald-600'
    },
    {
      id: 4,
      name: 'Support',
      description: 'Customer support and ticket management',
      permissions: ['customers', 'support'],
      userCount: 8,
      color: 'from-purple-500 to-indigo-600'
    }
  ];

  const allPermissions = [
    { id: 'dashboard', name: 'Dashboard', description: 'View admin dashboard and analytics' },
    { id: 'products', name: 'Product Management', description: 'Create, edit, and delete products' },
    { id: 'orders', name: 'Order Management', description: 'View and manage customer orders' },
    { id: 'customers', name: 'Customer Management', description: 'View and manage customer accounts' },
    { id: 'payments', name: 'Payment Management', description: 'Handle payments and transactions' },
    { id: 'marketing', name: 'Marketing Tools', description: 'Create campaigns and manage promotions' },
    { id: 'reviews', name: 'Review Moderation', description: 'Moderate customer reviews' },
    { id: 'settings', name: 'System Settings', description: 'Configure system preferences' },
    { id: 'analytics', name: 'Analytics & Reports', description: 'View detailed analytics and reports' },
    { id: 'users', name: 'User Management', description: 'Manage admin users and permissions' },
    { id: 'content', name: 'Content Management', description: 'Manage website content and pages' },
    { id: 'support', name: 'Support Management', description: 'Handle customer support tickets' }
  ];

  const mockAuditLogs = [
    {
      id: 1,
      user: 'John Doe',
      action: 'User Created',
      target: 'jane.smith@technova.com',
      timestamp: '2024-01-15T10:30:00Z',
      ipAddress: '192.168.1.100',
      details: 'Created new admin user with Admin role'
    },
    {
      id: 2,
      user: 'Jane Smith',
      action: 'Permission Modified',
      target: 'mike.johnson@technova.com',
      timestamp: '2024-01-14T15:45:00Z',
      ipAddress: '192.168.1.101',
      details: 'Removed marketing permissions'
    },
    {
      id: 3,
      user: 'John Doe',
      action: 'User Suspended',
      target: 'mike.johnson@technova.com',
      timestamp: '2024-01-13T09:20:00Z',
      ipAddress: '192.168.1.100',
      details: 'User suspended for policy violation'
    }
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-500/20 text-green-400';
      case 'suspended':
        return 'bg-red-500/20 text-red-400';
      case 'pending':
        return 'bg-yellow-500/20 text-yellow-400';
      default:
        return 'bg-gray-500/20 text-gray-400';
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gradient mb-2">Admin User Management 👥</h1>
            <p className="text-[var(--text-secondary)]">Manage admin users, roles, and permissions</p>
          </div>
          <button 
            onClick={() => setShowCreateModal(true)}
            className="btn-primary px-6 py-3"
          >
            + Add New User
          </button>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-2">
        <div className="flex space-x-2">
          {[
            { id: 'users', label: 'Admin Users', icon: '👤', count: mockUsers.length },
            { id: 'roles', label: 'Roles', icon: '🎭', count: mockRoles.length },
            { id: 'permissions', label: 'Permissions', icon: '🔐', count: allPermissions.length },
            { id: 'audit', label: 'Audit Logs', icon: '📋', count: mockAuditLogs.length }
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
              <span className="bg-white/20 text-xs px-2 py-1 rounded-full">{tab.count}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Users Tab */}
      {activeTab === 'users' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">Admin Users</h2>
            <div className="flex items-center space-x-4">
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                <option>All Roles</option>
                <option>Super Admin</option>
                <option>Admin</option>
                <option>Manager</option>
                <option>Support</option>
              </select>
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                <option>All Status</option>
                <option>Active</option>
                <option>Suspended</option>
                <option>Pending</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">User</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Role</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Status</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">2FA</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Last Login</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Actions</th>
                </tr>
              </thead>
              <tbody>
                {mockUsers.map((user) => (
                  <tr key={user.id} className="border-b border-white/10 hover:bg-white/5">
                    <td className="py-4 px-4">
                      <div className="flex items-center space-x-3">
                        <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center text-white font-bold text-sm">
                          {user.firstName[0]}{user.lastName[0]}
                        </div>
                        <div>
                          <div className="font-medium text-[var(--text-primary)]">{user.firstName} {user.lastName}</div>
                          <div className="text-sm text-[var(--text-secondary)]">{user.email}</div>
                        </div>
                      </div>
                    </td>
                    <td className="py-4 px-4">
                      <span className="px-3 py-1 bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-purple-400 rounded-full text-sm font-medium">
                        {user.role}
                      </span>
                    </td>
                    <td className="py-4 px-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-bold ${getStatusColor(user.status)}`}>
                        {user.status}
                      </span>
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center space-x-2">
                        <div className={`w-2 h-2 rounded-full ${user.twoFactorEnabled ? 'bg-green-500' : 'bg-red-500'}`}></div>
                        <span className="text-sm text-[var(--text-primary)]">
                          {user.twoFactorEnabled ? 'Enabled' : 'Disabled'}
                        </span>
                      </div>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm text-[var(--text-secondary)]">
                        {new Date(user.lastLogin).toLocaleDateString()}
                      </span>
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center space-x-2">
                        <button className="text-xs text-[var(--accent-electric)] hover:text-[var(--accent-purple)]">
                          Edit
                        </button>
                        <button className="text-xs text-yellow-400 hover:text-yellow-300">
                          {user.status === 'active' ? 'Suspend' : 'Activate'}
                        </button>
                        <button className="text-xs text-red-400 hover:text-red-300">
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Roles Tab */}
      {activeTab === 'roles' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {mockRoles.map((role) => (
              <div key={role.id} className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className={`w-12 h-12 bg-gradient-to-br ${role.color} rounded-xl flex items-center justify-center text-white font-bold text-sm`}>
                    {role.name.split(' ').map(word => word[0]).join('')}
                  </div>
                  <span className="text-sm text-[var(--text-secondary)]">{role.userCount} users</span>
                </div>
                <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-2">{role.name}</h3>
                <p className="text-sm text-[var(--text-secondary)] mb-4">{role.description}</p>
                <div className="space-y-2 mb-4">
                  <div className="text-xs text-[var(--text-secondary)]">Permissions:</div>
                  <div className="flex flex-wrap gap-1">
                    {role.permissions.slice(0, 3).map((permission) => (
                      <span key={permission} className="px-2 py-1 bg-white/10 text-xs rounded text-[var(--text-primary)]">
                        {permission === 'all' ? 'All' : permission}
                      </span>
                    ))}
                    {role.permissions.length > 3 && (
                      <span className="px-2 py-1 bg-white/10 text-xs rounded text-[var(--text-secondary)]">
                        +{role.permissions.length - 3} more
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex space-x-2">
                  <button className="btn-secondary px-3 py-1 text-xs flex-1">Edit</button>
                  <button className="text-xs text-red-400 hover:text-red-300 px-3 py-1">Delete</button>
                </div>
              </div>
            ))}
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
            <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Create New Role</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Role Name</label>
                <input type="text" className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" placeholder="Enter role name" />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Role Color</label>
                <select className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm">
                  <option>Blue Gradient</option>
                  <option>Purple Gradient</option>
                  <option>Green Gradient</option>
                  <option>Red Gradient</option>
                </select>
              </div>
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Description</label>
                <textarea className="w-full glass border border-white/20 rounded-lg px-4 py-3 text-sm" rows={3} placeholder="Describe the role's purpose and responsibilities"></textarea>
              </div>
            </div>
            <div className="mt-6">
              <button className="btn-primary px-6 py-3">Create Role</button>
            </div>
          </div>
        </div>
      )}

      {/* Permissions Tab */}
      {activeTab === 'permissions' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">System Permissions</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {allPermissions.map((permission) => (
              <div key={permission.id} className="p-4 glass rounded-xl border border-white/10">
                <div className="flex items-start justify-between mb-2">
                  <h3 className="font-semibold text-[var(--text-primary)]">{permission.name}</h3>
                  <div className="w-3 h-3 bg-[var(--accent-electric)] rounded-full"></div>
                </div>
                <p className="text-sm text-[var(--text-secondary)]">{permission.description}</p>
                <div className="mt-3 text-xs text-[var(--text-secondary)]">
                  Permission ID: <code className="bg-white/10 px-1 rounded">{permission.id}</code>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Audit Logs Tab */}
      {activeTab === 'audit' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">Audit Logs</h2>
            <div className="flex items-center space-x-4">
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                <option>All Actions</option>
                <option>User Created</option>
                <option>User Modified</option>
                <option>User Suspended</option>
                <option>Permission Modified</option>
              </select>
              <input type="date" className="glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
            </div>
          </div>

          <div className="space-y-4">
            {mockAuditLogs.map((log) => (
              <div key={log.id} className="flex items-center justify-between p-4 glass rounded-xl border border-white/10">
                <div className="flex items-center space-x-4">
                  <div className="w-10 h-10 bg-gradient-to-br from-orange-500 to-red-600 rounded-xl flex items-center justify-center text-white font-bold text-sm">
                    📋
                  </div>
                  <div>
                    <div className="font-medium text-[var(--text-primary)]">{log.action}</div>
                    <div className="text-sm text-[var(--text-secondary)]">
                      by {log.user} • Target: {log.target}
                    </div>
                    <div className="text-xs text-[var(--text-secondary)]">{log.details}</div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-sm text-[var(--text-primary)]">
                    {new Date(log.timestamp).toLocaleDateString()}
                  </div>
                  <div className="text-xs text-[var(--text-secondary)]">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </div>
                  <div className="text-xs text-[var(--text-secondary)]">IP: {log.ipAddress}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Create User Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8 w-full max-w-md mx-4">
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6">Create New Admin User</h3>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">First Name</label>
                  <input type="text" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Last Name</label>
                  <input type="text" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Email</label>
                <input type="email" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Role</label>
                <select className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                  <option>Select Role</option>
                  <option>Admin</option>
                  <option>Manager</option>
                  <option>Support</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Temporary Password</label>
                <input type="password" className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" />
              </div>
              <div className="flex items-center space-x-3">
                <input type="checkbox" defaultChecked className="rounded border-white/20" />
                <span className="text-sm text-[var(--text-primary)]">Require password change on first login</span>
              </div>
            </div>
            <div className="flex space-x-3 mt-6">
              <button className="btn-primary px-4 py-2 flex-1">Create User</button>
              <button 
                onClick={() => setShowCreateModal(false)}
                className="btn-secondary px-4 py-2"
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

export default AdminUsers;