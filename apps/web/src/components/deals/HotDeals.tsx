import React, { useState, useMemo } from 'react';
import { Card, Button, Input } from '../shared';
import { useAppDispatch } from '../../store';
import { addToCartHybrid } from '../../store/slices/cartSlice';
import { addToWishlist } from '../../store/slices/wishlistSlice';
import { addToast } from '../../store/slices/uiSlice';
import type { Product } from '../../types/product';
// Note: This component needs to be updated to fetch deals from the Laravel backend
import { formatPrice } from '../../utils';

interface Deal {
  id: string;
  productId: string;
  product: any;
  discountPercentage: number;
  originalPrice: number;
  salePrice: number;
  validUntil: Date;
  isLimitedTime: boolean;
  flashSale?: boolean;
  category: string;
  badge?: string;
}

const HotDeals: React.FC = () => {
  const dispatch = useAppDispatch();
  
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [sortBy, setSortBy] = useState('discount');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  // Generate hot deals from products with random discounts
  const hotDeals: Deal[] = useMemo(() => {
    return ([] as Product[]).map((product, index) => {
      const discountPercentage = [20, 30, 40, 50, 60, 70][index % 6];
      const originalPrice = product.price;
      const salePrice = originalPrice * (1 - discountPercentage / 100);
      
      return {
        id: `deal-${product.id}`,
        productId: product.id,
        product,
        discountPercentage,
        originalPrice,
        salePrice,
        validUntil: new Date(Date.now() + (Math.random() * 7 + 1) * 24 * 60 * 60 * 1000), // 1-7 days
        isLimitedTime: index % 3 === 0,
        flashSale: index % 5 === 0,
        category: product.category,
        badge: index % 4 === 0 ? 'Best Seller' : index % 3 === 0 ? 'Limited Time' : undefined
      };
    }).sort((a, b) => b.discountPercentage - a.discountPercentage);
  }, []);

  // Flash sale deals (highest discounts)
  const flashSaleDeals = hotDeals.filter(deal => deal.flashSale).slice(0, 4);
  
  // Limited time offers
  const limitedTimeDeals = hotDeals.filter(deal => deal.isLimitedTime).slice(0, 6);

  // Filter and sort deals
  const filteredDeals = hotDeals
    .filter(deal => {
      const matchesSearch = deal.product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           deal.product.description.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesCategory = selectedCategory === 'all' || deal.category === selectedCategory;
      return matchesSearch && matchesCategory;
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'discount':
          return b.discountPercentage - a.discountPercentage;
        case 'price':
          return a.salePrice - b.salePrice;
        case 'name':
          return a.product.name.localeCompare(b.product.name);
        default:
          return 0;
      }
    });

  const categories = Array.from(new Set(hotDeals.map(deal => deal.category)));

  const handleAddToCart = (deal: Deal) => {
    dispatch(addToCartHybrid({
      product: deal.product,
      quantity: 1
    }));
    
    dispatch(addToast({
      type: 'success',
      title: 'Added to Cart',
      message: `${deal.product.name} has been added to your cart.`,
    }));
  };

  const handleAddToWishlist = (deal: Deal) => {
    dispatch(addToWishlist({
      ...deal.product,
      salePrice: deal.salePrice
    }));
    
    dispatch(addToast({
      type: 'success',
      title: 'Added to Wishlist',
      message: `${deal.product.name} has been added to your wishlist.`,
    }));
  };

  const formatTimeLeft = (validUntil: Date) => {
    const now = new Date();
    const diff = validUntil.getTime() - now.getTime();
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    
    if (days > 0) return `${days}d ${hours}h`;
    if (hours > 0) return `${hours}h ${minutes}m`;
    return `${minutes}m`;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-primary)] py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        {/* Premium Header */}
        <Card variant="glass" className="animate-fade-in-up">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
            <div className="flex items-center space-x-4">
              <div className="w-16 h-16 bg-gradient-to-br from-red-500 to-orange-500 rounded-2xl flex items-center justify-center shadow-lg">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 18.657A8 8 0 016.343 7.343S7 9 9 10c0-2 .5-5 2.986-7C14 5 16.09 5.777 17.656 7.343A7.975 7.975 0 0120 13a7.975 7.975 0 01-2.343 5.657z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.879 16.121A3 3 0 1012.015 11L11 14H9c0 .768.293 1.536.879 2.121z" />
                </svg>
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                  🔥 Hot Deals & Offers
                </h1>
                <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                  <span>Limited Time Offers</span>
                  <span>•</span>
                  <span className="text-red-400">Up to 70% OFF</span>
                  <span>•</span>
                  <span className="text-green-400">{hotDeals.length} deals available</span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-3">
              {/* View Toggle */}
              <div className="flex items-center glass rounded-xl p-1 border border-white/20">
                <button
                  onClick={() => setViewMode('grid')}
                  className={`p-2 rounded-lg transition-all duration-300 ${
                    viewMode === 'grid'
                      ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                      : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                  }`}
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                  </svg>
                </button>
                <button
                  onClick={() => setViewMode('list')}
                  className={`p-2 rounded-lg transition-all duration-300 ${
                    viewMode === 'list'
                      ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                      : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                  }`}
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M3 6h18m-9 8h9" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </Card>

        {/* Flash Sale Section */}
        <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-[var(--text-primary)] flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-orange-500 rounded-xl flex items-center justify-center">
                <span className="text-white text-sm">⚡</span>
              </div>
              <span>Flash Sale</span>
            </h2>
            <div className="text-sm text-[var(--text-secondary)]">
              Ends in: <span className="text-red-400 font-bold">2h 34m</span>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {flashSaleDeals.map((deal) => (
              <div key={deal.id} className="relative group">
                <div className="absolute -top-2 -right-2 z-10">
                  <div className="bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full animate-pulse">
                    -{deal.discountPercentage}%
                  </div>
                </div>
                
                <Card variant="glass" className="hover:scale-105 transition-all duration-300 overflow-hidden">
                  <div className="relative">
                    <img
                      src={deal.product.images && deal.product.images.length > 0 ? deal.product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop'}
                      alt={deal.product.name}
                      className="w-full h-48 object-cover rounded-xl"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop';
                      }}
                    />
                    <div className="absolute top-3 left-3 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                      FLASH
                    </div>
                  </div>
                  
                  <div className="mt-4 space-y-3">
                    <h3 className="font-semibold text-[var(--text-primary)] truncate">{deal.product.name}</h3>
                    <div className="flex items-center space-x-2">
                      <span className="text-lg font-bold text-red-500">{formatPrice(deal.salePrice)}</span>
                      <span className="text-sm text-[var(--text-secondary)] line-through">{formatPrice(deal.originalPrice)}</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={() => handleAddToCart(deal)}
                        className="flex-1"
                      >
                        Add to Cart
                      </Button>
                      <button
                        onClick={() => handleAddToWishlist(deal)}
                        className="p-2 glass rounded-lg hover:bg-white/10 transition-colors"
                      >
                        <svg className="w-4 h-4 text-[var(--text-secondary)] hover:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </Card>
              </div>
            ))}
          </div>
        </Card>

        {/* Filters */}
        <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.2s'}}>
          <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <Input
              type="text"
              placeholder="Search deals..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              leftIcon={
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              }
              fullWidth
            />

            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="input-modern"
            >
              <option value="all">All Categories</option>
              {categories.map(category => (
                <option key={category} value={category}>{category}</option>
              ))}
            </select>

            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="input-modern"
            >
              <option value="discount">Highest Discount</option>
              <option value="price">Lowest Price</option>
              <option value="name">Name A-Z</option>
            </select>

            <div className="text-sm text-[var(--text-secondary)] flex items-center justify-center">
              {filteredDeals.length} deals found
            </div>
          </div>
        </Card>

        {/* All Deals Grid */}
        <div className={`animate-fade-in-up ${
          viewMode === 'grid' 
            ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6' 
            : 'space-y-4'
        }`} style={{animationDelay: '0.3s'}}>
          {filteredDeals.map((deal) => (
            <div key={deal.id} className="group">
              {viewMode === 'grid' ? (
                <Card variant="glass" className="hover:scale-105 transition-all duration-300 overflow-hidden h-full">
                  <div className="relative">
                    <img
                      src={deal.product.images && deal.product.images.length > 0 ? deal.product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop'}
                      alt={deal.product.name}
                      className="w-full h-48 object-cover rounded-xl"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop';
                      }}
                    />
                    <div className="absolute top-3 right-3 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                      -{deal.discountPercentage}%
                    </div>
                    {deal.badge && (
                      <div className="absolute top-3 left-3 bg-[var(--accent-electric)] text-white text-xs font-bold px-2 py-1 rounded-full">
                        {deal.badge}
                      </div>
                    )}
                    {deal.isLimitedTime && (
                      <div className="absolute bottom-3 left-3 bg-orange-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                        Ends {formatTimeLeft(deal.validUntil)}
                      </div>
                    )}
                  </div>
                  
                  <div className="mt-4 space-y-3">
                    <div>
                      <h3 className="font-semibold text-[var(--text-primary)] truncate">{deal.product.name}</h3>
                      <p className="text-sm text-[var(--text-secondary)]">{deal.category}</p>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className="text-lg font-bold text-[var(--accent-electric)]">{formatPrice(deal.salePrice)}</span>
                      <span className="text-sm text-[var(--text-secondary)] line-through">{formatPrice(deal.originalPrice)}</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={() => handleAddToCart(deal)}
                        className="flex-1"
                      >
                        Add to Cart
                      </Button>
                      <button
                        onClick={() => handleAddToWishlist(deal)}
                        className="p-2 glass rounded-lg hover:bg-white/10 transition-colors"
                      >
                        <svg className="w-4 h-4 text-[var(--text-secondary)] hover:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </Card>
              ) : (
                <Card variant="glass" className="hover:bg-white/5 transition-all duration-300">
                  <div className="flex items-center space-x-6">
                    <div className="relative">
                      <img
                        src={deal.product.images && deal.product.images.length > 0 ? deal.product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop'}
                        alt={deal.product.name}
                        className="w-24 h-24 object-cover rounded-xl"
                        onError={(e) => {
                          (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=96&h=96&fit=crop';
                        }}
                      />
                      <div className="absolute -top-2 -right-2 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                        -{deal.discountPercentage}%
                      </div>
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-[var(--text-primary)] truncate">{deal.product.name}</h3>
                      <p className="text-sm text-[var(--text-secondary)]">{deal.category}</p>
                      <div className="flex items-center space-x-2 mt-2">
                        <span className="text-lg font-bold text-[var(--accent-electric)]">{formatPrice(deal.salePrice)}</span>
                        <span className="text-sm text-[var(--text-secondary)] line-through">{formatPrice(deal.originalPrice)}</span>
                      </div>
                      {deal.isLimitedTime && (
                        <p className="text-xs text-orange-400 mt-1">Ends in {formatTimeLeft(deal.validUntil)}</p>
                      )}
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={() => handleAddToCart(deal)}
                      >
                        Add to Cart
                      </Button>
                      <button
                        onClick={() => handleAddToWishlist(deal)}
                        className="p-2 glass rounded-lg hover:bg-white/10 transition-colors"
                      >
                        <svg className="w-4 h-4 text-[var(--text-secondary)] hover:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </Card>
              )}
            </div>
          ))}
        </div>

        {/* Limited Time Offers */}
        <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
          <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-3">
            <div className="w-8 h-8 bg-gradient-to-br from-orange-500 to-red-500 rounded-xl flex items-center justify-center">
              <span className="text-white text-sm">⏰</span>
            </div>
            <span>Limited Time Offers</span>
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {limitedTimeDeals.map((deal) => (
              <Card key={deal.id} variant="glass" className="hover:scale-105 transition-all duration-300 overflow-hidden">
                <div className="relative">
                  <img
                    src={deal.product.images && deal.product.images.length > 0 ? deal.product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=150&fit=crop'}
                    alt={deal.product.name}
                    className="w-full h-32 object-cover rounded-xl"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=150&fit=crop';
                    }}
                  />
                  <div className="absolute top-2 right-2 bg-orange-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                    {formatTimeLeft(deal.validUntil)}
                  </div>
                </div>
                
                <div className="mt-3 space-y-2">
                  <h3 className="font-semibold text-[var(--text-primary)] text-sm truncate">{deal.product.name}</h3>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-1">
                      <span className="text-sm font-bold text-[var(--accent-electric)]">{formatPrice(deal.salePrice)}</span>
                      <span className="text-xs text-[var(--text-secondary)] line-through">{formatPrice(deal.originalPrice)}</span>
                    </div>
                    <span className="text-xs bg-red-500 text-white px-2 py-1 rounded-full">
                      -{deal.discountPercentage}%
                    </span>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default HotDeals;