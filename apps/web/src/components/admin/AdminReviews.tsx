import React, { useState } from 'react';

const AdminReviews: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'pending' | 'approved' | 'rejected' | 'analytics'>('pending');

  const mockReviews = [
    {
      id: 1,
      product: 'iPhone 15 Pro',
      productId: 'PROD001',
      customer: 'John Doe',
      customerId: 'CUST001',
      rating: 5,
      title: 'Amazing phone with great camera',
      comment: 'This phone exceeded my expectations. The camera quality is outstanding and the battery life is excellent. Highly recommended!',
      date: '2024-01-15T10:30:00Z',
      status: 'pending',
      helpful: 0,
      verified: true,
      images: ['image1.jpg', 'image2.jpg']
    },
    {
      id: 2,
      product: 'MacBook Pro M3',
      productId: 'PROD002',
      customer: 'Jane Smith',
      customerId: 'CUST002',
      rating: 4,
      title: 'Great performance but expensive',
      comment: 'The performance is incredible and the build quality is top-notch. However, the price is quite steep for what you get.',
      date: '2024-01-14T15:45:00Z',
      status: 'approved',
      helpful: 12,
      verified: true,
      images: []
    },
    {
      id: 3,
      product: 'AirPods Pro',
      productId: 'PROD003',
      customer: 'Mike Johnson',
      customerId: 'CUST003',
      rating: 1,
      title: 'Terrible quality, waste of money',
      comment: 'These are garbage. Sound quality is poor and they stopped working after a week. Complete waste of money.',
      date: '2024-01-13T09:20:00Z',
      status: 'rejected',
      helpful: 2,
      verified: false,
      images: []
    }
  ];

  const renderStars = (rating: number) => {
    return Array.from({ length: 5 }, (_, index) => (
      <svg
        key={index}
        className={`w-4 h-4 ${index < rating ? 'text-yellow-400' : 'text-gray-400'}`}
        fill="currentColor"
        viewBox="0 0 20 20"
      >
        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.518 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
      </svg>
    ));
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved':
        return 'bg-green-500/20 text-green-400';
      case 'rejected':
        return 'bg-red-500/20 text-red-400';
      case 'pending':
        return 'bg-yellow-500/20 text-yellow-400';
      default:
        return 'bg-gray-500/20 text-gray-400';
    }
  };

  const filteredReviews = mockReviews.filter(review => {
    if (activeTab === 'analytics') return true;
    return review.status === activeTab;
  });

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl p-8">
        <h1 className="text-3xl font-bold text-gradient mb-2">Review Management ⭐</h1>
        <p className="text-[var(--text-secondary)]">Moderate customer reviews and maintain quality standards</p>
      </div>

      {/* Tab Navigation */}
      <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-2">
        <div className="flex space-x-2">
          {[
            { id: 'pending', label: 'Pending Reviews', icon: '⏳', count: mockReviews.filter(r => r.status === 'pending').length },
            { id: 'approved', label: 'Approved', icon: '✅', count: mockReviews.filter(r => r.status === 'approved').length },
            { id: 'rejected', label: 'Rejected', icon: '❌', count: mockReviews.filter(r => r.status === 'rejected').length },
            { id: 'analytics', label: 'Analytics', icon: '📊', count: null }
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
              {tab.count !== null && (
                <span className="bg-white/20 text-xs px-2 py-1 rounded-full">{tab.count}</span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Analytics Tab */}
      {activeTab === 'analytics' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-6 text-center">
              <div className="text-3xl font-bold text-gradient mb-2">4.2</div>
              <div className="text-sm text-[var(--text-secondary)]">Average Rating</div>
              <div className="flex justify-center mt-2">
                {renderStars(4)}
              </div>
            </div>
            <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-6 text-center">
              <div className="text-3xl font-bold text-[var(--text-primary)] mb-2">1,247</div>
              <div className="text-sm text-[var(--text-secondary)]">Total Reviews</div>
            </div>
            <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-6 text-center">
              <div className="text-3xl font-bold text-yellow-400 mb-2">87</div>
              <div className="text-sm text-[var(--text-secondary)]">Pending Approval</div>
            </div>
            <div className="glass border border-white/20 backdrop-blur-xl rounded-xl p-6 text-center">
              <div className="text-3xl font-bold text-green-400 mb-2">92%</div>
              <div className="text-sm text-[var(--text-secondary)]">Approval Rate</div>
            </div>
          </div>

          <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6">Rating Distribution</h3>
            <div className="space-y-4">
              {[5, 4, 3, 2, 1].map((stars) => (
                <div key={stars} className="flex items-center space-x-4">
                  <div className="flex items-center space-x-2 w-20">
                    <span className="text-sm text-[var(--text-primary)]">{stars}</span>
                    <svg className="w-4 h-4 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.518 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                    </svg>
                  </div>
                  <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)]" 
                      style={{ width: `${stars === 5 ? 45 : stars === 4 ? 30 : stars === 3 ? 15 : stars === 2 ? 7 : 3}%` }}
                    ></div>
                  </div>
                  <div className="text-sm text-[var(--text-secondary)] w-12 text-right">
                    {stars === 5 ? '45%' : stars === 4 ? '30%' : stars === 3 ? '15%' : stars === 2 ? '7%' : '3%'}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Reviews List */}
      {activeTab !== 'analytics' && (
        <div className="space-y-6">
          {filteredReviews.map((review) => (
            <div key={review.id} className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center text-white font-bold">
                    {review.customer.split(' ').map(n => n[0]).join('')}
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-semibold text-[var(--text-primary)]">{review.customer}</span>
                      {review.verified && (
                        <span className="bg-green-500/20 text-green-400 text-xs px-2 py-1 rounded-full">Verified</span>
                      )}
                    </div>
                    <div className="text-sm text-[var(--text-secondary)]">
                      {new Date(review.date).toLocaleDateString()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-3">
                  <span className={`px-3 py-1 rounded-full text-xs font-bold ${getStatusColor(review.status)}`}>
                    {review.status}
                  </span>
                  <div className="flex space-x-1">
                    {renderStars(review.rating)}
                  </div>
                </div>
              </div>

              <div className="mb-4">
                <div className="text-sm text-[var(--text-secondary)] mb-1">Product: {review.product}</div>
                <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-2">{review.title}</h3>
                <p className="text-[var(--text-secondary)]">{review.comment}</p>
              </div>

              {review.images.length > 0 && (
                <div className="mb-4">
                  <div className="text-sm text-[var(--text-secondary)] mb-2">Attached Images:</div>
                  <div className="flex space-x-2">
                    {review.images.map((_, index) => (
                      <div key={index} className="w-20 h-20 bg-white/10 rounded-lg flex items-center justify-center">
                        <svg className="w-8 h-8 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center justify-between pt-4 border-t border-white/10">
                <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                  <span>👍 {review.helpful} helpful</span>
                  <span>Customer ID: {review.customerId}</span>
                  <span>Product ID: {review.productId}</span>
                </div>
                <div className="flex items-center space-x-3">
                  {review.status === 'pending' && (
                    <>
                      <button className="btn-secondary px-4 py-2 text-sm">
                        ✅ Approve
                      </button>
                      <button className="btn-secondary px-4 py-2 text-sm text-red-400 hover:text-red-300">
                        ❌ Reject
                      </button>
                    </>
                  )}
                  <button className="text-sm text-[var(--accent-electric)] hover:text-[var(--accent-purple)]">
                    View Details
                  </button>
                  <button className="text-sm text-red-400 hover:text-red-300">
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}

          {filteredReviews.length === 0 && (
            <div className="glass border border-white/20 backdrop-blur-xl rounded-2xl p-12 text-center">
              <div className="text-6xl mb-4">📝</div>
              <h3 className="text-xl font-semibold text-[var(--text-primary)] mb-2">
                No {activeTab} reviews
              </h3>
              <p className="text-[var(--text-secondary)]">
                There are currently no reviews with {activeTab} status.
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default AdminReviews;