import React, { useEffect, useState } from 'react';
import { useAppSelector } from '../store';
import { orderService } from '../services/orderService';
import { formatPrice } from '../utils';
import type { Order } from '../types/order';

const OrdersPage: React.FC = () => {
  const { isAuthenticated } = useAppSelector((state) => state.auth);
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchOrders = async () => {
      if (!isAuthenticated) {
        setLoading(false);
        return;
      }

      try {
        const response = await orderService.getOrders();
        setOrders(response.orders);
      } catch (err: any) {
        setError(err.message || 'Failed to fetch orders');
      } finally {
        setLoading(false);
      }
    };

    fetchOrders();
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-3xl font-bold text-[var(--text-primary)] mb-4">Please Sign In</h1>
          <p className="text-[var(--text-secondary)] mb-8">You need to be logged in to view your orders.</p>
          <a href="/login" className="btn-primary-gradient px-8 py-3 rounded-xl font-semibold">
            Sign In
          </a>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] flex items-center justify-center">
        <div className="relative">
          <div className="w-16 h-16 border-4 border-[var(--accent-electric)]/30 border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
          <div className="absolute inset-0 w-16 h-16 border-4 border-[var(--accent-purple)]/20 border-b-[var(--accent-purple)] rounded-full animate-spin" style={{animationDirection: 'reverse', animationDuration: '1.5s'}}></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-3xl font-bold text-red-400 mb-4">Error</h1>
          <p className="text-[var(--text-secondary)] mb-8">{error}</p>
          <button 
            onClick={() => window.location.reload()} 
            className="btn-primary-gradient px-8 py-3 rounded-xl font-semibold"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gradient mb-4">Your Orders</h1>
          <p className="text-[var(--text-secondary)]">Track and manage your orders</p>
        </div>

        {orders.length === 0 ? (
          <div className="text-center py-16">
            <div className="w-24 h-24 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-full flex items-center justify-center mx-auto mb-6">
              <svg className="w-12 h-12 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-4">No Orders Yet</h2>
            <p className="text-[var(--text-secondary)] mb-8">You haven't placed any orders yet. Start shopping to see your orders here.</p>
            <a href="/products" className="btn-primary-gradient px-8 py-3 rounded-xl font-semibold">
              Start Shopping
            </a>
          </div>
        ) : (
          <div className="space-y-6">
            {orders.map((order) => (
              <div key={order.id} className="glass rounded-2xl p-6 border border-white/20 hover:border-[var(--accent-electric)]/30 transition-all duration-300">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 mb-6">
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
                      <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                      </svg>
                    </div>
                    <div>
                      <h3 className="text-xl font-bold text-[var(--text-primary)]">
                        Order #{String(order.id).slice(-8)}
                      </h3>
                      <p className="text-[var(--text-secondary)] text-sm">
                        Placed on {new Date(order.createdAt).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className={`px-4 py-2 rounded-xl text-sm font-bold ${
                      order.status === 'delivered' ? 'bg-green-500/20 text-green-400' :
                      order.status === 'processing' ? 'bg-blue-500/20 text-blue-400' :
                      order.status === 'shipped' ? 'bg-yellow-500/20 text-yellow-400' :
                      order.status === 'pending' ? 'bg-orange-500/20 text-orange-400' :
                      'bg-red-500/20 text-red-400'
                    }`}>
                      {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-[var(--accent-electric)]">
                        {formatPrice(order.total)}
                      </div>
                      <div className="text-[var(--text-secondary)] text-sm">
                        {order.items?.length || 0} item{(order.items?.length || 0) !== 1 ? 's' : ''}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Order Items */}
                <div className="space-y-3">
                  {order.items?.map((item: any, index: number) => (
                    <div key={index} className="flex items-center space-x-4 p-4 bg-white/5 rounded-xl">
                      <div className="w-16 h-16 rounded-lg overflow-hidden bg-white/10 flex-shrink-0">
                        <img
                          src={item.productImage || item.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=64&h=64&fit=crop'}
                          alt={item.productName || item.name}
                          className="w-full h-full object-cover"
                        />
                      </div>
                      <div className="flex-1">
                        <h4 className="font-semibold text-[var(--text-primary)] text-sm">
                          {item.productName || item.name}
                        </h4>
                        <div className="flex items-center space-x-3 mt-1">
                          <span className="text-xs text-[var(--text-secondary)]">
                            Qty: {item.quantity}
                          </span>
                          <span className="text-xs text-[var(--text-secondary)]">
                            {formatPrice(item.price)} each
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="font-bold text-[var(--accent-electric)] text-sm">
                          {formatPrice(item.total || (item.price * item.quantity))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Order Summary */}
                <div className="mt-6 pt-4 border-t border-white/10">
                  <div className="flex justify-between text-sm text-[var(--text-secondary)] mb-2">
                    <span>Subtotal:</span>
                    <span>{formatPrice(order.subtotal || 0)}</span>
                  </div>
                  {(order as any).shippingCost && (
                    <div className="flex justify-between text-sm text-[var(--text-secondary)] mb-2">
                      <span>Shipping:</span>
                      <span>{formatPrice((order as any).shippingCost)}</span>
                    </div>
                  )}
                  {order.tax && (
                    <div className="flex justify-between text-sm text-[var(--text-secondary)] mb-2">
                      <span>Tax:</span>
                      <span>{formatPrice(order.tax)}</span>
                    </div>
                  )}
                  <div className="flex justify-between text-lg font-bold text-[var(--text-primary)] border-t border-white/10 pt-2">
                    <span>Total:</span>
                    <span className="text-[var(--accent-electric)]">{formatPrice(order.total)}</span>
                  </div>
                </div>

                {/* Shipping Address */}
                {order.shippingAddress && (
                  <div className="mt-6 pt-4 border-t border-white/10">
                    <h4 className="font-semibold text-[var(--text-primary)] mb-2 flex items-center space-x-2">
                      <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                      </svg>
                      <span>Shipping Address</span>
                    </h4>
                    <div className="text-sm text-[var(--text-secondary)] space-y-1">
                      <p className="font-medium text-[var(--text-primary)]">
                        {(order.shippingAddress as any).firstName} {(order.shippingAddress as any).lastName}
                      </p>
                      <p>{(order.shippingAddress as any).address}</p>
                      <p>
                        {(order.shippingAddress as any).city}, {(order.shippingAddress as any).state} {(order.shippingAddress as any).zipCode}
                      </p>
                      <p>{(order.shippingAddress as any).country}</p>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default OrdersPage;