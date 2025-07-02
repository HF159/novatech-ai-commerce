import React, { useState, useEffect } from 'react';
import { useAppSelector } from '../../store';
import { formatDate } from '../../utils';

interface Review {
  id: string;
  userId: string;
  userName: string;
  userAvatar?: string;
  rating: number;
  title: string;
  comment: string;
  createdAt: string;
  verified: boolean;
  helpful: number;
  images?: string[];
}

interface ReviewStats {
  average: number;
  total: number;
  distribution: {
    5: number;
    4: number;
    3: number;
    2: number;
    1: number;
  };
}

interface ProductReviewsProps {
  productId: string;
}

const StarRating: React.FC<{ rating: number; interactive?: boolean; onRatingChange?: (rating: number) => void }> = ({ 
  rating, 
  interactive = false, 
  onRatingChange 
}) => {
  const [hoverRating, setHoverRating] = useState(0);
  
  const handleClick = (value: number) => {
    if (interactive && onRatingChange) {
      onRatingChange(value);
    }
  };

  return (
    <div className="flex items-center space-x-1">
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          disabled={!interactive}
          onClick={() => handleClick(star)}
          onMouseEnter={() => interactive && setHoverRating(star)}
          onMouseLeave={() => interactive && setHoverRating(0)}
          className={`${interactive ? 'cursor-pointer hover:scale-110' : 'cursor-default'} transition-all duration-200`}
          aria-label={`${star} star${star > 1 ? 's' : ''}`}
        >
          <svg
            className={`w-5 h-5 transition-colors duration-200 ${
              star <= (hoverRating || rating)
                ? 'text-yellow-400 fill-current'
                : 'text-gray-300'
            }`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"
            />
          </svg>
        </button>
      ))}
    </div>
  );
};

const ReviewForm: React.FC<{ productId: string; onSubmit: (review: Partial<Review>) => void; onCancel: () => void }> = ({ 
  onSubmit, 
  onCancel 
}) => {
  const { user, isAuthenticated } = useAppSelector((state) => state.auth);
  const [rating, setRating] = useState(0);
  const [title, setTitle] = useState('');
  const [comment, setComment] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isAuthenticated || rating === 0 || !title.trim() || !comment.trim()) return;

    setIsSubmitting(true);
    
    const newReview: Partial<Review> = {
      id: Date.now().toString(),
      userId: user?.id || '',
      userName: `${user?.firstName} ${user?.lastName}` || 'Anonymous',
      rating,
      title: title.trim(),
      comment: comment.trim(),
      createdAt: new Date().toISOString(),
      verified: true,
      helpful: 0,
    };

    try {
      await onSubmit(newReview);
      setRating(0);
      setTitle('');
      setComment('');
    } catch (error) {
      console.error('Failed to submit review:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="card-modern p-6 text-center">
        <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-2">
          Sign in to leave a review
        </h3>
        <p className="text-[var(--text-secondary)] mb-4">
          Share your experience with other customers
        </p>
        <button className="btn-primary">
          Sign In
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="card-modern p-6 space-y-4">
      <h3 className="text-xl font-bold text-[var(--text-primary)]">Write a Review</h3>
      
      <div>
        <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
          Rating *
        </label>
        <StarRating rating={rating} interactive onRatingChange={setRating} />
      </div>

      <div>
        <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
          Review Title *
        </label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Summarize your experience"
          className="input-modern w-full"
          maxLength={100}
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
          Your Review *
        </label>
        <textarea
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder="Tell others about your experience with this product"
          rows={4}
          className="input-modern w-full resize-none"
          maxLength={1000}
          required
        />
        <p className="text-xs text-[var(--text-secondary)] mt-1">
          {comment.length}/1000 characters
        </p>
      </div>

      <div className="flex items-center space-x-3 pt-4">
        <button
          type="submit"
          disabled={isSubmitting || rating === 0 || !title.trim() || !comment.trim()}
          className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isSubmitting ? 'Publishing...' : 'Publish Review'}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="btn-secondary"
        >
          Cancel
        </button>
      </div>
    </form>
  );
};

const ReviewCard: React.FC<{ review: Review; onHelpful?: (reviewId: string) => void }> = ({ review, onHelpful }) => {
  const [isHelpful, setIsHelpful] = useState(false);

  const handleHelpful = () => {
    if (!isHelpful && onHelpful) {
      onHelpful(review.id);
      setIsHelpful(true);
    }
  };

  return (
    <div className="card-modern p-6 space-y-4">
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full flex items-center justify-center">
            <span className="text-white font-semibold text-sm">
              {review.userName.charAt(0)}
            </span>
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h4 className="font-semibold text-[var(--text-primary)]">
                {review.userName}
              </h4>
              {review.verified && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-500/20 text-green-400">
                  ✓ Verified Purchase
                </span>
              )}
            </div>
            <div className="flex items-center space-x-2 mt-1">
              <StarRating rating={review.rating} />
              <span className="text-xs text-[var(--text-secondary)]">
                {formatDate(review.createdAt)}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div>
        <h5 className="font-semibold text-[var(--text-primary)] mb-2">
          {review.title}
        </h5>
        <p className="text-[var(--text-secondary)] leading-relaxed">
          {review.comment}
        </p>
      </div>

      <div className="flex items-center justify-between pt-4 border-t border-white/10">
        <button
          onClick={handleHelpful}
          disabled={isHelpful}
          className={`flex items-center space-x-2 text-sm transition-colors duration-200 ${
            isHelpful 
              ? 'text-[var(--accent-electric)] cursor-default' 
              : 'text-[var(--text-secondary)] hover:text-[var(--accent-electric)] cursor-pointer'
          }`}
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 10h4.764a2 2 0 011.789 2.894l-3.5 7A2 2 0 0115.263 21h-4.017c-.163 0-.326-.02-.485-.06L7 20m7-10V5a2 2 0 00-2-2h-.095c-.5 0-.905.405-.905.905 0 .714-.211 1.412-.608 2.006L7 11v9m7-10h-2M7 20H5a2 2 0 01-2-2v-6a2 2 0 012-2h2.5" />
          </svg>
          <span>Helpful ({review.helpful})</span>
        </button>
        
        <button className="text-sm text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors duration-200">
          Report
        </button>
      </div>
    </div>
  );
};

const ProductReviews: React.FC<ProductReviewsProps> = ({ productId }) => {
  const [reviews, setReviews] = useState<Review[]>([]);
  const [stats, setStats] = useState<ReviewStats>({
    average: 0,
    total: 0,
    distribution: { 5: 0, 4: 0, 3: 0, 2: 0, 1: 0 }
  });
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [sortBy, setSortBy] = useState<'newest' | 'oldest' | 'rating_high' | 'rating_low' | 'helpful'>('newest');
  const [filterRating, setFilterRating] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Simulate API call to fetch reviews
    const fetchReviews = async () => {
      setIsLoading(true);
      
      // Mock reviews data
      const mockReviews: Review[] = [
        {
          id: '1',
          userId: 'user1',
          userName: 'John Doe',
          rating: 5,
          title: 'Excellent product quality!',
          comment: 'This product exceeded my expectations. The build quality is outstanding and it arrived exactly as described. Highly recommend!',
          createdAt: '2024-01-15T10:30:00Z',
          verified: true,
          helpful: 12
        },
        {
          id: '2',
          userId: 'user2',
          userName: 'Sarah Johnson',
          rating: 4,
          title: 'Good value for money',
          comment: 'Great product overall. The only minor issue is the packaging could be better, but the product itself is fantastic.',
          createdAt: '2024-01-10T14:20:00Z',
          verified: true,
          helpful: 8
        },
        {
          id: '3',
          userId: 'user3',
          userName: 'Mike Chen',
          rating: 5,
          title: 'Fast shipping and great quality',
          comment: 'Ordered this and received it in 2 days. The quality is amazing and exactly what I was looking for.',
          createdAt: '2024-01-08T09:15:00Z',
          verified: false,
          helpful: 5
        }
      ];

      // Calculate stats
      const total = mockReviews.length;
      const average = mockReviews.reduce((sum, review) => sum + review.rating, 0) / total;
      const distribution = mockReviews.reduce((acc, review) => {
        acc[review.rating as keyof typeof acc]++;
        return acc;
      }, { 5: 0, 4: 0, 3: 0, 2: 0, 1: 0 });

      setReviews(mockReviews);
      setStats({ average, total, distribution });
      setIsLoading(false);
    };

    fetchReviews();
  }, [productId]);

  const handleAddReview = (newReview: Partial<Review>) => {
    const review = newReview as Review;
    setReviews(prev => [review, ...prev]);
    
    // Update stats
    const newTotal = stats.total + 1;
    const newAverage = ((stats.average * stats.total) + review.rating) / newTotal;
    const newDistribution = { ...stats.distribution };
    newDistribution[review.rating as keyof typeof newDistribution]++;
    
    setStats({
      average: newAverage,
      total: newTotal,
      distribution: newDistribution
    });
    
    setShowReviewForm(false);
  };

  const handleHelpful = (reviewId: string) => {
    setReviews(prev => 
      prev.map(review => 
        review.id === reviewId 
          ? { ...review, helpful: review.helpful + 1 }
          : review
      )
    );
  };

  const sortedAndFilteredReviews = reviews
    .filter(review => filterRating ? review.rating === filterRating : true)
    .sort((a, b) => {
      switch (sortBy) {
        case 'newest': return new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime();
        case 'oldest': return new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime();
        case 'rating_high': return b.rating - a.rating;
        case 'rating_low': return a.rating - b.rating;
        case 'helpful': return b.helpful - a.helpful;
        default: return 0;
      }
    });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-white/10 rounded w-1/3"></div>
          <div className="h-20 bg-white/10 rounded"></div>
          <div className="space-y-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-32 bg-white/10 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Reviews Overview */}
      <div className="card-modern p-6">
        <div className="flex items-start justify-between mb-6">
          <div>
            <h3 className="text-2xl font-bold text-[var(--text-primary)] mb-2">
              Customer Reviews
            </h3>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <StarRating rating={Math.round(stats.average)} />
                <span className="text-xl font-semibold text-[var(--text-primary)]">
                  {(Number(stats.average) || 0).toFixed(1)}
                </span>
                <span className="text-[var(--text-secondary)]">
                  ({stats.total} review{stats.total !== 1 ? 's' : ''})
                </span>
              </div>
            </div>
          </div>
          
          <button
            onClick={() => setShowReviewForm(!showReviewForm)}
            className="btn-primary"
          >
            Write a Review
          </button>
        </div>

        {/* Rating Distribution */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-3">
            {[5, 4, 3, 2, 1].map(rating => (
              <div key={rating} className="flex items-center space-x-3">
                <span className="text-sm font-medium text-[var(--text-primary)] w-8">
                  {rating}★
                </span>
                <div className="flex-1 bg-white/10 rounded-full h-2">
                  <div
                    className="bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] h-2 rounded-full transition-all duration-500"
                    style={{
                      width: stats.total > 0 ? `${(stats.distribution[rating as keyof typeof stats.distribution] / stats.total) * 100}%` : '0%'
                    }}
                  />
                </div>
                <span className="text-sm text-[var(--text-secondary)] w-8">
                  {stats.distribution[rating as keyof typeof stats.distribution]}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Review Form */}
      {showReviewForm && (
        <ReviewForm
          productId={productId}
          onSubmit={handleAddReview}
          onCancel={() => setShowReviewForm(false)}
        />
      )}

      {/* Filters and Sort */}
      {reviews.length > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center space-x-4">
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
              className="input-modern text-sm"
            >
              <option value="newest">Newest First</option>
              <option value="oldest">Oldest First</option>
              <option value="rating_high">Highest Rating</option>
              <option value="rating_low">Lowest Rating</option>
              <option value="helpful">Most Helpful</option>
            </select>
            
            <select
              value={filterRating || ''}
              onChange={(e) => setFilterRating(e.target.value ? Number(e.target.value) : null)}
              className="input-modern text-sm"
            >
              <option value="">All Ratings</option>
              <option value="5">5 Stars</option>
              <option value="4">4 Stars</option>
              <option value="3">3 Stars</option>
              <option value="2">2 Stars</option>
              <option value="1">1 Star</option>
            </select>
          </div>
          
          <span className="text-sm text-[var(--text-secondary)]">
            Showing {sortedAndFilteredReviews.length} of {reviews.length} review{reviews.length !== 1 ? 's' : ''}
          </span>
        </div>
      )}

      {/* Reviews List */}
      <div className="space-y-4">
        {sortedAndFilteredReviews.length > 0 ? (
          sortedAndFilteredReviews.map((review, index) => (
            <div
              key={review.id}
              className="animate-fade-in-up"
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              <ReviewCard review={review} onHelpful={handleHelpful} />
            </div>
          ))
        ) : (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-white/10 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
            </div>
            <h4 className="text-lg font-semibold text-[var(--text-primary)] mb-2">
              No reviews yet
            </h4>
            <p className="text-[var(--text-secondary)] mb-4">
              Be the first to share your experience with this product
            </p>
            <button
              onClick={() => setShowReviewForm(true)}
              className="btn-primary"
            >
              Write the First Review
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ProductReviews;