import React, { useState, useEffect } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { adminService } from '../../services/adminService';

const AdminUsers: React.FC = () => {
  const dispatch = useAppDispatch();
  const [activeTab, setActiveTab] = useState<'users' | 'roles' | 'permissions' | 'audit'>('users');
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [createLoading, setCreateLoading] = useState(false);
  const [newUser, setNewUser] = useState({
    firstName: '',
    lastName: '',
    email: '',
    role: 'admin',
    password: '',
    requirePasswordChange: true
  });

  const [users, setUsers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({
    total: 0,
    totalPages: 0,
    currentPage: 1
  });

  const mockRoles = [
    {
      id: 1,
      name: 'Admin',
      description: 'Full administrative access to all system features',
      permissions: ['all'],
      userCount: users.length,
      color: 'from-[var(--accent-electric)] to-[var(--accent-purple)]'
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

  // Load users on component mount
  useEffect(() => {
    loadUsers();
  }, []);

  const loadUsers = async () => {
    try {
      setLoading(true);
      const response = await adminService.getUsers({ page: 1, limit: 10 });
      
      console.log('🔍 LoadUsers API Response:', response); // Debug log
      console.log('🔍 LoadUsers Raw users data type:', typeof response);
      
      // Handle different response formats from Laravel
      let usersData: any[] = [];
      if (response.users && Array.isArray(response.users)) {
        usersData = response.users;
        console.log('✅ Using response.users array with', usersData.length, 'users');
      } else if (Array.isArray(response)) {
        usersData = response;
        console.log('✅ Using direct response array with', usersData.length, 'users');
      } else {
        console.warn('❌ Unexpected response format:', response);
        usersData = [];
      }
      
      console.log('🔍 Raw users data before transformation:', usersData);
      
      // Transform Laravel response to match component expectations
      const transformedUsers = usersData.map((user: any) => {
        const transformed = {
          id: user.id,
          firstName: user.name?.split(' ')[0] || user.firstName || 'Admin',
          lastName: user.name?.split(' ').slice(1).join(' ') || user.lastName || 'User',
          email: user.email,
          role: user.role || 'admin',
          status: 'active', // Default to active since Laravel doesn't have status field
          lastLogin: user.updated_at || new Date().toISOString(),
          createdAt: user.created_at || new Date().toISOString(),
          twoFactorEnabled: false, // Default to false since Laravel doesn't have this field
          permissions: ['all']
        };
        console.log('🔄 Transforming user:', user, '→', transformed);
        return transformed;
      });
      
      console.log('✅ Final transformed users:', transformedUsers);
      setUsers(transformedUsers);
      setPagination({
        total: response.total || transformedUsers.length,
        totalPages: response.totalPages || 1,
        currentPage: 1
      });
    } catch (error) {
      console.error('Failed to load users:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Load Failed',
        message: 'Failed to load users. Using default data.'
      }));
      
      // Fallback to default users if API fails
      setUsers([
        {
          id: 1,
          firstName: 'Admin',
          lastName: 'User',
          email: 'admin@admin.com',
          role: 'admin',
          status: 'active',
          lastLogin: '2024-01-15T10:30:00Z',
          createdAt: '2023-12-01T09:00:00Z',
          twoFactorEnabled: true,
          permissions: ['all']
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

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

  const handleCreateUser = async () => {
    setCreateLoading(true);
    try {
      // Validate form
      if (!newUser.firstName || !newUser.lastName || !newUser.email || !newUser.password) {
        dispatch(addToast({
          type: 'error',
          title: 'Validation Error',
          message: 'Please fill in all required fields'
        }));
        return;
      }

      // Create user via API
      const response = await adminService.createUser({
        firstName: newUser.firstName,
        lastName: newUser.lastName,
        email: newUser.email,
        role: newUser.role,
        password: newUser.password
      });

      // Wait a moment for database consistency, then reload users list
      console.log('🔄 Waiting 1 second before refreshing users list...');
      await new Promise(resolve => setTimeout(resolve, 1000));
      console.log('🔄 Calling loadUsers() to refresh the list...');
      await loadUsers();
      console.log('✅ loadUsers() completed');

      // Reset form and close modal
      setNewUser({
        firstName: '',
        lastName: '',
        email: '',
        role: 'admin',
        password: '',
        requirePasswordChange: true
      });
      setShowCreateModal(false);

      // Show success message
      dispatch(addToast({
        type: 'success',
        title: 'User Created',
        message: `Admin user ${newUser.firstName} ${newUser.lastName} created successfully!`
      }));
    } catch (error) {
      console.error('Failed to create user:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Creation Failed',
        message: 'Failed to create user. Please try again.'
      }));
    } finally {
      setCreateLoading(false);
    }
  };

  const handleDeleteUser = async (userId: number) => {
    if (confirm('Are you sure you want to delete this user?')) {
      try {
        const deletedUser = users.find(user => user.id === userId);
        
        // Call API to delete user
        await adminService.deleteUser(String(userId));
        
        // Remove user from local state
        setUsers(users.filter(user => user.id !== userId));
        
        dispatch(addToast({
          type: 'success',
          title: 'User Deleted',
          message: `User ${deletedUser?.firstName} ${deletedUser?.lastName} deleted successfully!`
        }));
      } catch (error) {
        console.error('Failed to delete user:', error);
        dispatch(addToast({
          type: 'error',
          title: 'Delete Failed',
          message: 'Failed to delete user. Please try again.'
        }));
      }
    }
  };

  const handleToggleUserStatus = async (userId: number) => {
    try {
      const targetUser = users.find(user => user.id === userId);
      const newStatus = targetUser?.status === 'active' ? 'inactive' : 'active';
      
      // Call API to toggle user status
      await adminService.toggleUserStatus(String(userId), newStatus);
      
      // Update local state
      setUsers(users.map(user => 
        user.id === userId 
        ? { ...user, status: newStatus }
        : user
      ));
      
      dispatch(addToast({
        type: 'success',
        title: 'Status Updated',
        message: `User ${targetUser?.firstName} ${targetUser?.lastName} ${newStatus === 'active' ? 'activated' : 'suspended'} successfully!`
      }));
    } catch (error) {
      console.error('Failed to toggle user status:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Status Update Failed',
        message: 'Failed to update user status. Please try again.'
      }));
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
            { id: 'users', label: 'Admin Users', icon: '👤', count: users.length },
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
                <option>Admin</option>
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
                {users.map((user) => (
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
                      <span className="px-3 py-1 bg-gradient-to-r from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 text-[var(--accent-electric)] rounded-full text-sm font-medium border border-[var(--accent-electric)]/30">
                        Admin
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
                        <button 
                          onClick={() => handleToggleUserStatus(user.id)}
                          className="text-xs text-yellow-400 hover:text-yellow-300 hover:underline"
                        >
                          {user.status === 'active' ? 'Suspend' : 'Activate'}
                        </button>
                        <button 
                          onClick={() => handleDeleteUser(user.id)}
                          className="text-xs text-red-400 hover:text-red-300 hover:underline"
                        >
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
                  <input 
                    type="text" 
                    value={newUser.firstName}
                    onChange={(e) => setNewUser({...newUser, firstName: e.target.value})}
                    className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" 
                    placeholder="Enter first name"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Last Name</label>
                  <input 
                    type="text" 
                    value={newUser.lastName}
                    onChange={(e) => setNewUser({...newUser, lastName: e.target.value})}
                    className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" 
                    placeholder="Enter last name"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Email</label>
                <input 
                  type="email" 
                  value={newUser.email}
                  onChange={(e) => setNewUser({...newUser, email: e.target.value})}
                  className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" 
                  placeholder="Enter email address"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Role</label>
                <select 
                  value={newUser.role}
                  onChange={(e) => setNewUser({...newUser, role: e.target.value})}
                  className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm"
                >
                  <option value="admin">Admin</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">Temporary Password</label>
                <input 
                  type="password" 
                  value={newUser.password}
                  onChange={(e) => setNewUser({...newUser, password: e.target.value})}
                  className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm" 
                  placeholder="Enter temporary password"
                />
              </div>
              <div className="flex items-center space-x-3">
                <input 
                  type="checkbox" 
                  checked={newUser.requirePasswordChange}
                  onChange={(e) => setNewUser({...newUser, requirePasswordChange: e.target.checked})}
                  className="rounded border-white/20" 
                />
                <span className="text-sm text-[var(--text-primary)]">Require password change on first login</span>
              </div>
            </div>
            <div className="flex space-x-3 mt-6">
              <button 
                onClick={handleCreateUser}
                disabled={createLoading}
                className="btn-primary px-4 py-2 flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {createLoading ? 'Creating...' : 'Create User'}
              </button>
              <button 
                onClick={() => {
                  setShowCreateModal(false);
                  setNewUser({
                    firstName: '',
                    lastName: '',
                    email: '',
                    role: 'admin',
                    password: '',
                    requirePasswordChange: true
                  });
                }}
                disabled={createLoading}
                className="btn-secondary px-4 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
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