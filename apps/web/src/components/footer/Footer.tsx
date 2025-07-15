import React from 'react';
import { Link } from 'react-router-dom';

const Footer: React.FC = () => {
  return (
    <footer className="relative mt-24">
      {/* Background Effects */}
      <div className="absolute inset-0 bg-gradient-to-br from-[var(--primary-midnight)] via-[var(--primary-dark)] to-[var(--primary-navy)]"></div>
      <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-electric)]/5 via-transparent to-[var(--accent-purple)]/5"></div>
      
      <div className="container mx-auto px-4 py-16 relative z-10">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8 lg:gap-12">
          {/* Company Info */}
          <div className="lg:col-span-2">
            <div className="flex items-center space-x-4 mb-6">
              <div className="relative">
                <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl flex items-center justify-center">
                  <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-3xl blur-xl opacity-50"></div>
              </div>
              <div>
                <h3 className="text-3xl font-bold bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent">
                  TechNova
                </h3>
                <p className="text-[var(--text-secondary)] text-sm">Premium Technology Experience</p>
              </div>
            </div>
            
            <p className="text-[var(--text-secondary)] mb-6 leading-relaxed max-w-md">
              Your trusted partner for cutting-edge technology and premium products. 
              Experience the future of tech retail with unmatched quality and service.
            </p>
            
            <div className="flex flex-wrap gap-4">
              <a href="#" className="group p-3 glass rounded-2xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-110" aria-label="Follow us on Twitter">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M24 4.557c-.883.392-1.832.656-2.828.775 1.017-.609 1.798-1.574 2.165-2.724-.951.564-2.005.974-3.127 1.195-.897-.957-2.178-1.555-3.594-1.555-3.179 0-5.515 2.966-4.797 6.045-4.091-.205-7.719-2.165-10.148-5.144-1.29 2.213-.669 5.108 1.523 6.574-.806-.026-1.566-.247-2.229-.616-.054 2.281 1.581 4.415 3.949 4.89-.693.188-1.452.232-2.224.084.626 1.956 2.444 3.379 4.6 3.419-2.07 1.623-4.678 2.348-7.29 2.04 2.179 1.397 4.768 2.212 7.548 2.212 9.142 0 14.307-7.721 13.995-14.646.962-.695 1.797-1.562 2.457-2.549z"/>
                </svg>
                <div className="absolute inset-0 glass rounded-2xl opacity-0 group-hover:opacity-100 transition-all duration-300 blur-sm"></div>
              </a>
              <a href="#" className="group p-3 glass rounded-2xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-110" aria-label="Follow us on Pinterest">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12.017 0C5.396 0 .029 5.367.029 11.987c0 5.079 3.158 9.417 7.618 11.174-.105-.949-.199-2.403.042-3.441.219-.937 1.407-5.965 1.407-5.965s-.359-.719-.359-1.782c0-1.668.967-2.914 2.171-2.914 1.023 0 1.518.769 1.518 1.69 0 1.029-.655 2.568-.994 3.995-.283 1.194.599 2.169 1.777 2.169 2.133 0 3.772-2.249 3.772-5.495 0-2.873-2.064-4.882-5.012-4.882-3.414 0-5.418 2.561-5.418 5.207 0 1.031.397 2.138.893 2.738a.36.36 0 01.083.345l-.333 1.36c-.053.22-.174.267-.402.161-1.499-.698-2.436-2.889-2.436-4.649 0-3.785 2.75-7.262 7.929-7.262 4.163 0 7.398 2.967 7.398 6.931 0 4.136-2.607 7.464-6.227 7.464-1.216 0-2.357-.631-2.75-1.378l-.748 2.853c-.271 1.043-1.002 2.35-1.492 3.146C9.57 23.812 10.763 24.009 12.017 24c6.624 0 11.99-5.367 11.99-11.987C24.007 5.367 18.641.001.017 0z"/>
                </svg>
                <div className="absolute inset-0 glass rounded-2xl opacity-0 group-hover:opacity-100 transition-all duration-300 blur-sm"></div>
              </a>
              <a href="#" className="group p-3 glass rounded-2xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-110" aria-label="Follow us on Pinterest">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M22.23 0H1.77C.8 0 0 .77 0 1.72v20.56C0 23.23.8 24 1.77 24h20.46c.98 0 1.77-.77 1.77-1.72V1.72C24 .77 23.2 0 22.23 0zM7.27 20.1H3.65V9.24h3.62V20.1zM5.47 7.76h-.03c-1.22 0-2-.83-2-1.87 0-1.06.8-1.87 2.05-1.87 1.24 0 2 .8 2.02 1.87 0 1.04-.78 1.87-2.05 1.87zM20.34 20.1h-3.63v-5.8c0-1.45-.52-2.45-1.83-2.45-1 0-1.6.67-1.87 1.32-.1.23-.11.55-.11.88v6.05H9.28s.05-9.82 0-10.84h3.63v1.54a3.6 3.6 0 0 1 3.26-1.8c2.37 0 4.15 1.55 4.15 4.9v6.2h.02z"/>
                </svg>
                <div className="absolute inset-0 glass rounded-2xl opacity-0 group-hover:opacity-100 transition-all duration-300 blur-sm"></div>
              </a>
              <a href="#" className="group p-3 glass rounded-2xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-110" aria-label="Follow us on GitHub">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12.5.75C6.146.75 1 5.896 1 12.25c0 5.089 3.292 9.387 7.863 10.956.575-.105 1.575-.56 1.575-1.235 0-.608-.021-2.6-.021-4.706-3.21.7-3.883-1.373-3.883-1.373-.525-1.33-1.284-1.686-1.284-1.686-1.049-.717.079-.7.079-.7 1.16.082 1.77 1.192 1.77 1.192 1.03 1.767 2.701 1.257 3.36.961.104-.747.402-1.257.732-1.547-2.559-.29-5.25-1.279-5.25-5.69 0-1.257.45-2.285 1.193-3.09-.119-.29-.517-1.458.113-3.04 0 0 .963-.309 3.158 1.179a11.042 11.042 0 0 1 2.877-.387 11.048 11.048 0 0 1 2.877.387c2.195-1.488 3.158-1.179 3.158-1.179.63 1.582.232 2.75.113 3.04.743.805 1.193 1.833 1.193 3.09 0 4.423-2.696 5.398-5.262 5.685.413.357.781 1.058.781 2.135 0 1.544-.021 2.789-.021 3.166 0 .677.996 1.13 1.572 1.235 4.571-1.569 7.863-5.867 7.863-10.956C24 5.896 18.854.75 12.5.75z"/>
                </svg>
                <div className="absolute inset-0 glass rounded-2xl opacity-0 group-hover:opacity-100 transition-all duration-300 blur-sm"></div>
              </a>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
              <svg className="w-5 h-5 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
              <span>Quick Links</span>
            </h3>
            <ul className="space-y-3">
              <li>
                <Link to="/products" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>All Products</span>
                </Link>
              </li>
              <li>
                <Link to="/deals" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Hot Deals</span>
                </Link>
              </li>
              <li>
                <Link to="/categories" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Categories</span>
                </Link>
              </li>
              <li>
                <Link to="/brands" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Premium Brands</span>
                </Link>
              </li>
            </ul>
          </div>

          {/* Customer Support */}
          <div>
            <h3 className="text-xl font-bold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
              <svg className="w-5 h-5 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192L5.636 18.364M12 2.25a9.75 9.75 0 109.75 9.75A9.75 9.75 0 0012 2.25z" />
              </svg>
              <span>Support</span>
            </h3>
            <ul className="space-y-3">
              <li>
                <Link to="/contact" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Contact Us</span>
                </Link>
              </li>
              <li>
                <Link to="/faq" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>FAQ</span>
                </Link>
              </li>
              <li>
                <Link to="/shipping" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Shipping Info</span>
                </Link>
              </li>
              <li>
                <Link to="/returns" className="group flex items-center space-x-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300">
                  <svg className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-all duration-300" fill="currentColor" viewBox="0 0 8 8">
                    <circle cx="4" cy="4" r="3"/>
                  </svg>
                  <span>Returns & Warranty</span>
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Trust Badges & Payment Methods */}
        <div className="mt-16 pt-8 border-t border-white/10">
          <div className="flex flex-wrap justify-center items-center gap-8 mb-8">
            <div className="flex items-center space-x-2 text-[var(--text-secondary)]">
              <svg className="w-6 h-6 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.25-4.5a8.25 8.25 0 01-16.5 0 8.25 8.25 0 0116.5 0z" />
              </svg>
              <span className="font-medium">SSL Secured</span>
            </div>
            <div className="flex items-center space-x-2 text-[var(--text-secondary)]">
              <svg className="w-6 h-6 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
              <span className="font-medium">Free Shipping</span>
            </div>
            <div className="flex items-center space-x-2 text-[var(--text-secondary)]">
              <svg className="w-6 h-6 text-[var(--warning)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="font-medium">24/7 Support</span>
            </div>
            <div className="flex items-center space-x-2 text-[var(--text-secondary)]">
              <svg className="w-6 h-6 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="font-medium">90-Day Returns</span>
            </div>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="border-t border-white/10 mt-8 pt-8 flex flex-col md:flex-row justify-between items-center">
          <p className="text-[var(--text-secondary)] flex items-center space-x-2">
            <span>© 2024 TechNova.</span>
            <span className="text-[var(--accent-electric)]">●</span>
            <span>Crafted with premium technology.</span>
          </p>
          <div className="flex flex-wrap gap-6 mt-4 md:mt-0">
            <Link to="/privacy" className="text-[var(--text-secondary)] hover:text-[var(--accent-electric)] text-sm transition-colors duration-300">
              Privacy Policy
            </Link>
            <Link to="/terms" className="text-[var(--text-secondary)] hover:text-[var(--accent-electric)] text-sm transition-colors duration-300">
              Terms of Service
            </Link>
            <Link to="/cookies" className="text-[var(--text-secondary)] hover:text-[var(--accent-electric)] text-sm transition-colors duration-300">
              Cookie Policy
            </Link>
          </div>
        </div>

        {/* Back to Top Button */}
        <div className="absolute bottom-8 right-8">
          <button 
            onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
            className="group p-4 glass-dark rounded-2xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-110 border border-white/10"
          >
            <svg className="w-5 h-5 transform group-hover:-translate-y-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 11l5-5m0 0l5 5m-5-5v12" />
            </svg>
          </button>
        </div>
      </div>
    </footer>
  );
};

export default Footer;