import React, { useState } from 'react';
import { formatPrice } from '../../utils';

const AdminPayments: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'transactions' | 'settings' | 'reports'>('transactions');

  const mockTransactions = [
    { id: 'TXN001', orderId: 'ORD001', customer: 'John Doe', amount: 299.99, method: 'Credit Card', status: 'completed', date: '2024-01-15T10:30:00Z' },
    { id: 'TXN002', orderId: 'ORD002', customer: 'Jane Smith', amount: 199.99, method: 'PayPal', status: 'pending', date: '2024-01-15T09:15:00Z' },
    { id: 'TXN003', orderId: 'ORD003', customer: 'Mike Johnson', amount: 499.99, method: 'Apple Pay', status: 'failed', date: '2024-01-15T08:45:00Z' },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <h1 className="text-3xl font-bold text-gradient mb-2">Payment Management 💳</h1>
        <p className="text-[var(--text-secondary)]">Monitor transactions, manage refunds, and configure payment settings</p>
      </div>

      {/* Tab Navigation */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-2">
        <div className="flex space-x-2">
          {[
            { id: 'transactions', label: 'Transactions', icon: '💳' },
            { id: 'settings', label: 'Payment Settings', icon: '⚙️' },
            { id: 'reports', label: 'Reports', icon: '📊' }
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

      {/* Content */}
      {activeTab === 'transactions' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">All Transactions</h2>
            <div className="flex items-center space-x-4">
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                <option>All Methods</option>
                <option>Credit Card</option>
                <option>PayPal</option>
                <option>Apple Pay</option>
              </select>
              <select className="glass border border-white/20 rounded-lg px-3 py-2 text-sm">
                <option>All Status</option>
                <option>Completed</option>
                <option>Pending</option>
                <option>Failed</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Transaction ID</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Order</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Customer</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Amount</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Method</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Status</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Date</th>
                  <th className="text-left py-4 px-4 text-sm font-medium text-[var(--text-secondary)]">Actions</th>
                </tr>
              </thead>
              <tbody>
                {mockTransactions.map((transaction) => (
                  <tr key={transaction.id} className="border-b border-white/10 hover:bg-white/5">
                    <td className="py-4 px-4">
                      <span className="text-sm font-medium text-[var(--accent-electric)]">{transaction.id}</span>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm text-[var(--text-primary)]">{transaction.orderId}</span>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm text-[var(--text-primary)]">{transaction.customer}</span>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm font-medium text-[var(--text-primary)]">{formatPrice(transaction.amount)}</span>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm text-[var(--text-primary)]">{transaction.method}</span>
                    </td>
                    <td className="py-4 px-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-bold ${
                        transaction.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                        transaction.status === 'pending' ? 'bg-yellow-500/20 text-yellow-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {transaction.status}
                      </span>
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm text-[var(--text-secondary)]">
                        {new Date(transaction.date).toLocaleDateString()}
                      </span>
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center space-x-2">
                        <button className="text-xs text-[var(--accent-electric)] hover:text-[var(--accent-purple)]">
                          View
                        </button>
                        <button className="text-xs text-red-400 hover:text-red-300">
                          Refund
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

      {activeTab === 'settings' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Payment Gateway Settings</h2>
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-[var(--text-primary)]">Stripe Configuration</h3>
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Publishable Key
                    </label>
                    <input
                      type="text"
                      className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm"
                      placeholder="pk_test_..."
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Secret Key
                    </label>
                    <input
                      type="password"
                      className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm"
                      placeholder="sk_test_..."
                    />
                  </div>
                </div>
              </div>
              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-[var(--text-primary)]">PayPal Configuration</h3>
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Client ID
                    </label>
                    <input
                      type="text"
                      className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm"
                      placeholder="PayPal Client ID"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Client Secret
                    </label>
                    <input
                      type="password"
                      className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm"
                      placeholder="PayPal Client Secret"
                    />
                  </div>
                </div>
              </div>
            </div>
            <div className="pt-6 border-t border-white/10">
              <button className="btn-primary px-6 py-3">
                Save Settings
              </button>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'reports' && (
        <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-8">
          <h2 className="text-xl font-bold text-[var(--text-primary)] mb-6">Payment Reports</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center p-6 glass rounded-xl border border-white/10">
              <div className="text-3xl font-bold text-gradient mb-2">$24,567</div>
              <div className="text-sm text-[var(--text-secondary)]">Total Revenue (This Month)</div>
            </div>
            <div className="text-center p-6 glass rounded-xl border border-white/10">
              <div className="text-3xl font-bold text-[var(--text-primary)] mb-2">1,234</div>
              <div className="text-sm text-[var(--text-secondary)]">Successful Transactions</div>
            </div>
            <div className="text-center p-6 glass rounded-xl border border-white/10">
              <div className="text-3xl font-bold text-red-400 mb-2">23</div>
              <div className="text-sm text-[var(--text-secondary)]">Failed Payments</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminPayments;