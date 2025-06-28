import React, { useState } from 'react';
import { useAppSelector } from '../../store';
import type { Product } from '../../types';
import { formatPrice } from '../../utils';
import { Button, Card } from '../shared';
import LazyImage from '../shared/LazyImage';

interface ProductComparisonProps {
  isOpen: boolean;
  onClose: () => void;
  productIds: string[];
  onRemoveProduct: (productId: string) => void;
}

const ProductComparison: React.FC<ProductComparisonProps> = ({
  isOpen,
  onClose,
  productIds,
  onRemoveProduct
}) => {
  const { products } = useAppSelector((state) => state.products);
  const [selectedFeature, setSelectedFeature] = useState<string>('all');

  const compareProducts = products.filter(p => productIds.includes(p.id));

  if (!isOpen) return null;

  const features = [
    { key: 'price', label: 'Price', type: 'price' },
    { key: 'brand', label: 'Brand', type: 'text' },
    { key: 'category', label: 'Category', type: 'text' },
    { key: 'rating', label: 'Rating', type: 'rating' },
    { key: 'stock', label: 'Availability', type: 'boolean' },
    { key: 'description', label: 'Description', type: 'text' }
  ];

  const renderFeatureValue = (product: Product, feature: any) => {
    switch (feature.type) {
      case 'price':
        return (
          <div className="text-lg font-bold text-[var(--accent-electric)]">
            {formatPrice(product.price)}
          </div>
        );
      case 'rating':
        return (
          <div className="flex items-center space-x-2">
            <div className="flex">
              {[...Array(5)].map((_, i) => (
                <svg
                  key={i}
                  className={`w-4 h-4 ${i < Math.floor(product.rating) ? 'text-yellow-400' : 'text-gray-400'}`}
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.518 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
              ))}
            </div>
            <span className="text-sm text-[var(--text-secondary)]">({product.rating})</span>
          </div>
        );
      case 'boolean':
        return (
          <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
            product.stock > 0
              ? 'bg-green-500/20 text-green-400'
              : 'bg-red-500/20 text-red-400'
          }`}>
            {product.stock > 0 ? '✓ In Stock' : '✗ Out of Stock'}
          </div>
        );
      default:
        return (
          <div className="text-sm text-[var(--text-primary)]">
            {(product as any)[feature.key] || 'N/A'}
          </div>
        );
    }
  };

  const getBestValue = (feature: any) => {
    if (feature.key === 'price') {
      const prices = compareProducts.map(p => p.price);
      const minPrice = Math.min(...prices);
      return compareProducts.find(p => p.price === minPrice)?.id;
    }
    if (feature.key === 'rating') {
      const ratings = compareProducts.map(p => p.rating);
      const maxRating = Math.max(...ratings);
      return compareProducts.find(p => p.rating === maxRating)?.id;
    }
    return null;
  };

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="glass border border-white/20 backdrop-blur-xl rounded-3xl w-full max-w-6xl max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-white/10">
          <div>
            <h2 className="text-2xl font-bold text-gradient">Product Comparison</h2>
            <p className="text-[var(--text-secondary)] text-sm">
              Compare up to {compareProducts.length} products side by side
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors"
            aria-label="Close comparison"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Feature Filter */}
        <div className="p-6 border-b border-white/10">
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setSelectedFeature('all')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                selectedFeature === 'all'
                  ? 'bg-[var(--accent-electric)] text-white'
                  : 'glass border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
              }`}
            >
              All Features
            </button>
            {features.map((feature) => (
              <button
                key={feature.key}
                onClick={() => setSelectedFeature(feature.key)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  selectedFeature === feature.key
                    ? 'bg-[var(--accent-electric)] text-white'
                    : 'glass border border-white/20 text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
                }`}
              >
                {feature.label}
              </button>
            ))}
          </div>
        </div>

        {/* Comparison Table */}
        <div className="overflow-auto max-h-[60vh]">
          <div className="p-6">
            {compareProducts.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center">
                  <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                </div>
                <h3 className="text-xl font-semibold text-[var(--text-primary)] mb-2">
                  No products to compare
                </h3>
                <p className="text-[var(--text-secondary)]">
                  Add products to your comparison list to see them here
                </p>
              </div>
            ) : (
              <div className="grid gap-6" style={{ gridTemplateColumns: `repeat(${compareProducts.length}, 1fr)` }}>
                {/* Product Headers */}
                {compareProducts.map((product) => (
                  <Card key={product.id} variant="glass" className="text-center">
                    <div className="relative mb-4">
                      <button
                        onClick={() => onRemoveProduct(product.id)}
                        className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white rounded-full flex items-center justify-center text-xs hover:bg-red-600 transition-colors z-10"
                        aria-label={`Remove ${product.name} from comparison`}
                      >
                        ×
                      </button>
                      <div className="w-full h-48 mb-4 rounded-xl overflow-hidden">
                        <LazyImage
                          src={product.images[0]}
                          alt={product.name}
                          className="w-full h-full"
                        />
                      </div>
                      <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-2 line-clamp-2">
                        {product.name}
                      </h3>
                      <div className="text-2xl font-bold text-[var(--accent-electric)] mb-4">
                        {formatPrice(product.price)}
                      </div>
                    </div>

                    {/* Product Features */}
                    <div className="space-y-4">
                      {features
                        .filter(feature => selectedFeature === 'all' || selectedFeature === feature.key)
                        .map((feature) => {
                          const bestValueId = getBestValue(feature);
                          const isBestValue = bestValueId === product.id;
                          
                          return (
                            <div
                              key={feature.key}
                              className={`p-3 rounded-lg border transition-all ${
                                isBestValue
                                  ? 'border-[var(--accent-electric)] bg-[var(--accent-electric)]/10'
                                  : 'border-white/10 bg-white/5'
                              }`}
                            >
                              <div className="text-xs font-medium text-[var(--text-secondary)] mb-2 uppercase tracking-wide">
                                {feature.label}
                                {isBestValue && (
                                  <span className="ml-2 text-[var(--accent-electric)]">★ Best</span>
                                )}
                              </div>
                              {renderFeatureValue(product, feature)}
                            </div>
                          );
                        })}
                    </div>

                    {/* Action Buttons */}
                    <div className="mt-6 space-y-2">
                      <Button variant="primary" fullWidth className="text-sm">
                        Add to Cart
                      </Button>
                      <Button variant="secondary" fullWidth className="text-sm">
                        View Details
                      </Button>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-white/10 flex items-center justify-between">
          <p className="text-sm text-[var(--text-secondary)]">
            Comparing {compareProducts.length} of {compareProducts.length} products
          </p>
          <div className="flex space-x-3">
            <Button variant="secondary" onClick={onClose}>
              Close
            </Button>
            <Button variant="primary" onClick={() => window.print()}>
              Print Comparison
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductComparison;