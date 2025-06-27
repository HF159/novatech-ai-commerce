import React, { useEffect, useState } from 'react';
import { analyticsData } from '../../data/dummyData';
import { LoadingSpinner, Card } from '../shared';
import { formatPrice } from '../../utils';

const AdminDashboard: React.FC = () => {
  const [stats] = useState(analyticsData);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Simulate loading
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);
    return () => clearTimeout(timer);
  }, []);

  const formatPercentage = (value: number) => {
    const sign = value >= 0 ? '+' : '';
    return `${sign}${value.toFixed(1)}%`;
  };

  if (isLoading) {
    return (
      <div className="space-y-8">
        {/* Premium Loading skeleton */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <Card key={i} variant="glass" padding="lg" className="animate-pulse">
              <div className="flex items-center space-x-4">
                <div className="w-16 h-16 bg-white/20 rounded-2xl"></div>
                <div className="flex-1 space-y-3">
                  <div className="h-4 bg-white/20 rounded w-3/4"></div>
                  <div className="h-8 bg-white/20 rounded w-1/2"></div>
                </div>
              </div>
            </Card>
          ))}
        </div>
        <div className="flex justify-center">
          <LoadingSpinner message="Loading dashboard analytics..." />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Compact Welcome Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl p-6 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold mb-1">Welcome back, Admin! 👋</h1>
            <p className="text-blue-100">Here's your store overview for {new Date().toLocaleDateString()}</p>
          </div>
          <div className="hidden md:block">
            <div className="bg-white/20 rounded-lg p-3">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Revenue Card */}
        <div className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up">
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-gradient-to-br from-accent-electric to-accent-purple rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <div className={`status-${stats.revenue.change >= 0 ? 'success' : 'error'} px-2 py-1 text-xs font-bold rounded-full`}>
              {formatPercentage(stats.revenue.change)}
            </div>
          </div>
          <div className="space-y-1">
            <p className="text-text-muted text-sm font-medium">Total Revenue</p>
            <p className="text-2xl font-bold text-gradient">{formatPrice(stats.revenue.thisMonth)}</p>
            <p className="text-xs text-text-muted">
              vs {formatPrice(stats.revenue.lastMonth)} last month
            </p>
          </div>
        </div>

        {/* Orders Card */}
        <div className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-gradient-to-br from-accent-purple to-accent-pink rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l-1 12H6L5 9z" />
              </svg>
            </div>
            <div className={`status-${stats.orders.change >= 0 ? 'success' : 'error'} px-2 py-1 text-xs font-bold rounded-full`}>
              {formatPercentage(stats.orders.change)}
            </div>
          </div>
          <div className="space-y-1">
            <p className="text-text-muted text-sm font-medium">Total Orders</p>
            <p className="text-2xl font-bold text-text-primary">{stats.orders.thisMonth.toLocaleString()}</p>
            <p className="text-xs text-text-muted">
              vs {stats.orders.lastMonth.toLocaleString()} last month
            </p>
          </div>
        </div>

        {/* Customers Card */}
        <div className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: '0.2s'}}>
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-gradient-to-br from-accent-pink to-accent-orange rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
            <div className={`status-${stats.customers.change >= 0 ? 'success' : 'error'} px-2 py-1 text-xs font-bold rounded-full`}>
              {formatPercentage(stats.customers.change)}
            </div>
          </div>
          <div className="space-y-1">
            <p className="text-text-muted text-sm font-medium">Total Customers</p>
            <p className="text-2xl font-bold text-text-primary">{stats.customers.total.toLocaleString()}</p>
            <p className="text-xs text-text-muted">
              +{stats.customers.new} new this month
            </p>
          </div>
        </div>

        {/* Products Card */}
        <div className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: '0.3s'}}>
          <div className="flex items-center justify-between mb-4">
            <div className="w-12 h-12 bg-gradient-to-br from-accent-orange to-accent-electric rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
            </div>
            <div className={`status-${stats.products.outOfStock > 0 ? 'warning' : 'success'} px-2 py-1 text-xs font-bold rounded-full`}>
              {stats.products.outOfStock > 0 ? `${stats.products.outOfStock} OOS` : 'All Good'}
            </div>
          </div>
          <div className="space-y-1">
            <p className="text-text-muted text-sm font-medium">Total Products</p>
            <p className="text-2xl font-bold text-text-primary">{stats.products.total.toLocaleString()}</p>
            <p className="text-xs text-text-muted">
              {stats.products.lowStock} low stock alerts
            </p>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Sales Chart */}
        <div className="card-modern p-8">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-headline text-text-primary">Sales Overview</h3>
            <div className="flex items-center space-x-2">
              <select className="input-modern text-sm">
                <option>Last 7 days</option>
                <option>Last 30 days</option>
                <option>Last 3 months</option>
              </select>
            </div>
          </div>
          
          {/* Simple Bar Chart */}
          <div className="space-y-4">
            {[
              { day: 'Mon', amount: 12400, percentage: 85 },
              { day: 'Tue', amount: 15600, percentage: 92 },
              { day: 'Wed', amount: 11200, percentage: 78 },
              { day: 'Thu', amount: 18900, percentage: 100 },
              { day: 'Fri', amount: 16800, percentage: 95 },
              { day: 'Sat', amount: 14300, percentage: 88 },
              { day: 'Sun', amount: 13700, percentage: 82 }
            ].map((data, index) => (
              <div key={data.day} className="flex items-center space-x-4 animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
                <div className="w-8 text-sm font-medium text-text-muted">{data.day}</div>
                <div className="flex-1 relative h-8 bg-border-secondary rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-accent-electric to-accent-purple rounded-full transition-all duration-1000 ease-out"
                    style={{ width: `${data.percentage}%` }}
                  ></div>
                </div>
                <div className="w-20 text-sm font-medium text-text-primary text-right">
                  {formatPrice(data.amount)}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Products */}
        <div className="card-modern p-8">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-headline text-text-primary">Top Products</h3>
            <button className="btn-secondary text-xs py-2 px-4">View All</button>
          </div>
          
          <div className="space-y-4">
            {stats.topProducts.map((product, index) => (
              <div key={product.id} className="flex items-center space-x-4 p-4 glass rounded-xl animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
                <div className="flex-shrink-0">
                  <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${
                    index === 0 ? 'from-accent-electric to-accent-purple' :
                    index === 1 ? 'from-accent-purple to-accent-pink' :
                    index === 2 ? 'from-accent-pink to-accent-orange' :
                    'from-accent-orange to-accent-electric'
                  } flex items-center justify-center text-white font-bold text-sm`}>
                    #{index + 1}
                  </div>
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-text-primary truncate">{product.name}</p>
                  <p className="text-xs text-text-muted">{product.sales} sales • {formatPrice(product.revenue)}</p>
                </div>
                <div className="flex-shrink-0">
                  <div className="text-right">
                    <p className="text-sm font-bold text-accent-electric">{product.sales}</p>
                    <p className="text-xs text-text-muted">sold</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Orders */}
      <div className="card-modern p-8">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold text-headline text-text-primary">Recent Orders</h3>
          <button className="btn-primary text-sm py-2 px-4">Manage Orders</button>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border-primary">
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Order ID</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Customer</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Date</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Status</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Total</th>
                <th className="text-left py-3 px-4 text-sm font-medium text-text-muted">Action</th>
              </tr>
            </thead>
            <tbody>
              {stats.recentOrders.slice(0, 5).map((order, index) => (
                <tr key={order.id} className="border-b border-border-secondary hover:bg-bg-glass transition-colors animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
                  <td className="py-4 px-4">
                    <span className="text-sm font-medium text-accent-electric">#{order.id}</span>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-sm text-text-primary">Customer #{order.userId}</span>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-sm text-text-muted">
                      {new Date(order.createdAt).toLocaleDateString()}
                    </span>
                  </td>
                  <td className="py-4 px-4">
                    <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${
                      order.status === 'delivered' ? 'status-success' :
                      order.status === 'processing' ? 'status-info' :
                      order.status === 'shipped' ? 'status-warning' :
                      'status-error'
                    }`}>
                      {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                    </span>
                  </td>
                  <td className="py-4 px-4">
                    <span className="text-sm font-medium text-text-primary">
                      {formatPrice(order.total)}
                    </span>
                  </td>
                  <td className="py-4 px-4">
                    <button className="text-accent-electric hover:text-accent-purple transition-colors text-sm font-medium">
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card-modern p-8">
        <h3 className="text-xl font-bold text-headline text-text-primary mb-6">Quick Actions</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { title: 'Add Product', icon: '➕', color: 'from-accent-electric to-accent-purple' },
            { title: 'View Orders', icon: '📦', color: 'from-accent-purple to-accent-pink' },
            { title: 'Manage Users', icon: '👥', color: 'from-accent-pink to-accent-orange' },
            { title: 'Analytics', icon: '📊', color: 'from-accent-orange to-accent-electric' }
          ].map((action, index) => (
            <button
              key={action.title}
              className="p-6 card-modern hover:scale-105 transition-all duration-300 text-center animate-fade-in-up"
              style={{animationDelay: `${index * 0.1}s`}}
            >
              <div className={`w-12 h-12 mx-auto mb-3 rounded-xl bg-gradient-to-br ${action.color} flex items-center justify-center text-2xl`}>
                {action.icon}
              </div>
              <p className="text-sm font-medium text-text-primary">{action.title}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;