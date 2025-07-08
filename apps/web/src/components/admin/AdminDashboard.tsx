import React, { useEffect, useState } from 'react';
import { LoadingSpinner, Card } from '../shared';
import { formatPrice } from '../../utils';
import { adminService } from '../../services/adminService';
import type { DashboardStats, Product, Order } from '../../types';

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<{
    revenue: { thisMonth: number; lastMonth: number; change: number; today: number };
    orders: { thisMonth: number; lastMonth: number; change: number };
    customers: { total: number; new: number; change: number };
    products: { total: number; lowStock: number; outOfStock: number };
    recentOrders: Order[];
    topProducts: Product[];
    revenueGraph: Array<{ day: string; date: string; amount: number; percentage: number }>;
    activeUsers: number;
    uptime: number;
  }>({
    revenue: { thisMonth: 0, lastMonth: 0, change: 0, today: 0 },
    orders: { thisMonth: 0, lastMonth: 0, change: 0 },
    customers: { total: 0, new: 0, change: 0 },
    products: { total: 0, lowStock: 0, outOfStock: 0 },
    recentOrders: [],
    topProducts: [],
    revenueGraph: [],
    activeUsers: 0,
    uptime: 99.9
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      setIsLoading(true);
      try {
        const dashboardStats = await adminService.getDashboardStats();
        setStats(dashboardStats);
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const formatPercentage = (value: number) => {
    const sign = value >= 0 ? '+' : '';
    return `${sign}${(Number(value) || 0).toFixed(1)}%`;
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
    <div className="space-y-8">
      {/* Enhanced Welcome Header with Real-time Status */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gradient mb-2">Admin Dashboard 📊</h1>
            <p className="text-[var(--text-secondary)] text-lg">
              Real-time overview • Last updated: {new Date().toLocaleTimeString()}
            </p>
            <div className="flex items-center space-x-4 mt-4">
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-[var(--text-secondary)]">All systems operational</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-blue-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-[var(--text-secondary)]">24 active users</span>
              </div>
            </div>
          </div>
          <div className="hidden lg:block">
            <div className="glass rounded-2xl p-6 border border-white/20">
              <div className="text-center">
                <div className="text-3xl font-bold text-gradient mb-1">{formatPrice(stats.revenue.today)}</div>
                <div className="text-sm text-[var(--text-secondary)]">Today's Revenue</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Enhanced KPI Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {/* Total Sales */}
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up">
          <div className="flex items-center justify-between mb-4">
            <div className="w-14 h-14 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <div className={`px-3 py-1 rounded-full text-xs font-bold ${stats.revenue.change >= 0 ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
              {formatPercentage(stats.revenue.change)}
            </div>
          </div>
          <div className="space-y-2">
            <p className="text-[var(--text-secondary)] text-sm font-medium">Total Sales</p>
            <p className="text-3xl font-bold text-gradient">{formatPrice(stats.revenue.thisMonth)}</p>
            <p className="text-xs text-[var(--text-secondary)]">
              vs {formatPrice(stats.revenue.lastMonth)} last month
            </p>
          </div>
        </div>

        {/* Total Orders */}
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center justify-between mb-4">
            <div className="w-14 h-14 bg-gradient-to-br from-green-500 to-emerald-600 rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l-1 12H6L5 9z" />
              </svg>
            </div>
            <div className={`px-3 py-1 rounded-full text-xs font-bold ${stats.orders.change >= 0 ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
              {formatPercentage(stats.orders.change)}
            </div>
          </div>
          <div className="space-y-2">
            <p className="text-[var(--text-secondary)] text-sm font-medium">Total Orders</p>
            <p className="text-3xl font-bold text-[var(--text-primary)]">{stats.orders.thisMonth.toLocaleString()}</p>
            <p className="text-xs text-[var(--text-secondary)]">
              vs {stats.orders.lastMonth.toLocaleString()} last month
            </p>
          </div>
        </div>

        {/* Total Customers */}
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: '0.2s'}}>
          <div className="flex items-center justify-between mb-4">
            <div className="w-14 h-14 bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
            <div className={`px-3 py-1 rounded-full text-xs font-bold ${stats.customers.change >= 0 ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
              {formatPercentage(stats.customers.change)}
            </div>
          </div>
          <div className="space-y-2">
            <p className="text-[var(--text-secondary)] text-sm font-medium">Total Customers</p>
            <p className="text-3xl font-bold text-[var(--text-primary)]">{stats.customers.total.toLocaleString()}</p>
            <p className="text-xs text-[var(--text-secondary)]">
              +{stats.customers.new} new this month
            </p>
          </div>
        </div>
      </div>

      {/* Secondary KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-[var(--text-primary)]">${((Number(stats.revenue.thisMonth) || 0) / (Number(stats.orders.thisMonth) || 1)).toFixed(0)}</div>
          <div className="text-xs text-[var(--text-secondary)]">Avg. Order Value</div>
        </div>
        <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-[var(--text-primary)]">{stats.products.total}</div>
          <div className="text-xs text-[var(--text-secondary)]">Total Products</div>
        </div>
        <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-[var(--text-primary)]">{stats.activeUsers}</div>
          <div className="text-xs text-[var(--text-secondary)]">Active Users</div>
        </div>
        <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-4 text-center">
          <div className="text-2xl font-bold text-[var(--text-primary)]">{stats.uptime}%</div>
          <div className="text-xs text-[var(--text-secondary)]">Uptime</div>
        </div>
      </div>


      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Revenue Graph */}
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-[var(--text-primary)]">Revenue Graph</h3>
            <div className="flex items-center space-x-2">
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm text-[var(--text-primary)]">
                <option>Last 7 days</option>
                <option>Last 30 days</option>
                <option>Last 3 months</option>
              </select>
            </div>
          </div>
          
          {/* Enhanced Bar Chart */}
          <div className="space-y-4">
            {(() => {
              // Calculate max amount for percentage calculation
              const maxAmount = Math.max(...stats.revenueGraph.map(d => d.amount), 1);
              return stats.revenueGraph.map((data, index) => {
                const percentage = maxAmount > 0 ? (data.amount / maxAmount) * 100 : 0;
                return (
                  <div key={data.date} className="flex items-center space-x-4 animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
                    <div className="w-10 text-sm font-medium text-[var(--text-secondary)]">{data.day}</div>
                    <div className="flex-1 relative h-8 bg-white/10 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full transition-all duration-1000 ease-out"
                        style={{ width: `${Math.max(percentage, 2)}%` }}
                      ></div>
                    </div>
                    <div className="w-20 text-sm font-medium text-[var(--text-primary)] text-right">
                      {formatPrice(data.amount)}
                    </div>
                  </div>
                );
              });
            })()}
          </div>
        </div>

        {/* Top Products */}
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-[var(--text-primary)]">Top Products</h3>
            <button className="text-sm text-[var(--accent-electric)] hover:text-[var(--accent-purple)] font-medium">
              View All
            </button>
          </div>
          
          <div className="space-y-4">
            {stats.topProducts.length > 0 ? stats.topProducts.map((product, index) => (
              <div key={product.id} className="flex items-center space-x-4 p-4 glass rounded-xl animate-fade-in-up border border-white/10" style={{animationDelay: `${index * 0.1}s`}}>
                <div className="flex-shrink-0">
                  <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${
                    index === 0 ? 'from-[var(--accent-electric)] to-[var(--accent-purple)]' :
                    index === 1 ? 'from-[var(--accent-purple)] to-pink-500' :
                    index === 2 ? 'from-pink-500 to-orange-500' :
                    'from-orange-500 to-[var(--accent-electric)]'
                  } flex items-center justify-center text-white font-bold text-sm shadow-lg`}>
                    #{index + 1}
                  </div>
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-[var(--text-primary)] truncate">{product.name}</p>
                  <p className="text-xs text-[var(--text-secondary)]">{product.sales} sales • {formatPrice(product.revenue || 0)}</p>
                </div>
                <div className="flex-shrink-0">
                  <div className="text-right">
                    <p className="text-sm font-bold text-[var(--accent-electric)]">{product.sales}</p>
                    <p className="text-xs text-[var(--text-secondary)]">sold</p>
                  </div>
                </div>
              </div>
            )) : (
              <div className="text-center py-8 text-[var(--text-secondary)]">
                <p>No product sales data available</p>
                <p className="text-xs mt-2">Add some orders to see top products</p>
              </div>
            )}
          </div>
        </div>
      </div>


    </div>
  );
};

export default AdminDashboard;