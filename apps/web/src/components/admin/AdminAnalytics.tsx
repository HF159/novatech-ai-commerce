import React, { useState, useMemo } from 'react';
import { Card, Button } from '../shared';
// Note: This component needs to be updated to fetch orders from the Laravel backend
import { formatPrice } from '../../utils';
import type { Order } from '../../types';

const AdminAnalytics: React.FC = () => {
  const [timeRange, setTimeRange] = useState('7d');

  // Calculate analytics data
  const analyticsData = useMemo(() => {
    const now = new Date();
    const daysMap = { '7d': 7, '30d': 30, '90d': 90, '1y': 365 };
    const days = daysMap[timeRange as keyof typeof daysMap];
    const startDate = new Date(now.getTime() - days * 24 * 60 * 60 * 1000);

    const filteredOrders: Order[] = []; // TODO: Fetch from Laravel backend
    
    const totalRevenue = filteredOrders.reduce((sum: number, order: Order) => sum + order.total, 0);
    const totalOrders = filteredOrders.length;
    const avgOrderValue = totalOrders > 0 ? totalRevenue / totalOrders : 0;
    const uniqueCustomers = new Set(filteredOrders.map((order: Order) => order.userId)).size;

    // Revenue by day
    const revenueByDay: Array<{ date: string; revenue: number; orders: number }> = [];
    for (let i = 0; i < days; i++) {
      const date = new Date(startDate.getTime() + i * 24 * 60 * 60 * 1000);
      const dayOrders = filteredOrders.filter((order: Order) => {
        const orderDate = new Date(order.createdAt);
        return orderDate.toDateString() === date.toDateString();
      });
      const dayRevenue = dayOrders.reduce((sum: number, order: Order) => sum + order.total, 0);
      revenueByDay.push({
        date: date.toLocaleDateString(),
        revenue: dayRevenue,
        orders: dayOrders.length
      });
    }

    // Top products
    const productSales: Record<string, { quantity: number; revenue: number; name: string }> = {};
    filteredOrders.forEach((order: Order) => {
      order.items.forEach((item) => {
        const productId = item.productId || `item-${Math.random()}`;
        if (!productSales[productId]) {
          productSales[productId] = { quantity: 0, revenue: 0, name: item.productName || 'Unknown Product' };
        }
        productSales[productId].quantity += item.quantity;
        productSales[productId].revenue += item.total || (item.price * item.quantity);
      });
    });

    const topProducts = Object.entries(productSales)
      .map(([id, data]: [string, { quantity: number; revenue: number; name: string }]) => ({ id, ...data }))
      .sort((a, b) => b.revenue - a.revenue)
      .slice(0, 5);

    // Customer segments
    const customerOrders: Record<string, { orders: number; revenue: number }> = {};
    filteredOrders.forEach(order => {
      if (!customerOrders[order.userId]) {
        customerOrders[order.userId] = { orders: 0, revenue: 0 };
      }
      customerOrders[order.userId].orders++;
      customerOrders[order.userId].revenue += order.total;
    });

    const segments = {
      vip: Object.values(customerOrders).filter((c: any) => c.revenue > 1000).length,
      premium: Object.values(customerOrders).filter((c: any) => c.revenue > 500 && c.revenue <= 1000).length,
      regular: Object.values(customerOrders).filter((c: any) => c.revenue > 0 && c.revenue <= 500).length,
    };

    return {
      totalRevenue,
      totalOrders,
      avgOrderValue,
      uniqueCustomers,
      revenueByDay,
      topProducts,
      segments,
      growthRate: 12.5, // Mock growth rate
      conversionRate: 3.2, // Mock conversion rate
    };
  }, [timeRange]);

  const SimpleChart = ({ data, height = 200, color = 'var(--accent-electric)' }: { 
    data: any[], 
    height?: number, 
    color?: string 
  }) => {
    if (!data || data.length === 0) return null;

    const maxValue = Math.max(...data.map((d: any) => d.value || d.revenue || d.orders));
    
    return (
      <div className="flex items-end justify-between space-x-1" style={{ height }}>
        {data.map((item: any, index: number) => {
          const value = item.value || item.revenue || item.orders;
          const heightPercent = maxValue > 0 ? (value / maxValue) * 100 : 0;
          
          return (
            <div key={index} className="flex-1 flex flex-col items-center group">
              <div className="text-xs text-[var(--text-secondary)] mb-2 opacity-0 group-hover:opacity-100 transition-opacity">
                {formatPrice ? formatPrice(value) : value}
              </div>
              <div 
                className="w-full rounded-t-lg transition-all duration-500 hover:opacity-80"
                style={{ 
                  height: `${heightPercent}%`,
                  background: `linear-gradient(to top, ${color}, ${color}80)`,
                  minHeight: value > 0 ? '4px' : '0px'
                }}
              />
              <div className="text-xs text-[var(--text-secondary)] mt-2 text-center">
                {item.label || item.date?.split('/').slice(0, 2).join('/')}
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className="space-y-8">
      {/* Premium Header */}
      <Card variant="glass" className="animate-fade-in-up">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex items-center space-x-4">
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                Analytics & Insights
              </h1>
              <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                <span>Real-time data</span>
                <span>•</span>
                <span className="text-green-400">Live updates</span>
                <span>•</span>
                <span>{analyticsData.totalOrders} orders analyzed</span>
              </div>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            {/* Time Range Selector */}
            <div className="flex items-center glass rounded-xl p-1 border border-white/20">
              {[
                { label: '7D', value: '7d' },
                { label: '30D', value: '30d' },
                { label: '90D', value: '90d' },
                { label: '1Y', value: '1y' }
              ].map((option) => (
                <button
                  key={option.value}
                  onClick={() => setTimeRange(option.value)}
                  className={`px-3 py-2 rounded-lg text-sm font-medium transition-all duration-300 ${
                    timeRange === option.value
                      ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                      : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                  }`}
                >
                  {option.label}
                </button>
              ))}
            </div>
            
            <Button
              variant="primary"
              icon={
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              }
            >
              Export Report
            </Button>
          </div>
        </div>
      </Card>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Total Revenue</p>
              <p className="text-2xl font-bold text-[var(--accent-electric)] mt-1">{formatPrice(analyticsData.totalRevenue)}</p>
              <div className="flex items-center mt-2">
                <svg className="w-4 h-4 text-green-400 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                </svg>
                <span className="text-sm text-green-400 font-medium">+{analyticsData.growthRate}%</span>
                <span className="text-sm text-[var(--text-secondary)] ml-1">vs last period</span>
              </div>
            </div>
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Total Orders</p>
              <p className="text-2xl font-bold text-[var(--text-primary)] mt-1">{analyticsData.totalOrders}</p>
              <div className="flex items-center mt-2">
                <svg className="w-4 h-4 text-blue-400 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                </svg>
                <span className="text-sm text-blue-400 font-medium">+8.2%</span>
                <span className="text-sm text-[var(--text-secondary)] ml-1">vs last period</span>
              </div>
            </div>
            <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.2s'}}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Avg Order Value</p>
              <p className="text-2xl font-bold text-[var(--text-primary)] mt-1">{formatPrice(analyticsData.avgOrderValue)}</p>
              <div className="flex items-center mt-2">
                <svg className="w-4 h-4 text-orange-400 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                </svg>
                <span className="text-sm text-orange-400 font-medium">+5.7%</span>
                <span className="text-sm text-[var(--text-secondary)] ml-1">vs last period</span>
              </div>
            </div>
            <div className="w-12 h-12 bg-gradient-to-br from-orange-400 to-red-500 rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.3s'}}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Conversion Rate</p>
              <p className="text-2xl font-bold text-[var(--text-primary)] mt-1">{analyticsData.conversionRate}%</p>
              <div className="flex items-center mt-2">
                <svg className="w-4 h-4 text-green-400 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
                </svg>
                <span className="text-sm text-green-400 font-medium">+0.8%</span>
                <span className="text-sm text-[var(--text-secondary)] ml-1">vs last period</span>
              </div>
            </div>
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
          </div>
        </Card>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Revenue Chart */}
        <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-[var(--text-primary)]">Revenue Trend</h3>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-[var(--accent-electric)] rounded-full"></div>
              <span className="text-sm text-[var(--text-secondary)]">Daily Revenue</span>
            </div>
          </div>
          <SimpleChart 
            data={analyticsData.revenueByDay} 
            height={300}
            color="var(--accent-electric)"
          />
        </Card>

        {/* Top Products */}
        <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.5s'}}>
          <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6">Top Products</h3>
          <div className="space-y-4">
            {analyticsData.topProducts.map((product, index) => (
              <div key={product.id} className="flex items-center justify-between p-4 glass rounded-xl hover:bg-white/10 transition-all">
                <div className="flex items-center space-x-4">
                  <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center text-white text-sm font-bold">
                    {index + 1}
                  </div>
                  <div>
                    <p className="font-medium text-[var(--text-primary)]">{product.name}</p>
                    <p className="text-sm text-[var(--text-secondary)]">{product.quantity} units sold</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="font-bold text-[var(--accent-electric)]">{formatPrice(product.revenue)}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* Customer Segments */}
      <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.6s'}}>
        <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6">Customer Segments</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-6 glass rounded-xl">
            <div className="w-16 h-16 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
              </svg>
            </div>
            <h4 className="text-lg font-bold text-[var(--text-primary)]">VIP Customers</h4>
            <p className="text-3xl font-bold text-yellow-400 mt-2">{analyticsData.segments.vip}</p>
            <p className="text-sm text-[var(--text-secondary)] mt-1">$1000+ spent</p>
          </div>

          <div className="text-center p-6 glass rounded-xl">
            <div className="w-16 h-16 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4M7.835 4.697a3.42 3.42 0 001.946-.806 3.42 3.42 0 014.438 0 3.42 3.42 0 001.946.806 3.42 3.42 0 013.138 3.138 3.42 3.42 0 00.806 1.946 3.42 3.42 0 010 4.438 3.42 3.42 0 00-.806 1.946 3.42 3.42 0 01-3.138 3.138 3.42 3.42 0 00-1.946.806 3.42 3.42 0 01-4.438 0 3.42 3.42 0 00-1.946-.806 3.42 3.42 0 01-3.138-3.138 3.42 3.42 0 00-.806-1.946 3.42 3.42 0 010-4.438 3.42 3.42 0 00.806-1.946 3.42 3.42 0 013.138-3.138z" />
              </svg>
            </div>
            <h4 className="text-lg font-bold text-[var(--text-primary)]">Premium</h4>
            <p className="text-3xl font-bold text-blue-400 mt-2">{analyticsData.segments.premium}</p>
            <p className="text-sm text-[var(--text-secondary)] mt-1">$500-$1000 spent</p>
          </div>

          <div className="text-center p-6 glass rounded-xl">
            <div className="w-16 h-16 bg-gradient-to-br from-green-400 to-emerald-500 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <h4 className="text-lg font-bold text-[var(--text-primary)]">Regular</h4>
            <p className="text-3xl font-bold text-green-400 mt-2">{analyticsData.segments.regular}</p>
            <p className="text-sm text-[var(--text-secondary)] mt-1">$0-$500 spent</p>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default AdminAnalytics;