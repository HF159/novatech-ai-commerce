import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProducts } from '../../store/slices/productsSlice';
import { fetchCategories } from '../../store/slices/categoriesSlice';
// Removed getCategoryIcon import - using fallback icon

const Home: React.FC = () => {
  const dispatch = useAppDispatch();
  const { products, isLoading } = useAppSelector((state) => state.products);
  const { categories, isLoading: categoriesLoading } = useAppSelector((state) => state.categories);

  useEffect(() => {
    dispatch(fetchProducts({ limit: 8 }));
    dispatch(fetchCategories());
  }, [dispatch]);

  return (
    <div className="relative overflow-hidden">
      {/* Animated Background Elements */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-20 left-10 w-32 h-32 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-full blur-xl animate-floating"></div>
        <div className="absolute top-60 right-20 w-24 h-24 bg-gradient-to-br from-[var(--accent-purple)]/20 to-pink-500/20 rounded-full blur-lg animate-floating" style={{animationDelay: '1s'}}></div>
        <div className="absolute bottom-40 left-1/4 w-40 h-40 bg-gradient-to-br from-blue-500/10 to-[var(--accent-electric)]/10 rounded-full blur-2xl animate-floating" style={{animationDelay: '2s'}}></div>
      </div>

      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
        {/* Background Gradient */}
        <div className="absolute inset-0 bg-gradient-to-br from-[var(--primary-midnight)] via-[var(--primary-dark)] to-[var(--primary-navy)]"></div>
        
        {/* Floating 3D Elements */}
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-1/4 left-1/4 transform -translate-x-1/2 -translate-y-1/2">
            <div className="w-20 h-20 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl animate-floating opacity-20 blur-sm transform rotate-45"></div>
          </div>
          <div className="absolute top-3/4 right-1/4 transform translate-x-1/2 translate-y-1/2">
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-purple)] to-pink-500 rounded-2xl animate-floating opacity-30 blur-sm" style={{animationDelay: '1.5s'}}></div>
          </div>
          <div className="absolute top-1/2 left-1/6 transform -translate-x-1/2 -translate-y-1/2">
            <div className="w-12 h-12 bg-gradient-to-br from-yellow-400 to-[var(--accent-electric)] rounded-xl animate-floating opacity-25" style={{animationDelay: '2.5s'}}></div>
          </div>
        </div>

        <div className="container mx-auto px-4 py-16 relative z-10">
          <div className="max-w-4xl mx-auto text-center">
            {/* Animated Logo */}
            <div className="mb-8 animate-fade-in-up">
              <div className="inline-flex items-center space-x-4 mb-6">
                <div className="relative">
                  <img 
                    src="/Flux_Dev_a_surreal_and_vibrant_cinematic_photograph_featuring__0.jpg" 
                    alt="TechNova Logo" 
                    className="w-20 h-20 rounded-3xl object-cover transform hover:rotate-12 transition-all duration-500 shadow-lg"
                  />
                  <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl blur-2xl opacity-50 animate-pulse"></div>
                </div>
                <div className="text-left">
                  <h1 className="text-4xl md:text-6xl font-bold bg-gradient-to-r from-[var(--accent-electric)] via-white to-[var(--accent-purple)] bg-clip-text text-transparent leading-tight">
                    TechNova
                  </h1>
                  <p className="text-[var(--text-secondary)] text-base -mt-2">Premium Technology Experience</p>
                </div>
              </div>
            </div>

            <div className="space-y-6 animate-fade-in-up" style={{animationDelay: '0.3s'}}>
              <h2 className="text-2xl md:text-4xl font-bold text-[var(--text-primary)] leading-tight">
                Discover the Future of 
                <span className="block bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent">
                  Premium Technology
                </span>
              </h2>
              
              <p className="text-lg md:text-xl text-[var(--text-secondary)] max-w-3xl mx-auto leading-relaxed">
                Experience cutting-edge products with unmatched quality, innovative design, 
                and exceptional performance. Welcome to the next generation of tech retail.
              </p>
            </div>

            {/* CTA Button */}
            <div className="flex justify-center mt-12 animate-fade-in-up" style={{animationDelay: '0.6s'}}>
              <Link
                to="/products"
                className="group relative btn-primary-gradient px-10 py-4 text-lg font-semibold transition-all duration-500 hover:scale-105"
                aria-label="Browse all products in our catalog"
              >
                <span className="relative z-10 flex items-center space-x-3">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                  </svg>
                  <span>Explore Products</span>
                </span>
                <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl blur-lg opacity-0 group-hover:opacity-70 transition-all duration-500"></div>
              </Link>
            </div>

            {/* Trust Indicators */}
            <div className="flex flex-wrap justify-center items-center gap-8 mt-16 text-[var(--text-secondary)] animate-fade-in-up" style={{animationDelay: '0.9s'}}>
              <div className="flex items-center space-x-2">
                <svg className="w-5 h-5 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <span className="font-medium">50,000+ Happy Customers</span>
              </div>
              <div className="flex items-center space-x-2">
                <svg className="w-5 h-5 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
                <span className="font-medium">Free Worldwide Shipping</span>
              </div>
              <div className="flex items-center space-x-2">
                <svg className="w-5 h-5 text-[var(--warning)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
                <span className="font-medium">Secure Payment</span>
              </div>
            </div>
          </div>
        </div>

      </section>

      {/* Features Section */}
      <section className="relative py-24">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-[var(--text-primary)] mb-6">
              Why Choose 
              <span className="bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent"> TechNova</span>
            </h2>
            <p className="text-lg text-[var(--text-secondary)] max-w-3xl mx-auto">
              Experience unparalleled service and cutting-edge technology with our premium features designed for the modern consumer.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 lg:gap-12">
            <div className="group text-center animate-fade-in-up">
              <div className="relative mb-8">
                <div className="w-24 h-24 glass-dark rounded-3xl flex items-center justify-center mx-auto transform group-hover:scale-110 transition-all duration-500">
                  <div className="w-20 h-20 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center">
                    <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                    </svg>
                  </div>
                </div>
                <div className="absolute inset-0 w-24 h-24 mx-auto bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl blur-xl opacity-0 group-hover:opacity-30 transition-all duration-500"></div>
              </div>
              <h3 className="text-xl font-bold text-[var(--text-primary)] mb-4">Lightning Fast Delivery</h3>
              <p className="text-[var(--text-secondary)] leading-relaxed">
                Free worldwide shipping on all orders over $50. Get your premium tech products delivered in 24-48 hours with our express service.
              </p>
            </div>

            <div className="group text-center animate-fade-in-up" style={{animationDelay: '0.2s'}}>
              <div className="relative mb-8">
                <div className="w-24 h-24 glass-dark rounded-3xl flex items-center justify-center mx-auto transform group-hover:scale-110 transition-all duration-500">
                  <div className="w-20 h-20 bg-gradient-to-br from-[var(--success)] to-emerald-400 rounded-2xl flex items-center justify-center">
                    <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12.75L11.25 15 15 9.75M21 12c0 1.268-.63 2.39-1.593 3.068a3.745 3.745 0 01-1.043 3.296 3.745 3.745 0 01-3.296 1.043A3.745 3.745 0 0112 21c-1.268 0-2.39-.63-3.068-1.593a3.746 3.746 0 01-3.296-1.043 3.745 3.745 0 01-1.043-3.296A3.745 3.745 0 013 12c0-1.268.63-2.39 1.593-3.068a3.745 3.745 0 011.043-3.296 3.746 3.746 0 013.296-1.043A3.746 3.746 0 0112 3c1.268 0 2.39.63 3.068 1.593a3.746 3.746 0 013.296 1.043 3.746 3.746 0 011.043 3.296A3.745 3.745 0 0121 12z" />
                    </svg>
                  </div>
                </div>
                <div className="absolute inset-0 w-24 h-24 mx-auto bg-gradient-to-br from-[var(--success)] to-emerald-400 rounded-3xl blur-xl opacity-0 group-hover:opacity-30 transition-all duration-500"></div>
              </div>
              <h3 className="text-xl font-bold text-[var(--text-primary)] mb-4">Premium Quality Guarantee</h3>
              <p className="text-[var(--text-secondary)] leading-relaxed">
                90-day money-back guarantee on all products. Every item is thoroughly tested and certified for premium quality and performance.
              </p>
            </div>

            <div className="group text-center animate-fade-in-up" style={{animationDelay: '0.4s'}}>
              <div className="relative mb-8">
                <div className="w-24 h-24 glass-dark rounded-3xl flex items-center justify-center mx-auto transform group-hover:scale-110 transition-all duration-500">
                  <div className="w-20 h-20 bg-gradient-to-br from-[var(--warning)] to-orange-400 rounded-2xl flex items-center justify-center">
                    <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                </div>
                <div className="absolute inset-0 w-24 h-24 mx-auto bg-gradient-to-br from-[var(--warning)] to-orange-400 rounded-3xl blur-xl opacity-0 group-hover:opacity-30 transition-all duration-500"></div>
              </div>
              <h3 className="text-xl font-bold text-[var(--text-primary)] mb-4">24/7 Expert Support</h3>
              <p className="text-[var(--text-secondary)] leading-relaxed">
                Round-the-clock technical support from certified experts. Get instant help through live chat, phone, or video consultation.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Latest Products */}
      <section className="relative py-24">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-[var(--text-primary)] mb-6">
              Latest 
              <span className="bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent"> Products</span>
            </h2>
            <p className="text-lg text-[var(--text-secondary)] max-w-3xl mx-auto">
              Discover our latest selection of premium technology products, designed for the modern innovator.
            </p>
          </div>
        
        {isLoading ? (
          <div className="flex justify-center">
            <div className="relative">
              <div className="w-16 h-16 border-4 border-[var(--accent-electric)]/30 border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              <div className="absolute inset-0 w-16 h-16 border-4 border-[var(--accent-purple)]/20 border-b-[var(--accent-purple)] rounded-full animate-spin" style={{animationDirection: 'reverse', animationDuration: '1.5s'}}></div>
            </div>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {products.slice(0, 4).map((product, index) => (
              <div
                key={product.id}
                className="group product-card p-6 animate-fade-in-up hover:shadow-glow transition-all duration-500"
                style={{animationDelay: `${index * 0.1}s`}}
              >
                <Link to={`/products/${product.slug}`} className="block">
                  <div className="relative mb-6 overflow-hidden rounded-2xl">
                    <img
                      src={product.images[0] || '/placeholder-product.jpg'}
                      alt={product.name}
                      className="w-full h-48 object-cover transition-all duration-500 group-hover:scale-110"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-all duration-300"></div>
                    
                    {/* Removed sale badge */}

                    {/* Quick Action Buttons */}
                    <div className="absolute bottom-3 left-3 right-3 flex justify-center space-x-2 opacity-0 group-hover:opacity-100 transform translate-y-4 group-hover:translate-y-0 transition-all duration-300 z-10">
                      <button className="glass-dark p-3 rounded-xl text-[var(--accent-electric)] hover:scale-110 hover:text-[var(--accent-purple)] transition-all duration-300 backdrop-blur-md">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                        </svg>
                      </button>
                      <button className="glass-dark p-3 rounded-xl text-[var(--accent-electric)] hover:scale-110 hover:text-[var(--accent-purple)] transition-all duration-300 backdrop-blur-md">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                      </button>
                      <button className="glass-dark p-3 rounded-xl text-[var(--accent-electric)] hover:scale-110 hover:text-[var(--accent-purple)] transition-all duration-300 backdrop-blur-md">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
                        </svg>
                      </button>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-medium text-[var(--accent-electric)] bg-[var(--accent-electric)]/10 px-2 py-1 rounded-full">
                          {product.brand}
                        </span>
                        <div className="flex items-center space-x-1">
                          <div className="flex text-[var(--accent-electric)]">
                            {[...Array(5)].map((_, i) => (
                              <svg key={i} className={`w-3 h-3 ${i < Math.floor(Number(product.rating) || 0) ? 'fill-current' : 'fill-border-primary'}`} viewBox="0 0 20 20">
                                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                              </svg>
                            ))}
                          </div>
                          <span className="text-xs text-text-muted font-medium">
                            {(Number(product.rating) || 0).toFixed(1)}
                          </span>
                        </div>
                      </div>
                      
                      <h3 className="font-bold text-lg text-[var(--text-primary)] line-clamp-2 group-hover:text-gradient transition-all duration-300">
                        {product.name}
                      </h3>
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        {product.salePrice ? (
                          <>
                            <span className="text-2xl font-bold text-gradient">
                              ${(Number(product.salePrice) || 0).toFixed(2)}
                            </span>
                            <span className="text-sm text-[var(--text-muted)] line-through">
                              ${(Number(product.price) || 0).toFixed(2)}
                            </span>
                          </>
                        ) : (
                          <span className="text-2xl font-bold text-[var(--text-primary)]">
                            ${(Number(product.price) || 0).toFixed(2)}
                          </span>
                        )}
                      </div>
                      
                      <div className={`px-2 py-1 text-xs font-medium rounded-full ${product.stock > 10 ? 'status-success' : product.stock > 0 ? 'status-warning' : 'status-error'}`}>
                        {product.stock > 10 ? 'In Stock' : product.stock > 0 ? 'Low Stock' : 'Out of Stock'}
                      </div>
                    </div>

                    <button className="btn-primary w-full py-3 text-sm font-semibold opacity-0 group-hover:opacity-100 transform translate-y-2 group-hover:translate-y-0 transition-all duration-300">
                      <span className="flex items-center justify-center space-x-2">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2-2v4.01" />
                        </svg>
                        <span>Add to Cart</span>
                      </span>
                    </button>
                  </div>
                </Link>
              </div>
            ))}
          </div>
        )}
        
          <div className="text-center mt-16">
            <Link
              to="/products"
              className="group relative btn-primary-gradient px-12 py-4 text-lg font-semibold transition-all duration-500 hover:scale-105"
            >
              <span className="relative z-10 flex items-center space-x-3">
                <span>Explore All Products</span>
                <svg className="w-5 h-5 transform group-hover:translate-x-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              </span>
              <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl blur-lg opacity-0 group-hover:opacity-70 transition-all duration-500"></div>
            </Link>
          </div>
        </div>
      </section>

      {/* Categories Section */}
      <section className="relative py-24">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-headline text-[var(--text-primary)] mb-6">
              Shop by 
              <span className="text-gradient"> Categories</span>
            </h2>
            <p className="text-lg text-[var(--text-secondary)] max-w-3xl mx-auto">
              Discover our comprehensive range of premium technology categories, each curated for excellence.
            </p>
          </div>

          {categoriesLoading ? (
            <div className="flex justify-center">
              <div className="relative">
                <div className="w-8 h-8 border-2 border-[var(--accent-electric)]/30 border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              </div>
            </div>
          ) : categories && categories.length > 0 ? (
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
              {categories.slice(0, 5).map((category, index) => {
                const gradientColors = [
                  'from-[var(--accent-electric)] to-[var(--accent-purple)]',
                  'from-[var(--accent-purple)] to-[var(--accent-pink)]',
                  'from-[var(--accent-pink)] to-[var(--accent-orange)]',
                  'from-[var(--accent-orange)] to-[var(--accent-electric)]',
                  'from-[var(--accent-electric)] to-[var(--accent-neon)]'
                ];
                
                return (
                  <Link
                    key={category.id}
                    to={`/products?category=${category.slug}`}
                    className="group card-modern p-4 text-center hover:scale-105 transition-all duration-300 animate-fade-in-up"
                    style={{animationDelay: `${index * 0.1}s`}}
                  >
                    <div className={`w-12 h-12 mx-auto mb-3 rounded-xl bg-gradient-to-br ${gradientColors[index % gradientColors.length]} flex items-center justify-center text-white transform group-hover:rotate-12 transition-all duration-300`}>
                      <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                      </svg>
                    </div>
                    <h3 className="font-bold text-[var(--text-primary)] mb-1 text-sm group-hover:text-gradient transition-all duration-300">
                      {category.name}
                    </h3>
                    <p className="text-[var(--text-muted)] text-xs">{category.productCount || 0} Products</p>
                  </Link>
                );
              })}
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-[var(--text-secondary)]">No categories available at the moment.</p>
            </div>
          )}
        </div>
      </section>

      {/* Stats Section */}
      <section className="relative py-24">
        <div className="container mx-auto px-4">
          <div className="glass-dark rounded-3xl p-12 border border-border-primary">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
              {[
                { number: '50K+', label: 'Happy Customers', icon: '👥' },
                { number: '99.9%', label: 'Uptime Guarantee', icon: '⚡' },
                { number: '24/7', label: 'Expert Support', icon: '🔧' },
                { number: '150+', label: 'Premium Products', icon: '🏆' }
              ].map((stat, index) => (
                <div key={stat.label} className="text-center animate-fade-in-up" style={{animationDelay: `${index * 0.2}s`}}>
                  <div className="text-4xl mb-2">{stat.icon}</div>
                  <div className="text-3xl md:text-4xl font-bold text-gradient mb-2">{stat.number}</div>
                  <div className="text-[var(--text-secondary)] font-medium">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>



      {/* Newsletter Section */}
      <section className="relative py-24 mt-24">
        {/* Background Effects */}
        <div className="absolute inset-0 bg-gradient-to-br from-[var(--primary-dark)] via-[var(--primary-navy)] to-[var(--primary-slate)]"></div>
        <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)]/10 via-transparent to-[var(--accent-purple)]/10"></div>
        
        <div className="container mx-auto px-4 relative z-10">
          <div className="max-w-4xl mx-auto">
            <div className="glass-dark rounded-3xl p-12 text-center border border-white/10">
              <div className="mb-8">
                <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl mb-6">
                  <svg className="w-10 h-10 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                </div>
                <h2 className="text-3xl md:text-4xl font-bold text-[var(--text-primary)] mb-6">
                  Stay in the 
                  <span className="bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent"> Loop</span>
                </h2>
                <p className="text-lg text-[var(--text-secondary)] max-w-2xl mx-auto leading-relaxed">
                  Subscribe to our premium newsletter and be the first to know about exclusive tech deals, 
                  product launches, and insider industry insights.
                </p>
              </div>

              <form className="max-w-lg mx-auto">
                <div className="flex flex-col sm:flex-row gap-4">
                  <div className="flex-1 relative">
                    <input
                      type="email"
                      placeholder="Enter your email address"
                      className="w-full px-6 py-4 glass border border-white/20 rounded-2xl focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:border-transparent text-[var(--text-primary)] placeholder-[var(--text-secondary)] transition-all duration-300"
                    />
                    <div className="absolute inset-0 rounded-2xl bg-gradient-to-r from-[var(--accent-electric)]/10 to-[var(--accent-purple)]/10 opacity-0 focus-within:opacity-100 transition-all duration-300 pointer-events-none"></div>
                  </div>
                  
                  <button 
                    type="submit"
                    className="group relative btn-primary-gradient px-8 py-4 font-semibold transition-all duration-500 hover:scale-105 whitespace-nowrap"
                  >
                    <span className="relative z-10 flex items-center space-x-2">
                      <span>Subscribe Now</span>
                      <svg className="w-5 h-5 transform group-hover:translate-x-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                      </svg>
                    </span>
                    <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl blur-lg opacity-0 group-hover:opacity-70 transition-all duration-500"></div>
                  </button>
                </div>
              </form>

              <div className="flex flex-wrap justify-center items-center gap-6 mt-8 text-sm text-[var(--text-secondary)]">
                <div className="flex items-center space-x-2">
                  <svg className="w-4 h-4 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <span>Exclusive deals & early access</span>
                </div>
                <div className="flex items-center space-x-2">
                  <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                  </svg>
                  <span>Privacy protected</span>
                </div>
                <div className="flex items-center space-x-2">
                  <svg className="w-4 h-4 text-[var(--warning)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <span>Unsubscribe anytime</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;