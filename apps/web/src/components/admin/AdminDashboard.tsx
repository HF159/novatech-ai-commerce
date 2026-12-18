import React, { useEffect, useState } from 'react';
import { adminService } from '../../services/adminService';

interface DashboardStats {
  revenue: {
    thisMonth: number;
    lastMonth: number;
    change: number;
    today: number;
  };
  orders: {
    thisMonth: number;
    lastMonth: number;
    change: number;
  };
  customers: {
    total: number;
    new: number;
    change: number;
  };
  products: {
    total: number;
    lowStock: number;
    outOfStock: number;
  };
  recentOrders: Array<{
    id: number;
    customerName: string;
    total: number;
    status: string;
    createdAt: string;
  }>;
  topProducts: Array<{
    id: number;
    name: string;
    sales: number;
    revenue: number;
  }>;
  revenueGraph: Array<{
    day: string;
    date: string;
    amount: number;
  }>;
  activeUsers: number;
  uptime: number;
}

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await adminService.getDashboardStats();
        setStats(response);
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
        setError('Failed to load dashboard data');
      } finally {
        setIsLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(price);
  };

  const formatPercentage = (value: number) => {
    const sign = value >= 0 ? '+' : '';
    return `${sign}${value.toFixed(1)}%`;
  };

  const getStatusColor = (status: string) => {
    const colors = {
      pending: 'status-warning',
      processing: 'status-info',
      shipped: 'bg-gradient-to-r from-purple-500 to-indigo-600 text-white',
      delivered: 'status-success',
      cancelled: 'status-error',
    };
    return colors[status as keyof typeof colors] || 'bg-gray-500 text-white';
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="glass p-8 rounded-2xl animate-pulse-glow">
          <div className="flex items-center space-x-4">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-400"></div>
            <div className="text-xl text-gradient font-semibold">Loading dashboard...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="glass p-8 rounded-2xl border-red-500/20">
          <div className="text-center">
            <div className="text-xl text-red-400 font-semibold mb-2">⚠️ Error</div>
            <p className="text-gray-300">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="glass p-8 rounded-2xl">
          <p className="text-xl text-gray-300 font-semibold">No data available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-6 space-y-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8 animate-fade-in-up">
          <h1 className="text-4xl font-bold text-gradient mb-2">Admin Dashboard</h1>
          <p className="text-lg text-gray-300">Monitor your e-commerce performance</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {/* Revenue Card */}
          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-1">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-green-500 to-emerald-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Revenue (This Month)</p>
                <p className="text-2xl font-bold text-white mb-1">{formatPrice(stats.revenue.thisMonth)}</p>
                <p className={`text-sm font-semibold ${stats.revenue.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  {formatPercentage(stats.revenue.change)} from last month
                </p>
              </div>
            </div>
          </div>

          {/* Orders Card */}
          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-2">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-blue-500 to-cyan-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Orders (This Month)</p>
                <p className="text-2xl font-bold text-white mb-1">{stats.orders.thisMonth}</p>
                <p className={`text-sm font-semibold ${stats.orders.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  {formatPercentage(stats.orders.change)} from last month
                </p>
              </div>
            </div>
          </div>

          {/* Customers Card */}
          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-3">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Total Customers</p>
                <p className="text-2xl font-bold text-white mb-1">{stats.customers.total}</p>
                <p className="text-sm text-gray-300 font-semibold">{stats.customers.new} new this month</p>
              </div>
            </div>
          </div>

          {/* Products Card */}
          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-4">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-orange-500 to-red-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Total Products</p>
                <p className="text-2xl font-bold text-white mb-1">{stats.products.total}</p>
                <p className="text-sm text-red-400 font-semibold">{stats.products.lowStock} low stock</p>
              </div>
            </div>
          </div>
        </div>

        {/* Charts and Lists */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Revenue Chart */}
          <div className="card-modern p-6 animate-fade-in-left">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold text-gradient">Weekly Revenue</h3>
              <div className="w-2 h-2 bg-gradient-to-r from-blue-400 to-cyan-500 rounded-full animate-pulse-glow"></div>
            </div>
            <div className="space-y-4">
              {stats.revenueGraph.map((day, index) => {
                const maxAmount = Math.max(...stats.revenueGraph.map(d => d.amount));
                const percentage = maxAmount > 0 ? (day.amount / maxAmount) * 100 : 0;
                
                return (
                  <div key={index} className={`flex items-center space-x-4 animate-fade-in-up stagger-${index + 1}`}>
                    <div className="w-10 text-sm text-gray-300 font-medium">{day.day}</div>
                    <div className="flex-1 bg-gray-700 rounded-full h-3 relative overflow-hidden">
                      <div 
                        className="bg-gradient-to-r from-blue-500 to-cyan-500 h-3 rounded-full transition-all duration-1000 ease-out"
                        style={{ width: `${percentage}%` }}
                      ></div>
                    </div>
                    <div className="w-20 text-sm text-white text-right font-medium">
                      {formatPrice(day.amount)}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Recent Orders */}
          <div className="card-modern p-6 animate-fade-in-right">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold text-gradient">Recent Orders</h3>
              <div className="w-2 h-2 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full animate-pulse-glow"></div>
            </div>
            <div className="space-y-4">
              {stats.recentOrders.length > 0 ? (
                stats.recentOrders.map((order, index) => (
                  <div key={order.id} className={`glass-dark p-4 rounded-xl hover-lift animate-fade-in-up stagger-${index + 1}`}>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-semibold text-white">#{order.id}</p>
                        <p className="text-sm text-gray-300">{order.customerName}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-semibold text-white">{formatPrice(order.total)}</p>
                        <span className={`inline-block px-3 py-1 text-xs rounded-full font-medium ${getStatusColor(order.status)}`}>
                          {order.status}
                        </span>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="glass-dark p-6 rounded-xl text-center">
                  <p className="text-gray-400">No recent orders</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Top Products */}
        <div className="card-modern p-6 animate-fade-in-up">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-semibold text-gradient">Top Selling Products</h3>
            <div className="w-2 h-2 bg-gradient-to-r from-purple-400 to-pink-500 rounded-full animate-pulse-glow"></div>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="border-b border-gray-700">
                  <th className="text-left py-3 text-sm font-medium text-gray-400">Product</th>
                  <th className="text-right py-3 text-sm font-medium text-gray-400">Sales</th>
                  <th className="text-right py-3 text-sm font-medium text-gray-400">Revenue</th>
                </tr>
              </thead>
              <tbody>
                {stats.topProducts.length > 0 ? (
                  stats.topProducts.map((product, index) => (
                    <tr key={product.id} className={`border-b border-gray-700 last:border-b-0 hover-lift animate-fade-in-up stagger-${index + 1}`}>
                      <td className="py-4 text-white font-medium">{product.name}</td>
                      <td className="py-4 text-right text-gray-300">{product.sales}</td>
                      <td className="py-4 text-right font-semibold text-white">
                        {formatPrice(product.revenue)}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={3} className="py-8 text-center text-gray-400">
                      No sales data available
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Additional Stats Row */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <div className="card-modern p-6 hover-lift animate-fade-in-up">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-cyan-500 to-blue-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Active Users</p>
                <p className="text-2xl font-bold text-white">{stats.activeUsers}</p>
                <p className="text-sm text-gray-300">Today</p>
              </div>
            </div>
          </div>

          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-1">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-emerald-500 to-teal-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">System Uptime</p>
                <p className="text-2xl font-bold text-white">{stats.uptime}%</p>
                <p className="text-sm text-green-400">Excellent</p>
              </div>
            </div>
          </div>

          <div className="card-modern p-6 hover-lift animate-fade-in-up stagger-2">
            <div className="flex items-center">
              <div className="p-3 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-400 mb-1">Today's Revenue</p>
                <p className="text-2xl font-bold text-white">{formatPrice(stats.revenue.today)}</p>
                <p className="text-sm text-gray-300">Live</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;