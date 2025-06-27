// Comprehensive dummy data for retail system

export interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  salePrice?: number;
  onSale: boolean;
  discount?: number;
  category: string;
  subcategory: string;
  brand: string;
  sku: string;
  stock: number;
  images: string[];
  specifications: Record<string, string>;
  rating: number;
  reviewCount: number;
  tags: string[];
  featured: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description: string;
  image: string;
  parentId?: string;
  subcategories?: Category[];
}

export interface User {
  id: string;
  firstName: string;
  lastName: string;
  username: string;
  email: string;
  avatar?: string;
  roles: Role[];
  permissions: string[];
  profile: {
    phone?: string;
    dateOfBirth?: string;
    address?: Address;
    preferences: {
      newsletter: boolean;
      notifications: boolean;
      theme: 'light' | 'dark' | 'system';
    };
  };
  createdAt: string;
  lastLogin: string;
  isActive: boolean;
}

export interface Role {
  id: string;
  name: string;
  description: string;
  permissions: string[];
}

export interface Address {
  street: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
  isDefault?: boolean;
}

export interface Order {
  id: string;
  userId: string;
  items: OrderItem[];
  subtotal: number;
  tax: number;
  shipping: number;
  total: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  paymentStatus: 'pending' | 'paid' | 'failed' | 'refunded';
  paymentMethod: string;
  shippingAddress: Address;
  billingAddress: Address;
  trackingNumber?: string;
  createdAt: string;
  updatedAt: string;
}

export interface OrderItem {
  productId: string;
  productName: string;
  productImage: string;
  quantity: number;
  price: number;
  total: number;
}

// Tech product categories
export const categories: Category[] = [
  {
    id: '1',
    name: 'Smartphones',
    slug: 'smartphones',
    description: 'Latest smartphones with cutting-edge technology',
    image: 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'
  },
  {
    id: '2',
    name: 'Laptops',
    slug: 'laptops',
    description: 'High-performance laptops for work and gaming',
    image: 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400'
  },
  {
    id: '3',
    name: 'Gaming',
    slug: 'gaming',
    description: 'Gaming consoles, accessories, and peripherals',
    image: 'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=400'
  },
  {
    id: '4',
    name: 'Audio',
    slug: 'audio',
    description: 'Premium headphones, speakers, and audio equipment',
    image: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'
  },
  {
    id: '5',
    name: 'Wearables',
    slug: 'wearables',
    description: 'Smartwatches, fitness trackers, and wearable tech',
    image: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'
  },
  {
    id: '6',
    name: 'Accessories',
    slug: 'accessories',
    description: 'Tech accessories and peripherals',
    image: 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=400'
  }
];

// Sample products with high-quality tech items
export const products: Product[] = [
  {
    id: '1',
    name: 'iPhone 15 Pro Max',
    description: 'The most advanced iPhone ever with titanium design, A17 Pro chip, and revolutionary camera system.',
    price: 1199.99,
    salePrice: 1099.99,
    onSale: true,
    discount: 8,
    category: 'Smartphones',
    subcategory: 'Premium',
    brand: 'Apple',
    sku: 'IPH15PM-256-TB',
    stock: 25,
    images: [
      'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=500',
      'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500'
    ],
    specifications: {
      'Display': '6.7" Super Retina XDR',
      'Chip': 'A17 Pro',
      'Storage': '256GB',
      'Camera': '48MP Main + 12MP Ultra Wide + 12MP Telephoto',
      'Battery': 'Up to 29 hours video playback',
      'Material': 'Titanium'
    },
    rating: 4.8,
    reviewCount: 1247,
    tags: ['premium', 'flagship', 'titanium'],
    featured: true,
    createdAt: '2024-01-15T10:00:00Z',
    updatedAt: '2024-01-20T14:30:00Z'
  },
  {
    id: '2',
    name: 'MacBook Pro 16" M3 Max',
    description: 'Supercharged for pros with M3 Max chip, stunning Liquid Retina XDR display, and all-day battery life.',
    price: 3999.99,
    onSale: false,
    category: 'Laptops',
    subcategory: 'Professional',
    brand: 'Apple',
    sku: 'MBP16-M3MAX-1TB',
    stock: 12,
    images: [
      'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500',
      'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500'
    ],
    specifications: {
      'Display': '16.2" Liquid Retina XDR',
      'Chip': 'Apple M3 Max',
      'Memory': '36GB Unified Memory',
      'Storage': '1TB SSD',
      'Graphics': '40-core GPU',
      'Battery': 'Up to 22 hours'
    },
    rating: 4.9,
    reviewCount: 892,
    tags: ['professional', 'creative', 'performance'],
    featured: true,
    createdAt: '2024-01-10T09:00:00Z',
    updatedAt: '2024-01-18T16:45:00Z'
  },
  {
    id: '3',
    name: 'PlayStation 5 Digital Edition',
    description: 'Experience lightning-fast loading with an ultra-high speed SSD, deeper immersion with haptic feedback.',
    price: 399.99,
    salePrice: 349.99,
    onSale: true,
    discount: 13,
    category: 'Gaming',
    subcategory: 'Consoles',
    brand: 'Sony',
    sku: 'PS5-DE-825GB',
    stock: 8,
    images: [
      'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=500',
      'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=500'
    ],
    specifications: {
      'CPU': 'AMD Zen 2, 8 Cores',
      'GPU': 'AMD RDNA 2',
      'Memory': '16GB GDDR6',
      'Storage': '825GB SSD',
      'Ray Tracing': 'Hardware-accelerated',
      'Audio': '3D Audio Technology'
    },
    rating: 4.7,
    reviewCount: 2156,
    tags: ['gaming', 'console', 'next-gen'],
    featured: true,
    createdAt: '2024-01-05T11:30:00Z',
    updatedAt: '2024-01-22T13:15:00Z'
  },
  {
    id: '4',
    name: 'Sony WH-1000XM5',
    description: 'Industry-leading noise canceling headphones with exceptional sound quality and 30-hour battery life.',
    price: 399.99,
    onSale: false,
    category: 'Audio',
    subcategory: 'Headphones',
    brand: 'Sony',
    sku: 'WH1000XM5-B',
    stock: 34,
    images: [
      'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500',
      'https://images.unsplash.com/photo-1583394838336-acd977736f90?w=500'
    ],
    specifications: {
      'Driver': '30mm',
      'Noise Canceling': 'Industry-leading',
      'Battery': '30 hours with NC',
      'Connectivity': 'Bluetooth 5.2, NFC',
      'Quick Charge': '3 min = 3 hours',
      'Weight': '250g'
    },
    rating: 4.6,
    reviewCount: 1876,
    tags: ['premium', 'noise-canceling', 'wireless'],
    featured: false,
    createdAt: '2024-01-08T14:20:00Z',
    updatedAt: '2024-01-19T10:30:00Z'
  },
  {
    id: '5',
    name: 'Apple Watch Series 9',
    description: 'Your essential companion for healthy living with advanced health and fitness features.',
    price: 399.99,
    salePrice: 329.99,
    onSale: true,
    discount: 18,
    category: 'Wearables',
    subcategory: 'Smartwatches',
    brand: 'Apple',
    sku: 'AWS9-45MM-GPS',
    stock: 47,
    images: [
      'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500',
      'https://images.unsplash.com/photo-1510017803434-a899398421b3?w=500'
    ],
    specifications: {
      'Display': '45mm Always-On Retina',
      'Chip': 'S9 SiP',
      'Health': 'ECG, Blood Oxygen, Heart Rate',
      'Fitness': 'GPS, Workout Detection',
      'Battery': 'Up to 18 hours',
      'Water Resistance': '50 meters'
    },
    rating: 4.5,
    reviewCount: 967,
    tags: ['health', 'fitness', 'smartwatch'],
    featured: true,
    createdAt: '2024-01-12T08:45:00Z',
    updatedAt: '2024-01-21T12:00:00Z'
  },
  {
    id: '6',
    name: 'Samsung Galaxy S24 Ultra',
    description: 'Ultimate Galaxy experience with S Pen, 200MP camera, and Galaxy AI features.',
    price: 1299.99,
    onSale: false,
    category: 'Smartphones',
    subcategory: 'Premium',
    brand: 'Samsung',
    sku: 'SGS24U-512-TB',
    stock: 19,
    images: [
      'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=500',
      'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500'
    ],
    specifications: {
      'Display': '6.8" Dynamic AMOLED 2X',
      'Processor': 'Snapdragon 8 Gen 3',
      'Storage': '512GB',
      'Camera': '200MP + 50MP + 12MP + 10MP',
      'Battery': '5000mAh',
      'S Pen': 'Built-in'
    },
    rating: 4.7,
    reviewCount: 834,
    tags: ['premium', 's-pen', 'camera'],
    featured: false,
    createdAt: '2024-01-03T16:30:00Z',
    updatedAt: '2024-01-17T09:15:00Z'
  },
  // Add more products...
  {
    id: '7',
    name: 'Dell XPS 13 Plus',
    description: 'Ultra-premium laptop with InfinityEdge display and exceptional performance in a compact design.',
    price: 1399.99,
    salePrice: 1199.99,
    onSale: true,
    discount: 14,
    category: 'Laptops',
    subcategory: 'Ultrabooks',
    brand: 'Dell',
    sku: 'XPS13P-I7-512',
    stock: 15,
    images: [
      'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=500',
      'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500'
    ],
    specifications: {
      'Display': '13.4" OLED InfinityEdge',
      'Processor': 'Intel Core i7-1360P',
      'Memory': '16GB LPDDR5',
      'Storage': '512GB SSD',
      'Graphics': 'Intel Iris Xe',
      'Weight': '2.73 lbs'
    },
    rating: 4.4,
    reviewCount: 567,
    tags: ['ultrabook', 'portable', 'oled'],
    featured: false,
    createdAt: '2024-01-07T11:15:00Z',
    updatedAt: '2024-01-20T15:45:00Z'
  },
  {
    id: '8',
    name: 'Xbox Series X',
    description: 'The most powerful Xbox ever with 12 teraflops of processing power and 4K gaming.',
    price: 499.99,
    onSale: false,
    category: 'Gaming',
    subcategory: 'Consoles',
    brand: 'Microsoft',
    sku: 'XSX-1TB-BLK',
    stock: 22,
    images: [
      'https://images.unsplash.com/photo-1621259182978-fbf93132d53d?w=500',
      'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=500'
    ],
    specifications: {
      'CPU': 'AMD Zen 2, 8 Cores',
      'GPU': '12 teraflops RDNA 2',
      'Memory': '16GB GDDR6',
      'Storage': '1TB NVMe SSD',
      'Resolution': 'Up to 4K 120fps',
      'Backwards Compatible': 'Yes'
    },
    rating: 4.6,
    reviewCount: 1543,
    tags: ['gaming', 'console', '4k'],
    featured: false,
    createdAt: '2024-01-02T13:30:00Z',
    updatedAt: '2024-01-16T11:20:00Z'
  }
];

// User roles
export const roles: Role[] = [
  {
    id: '1',
    name: 'admin',
    description: 'Full system access',
    permissions: ['*']
  },
  {
    id: '2',
    name: 'manager',
    description: 'Store management access',
    permissions: ['products:read', 'products:write', 'orders:read', 'orders:write', 'customers:read']
  },
  {
    id: '3',
    name: 'customer',
    description: 'Customer access',
    permissions: ['profile:read', 'profile:write', 'orders:read']
  }
];

// Sample users
export const users: User[] = [
  {
    id: '1',
    firstName: 'Admin',
    lastName: 'User',
    username: 'admin',
    email: 'admin@technova.com',
    avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150',
    roles: [roles[0]],
    permissions: ['*'],
    profile: {
      phone: '+1-555-0100',
      address: {
        street: '123 Tech Street',
        city: 'San Francisco',
        state: 'CA',
        zipCode: '94105',
        country: 'USA',
        isDefault: true
      },
      preferences: {
        newsletter: true,
        notifications: true,
        theme: 'dark'
      }
    },
    createdAt: '2023-12-01T10:00:00Z',
    lastLogin: '2024-01-22T14:30:00Z',
    isActive: true
  },
  {
    id: '2',
    firstName: 'John',
    lastName: 'Doe',
    username: 'johndoe',
    email: 'user@example.com',
    avatar: 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150',
    roles: [roles[2]],
    permissions: ['profile:read', 'profile:write', 'orders:read'],
    profile: {
      phone: '+1-555-0101',
      dateOfBirth: '1990-05-15',
      address: {
        street: '456 Customer Ave',
        city: 'New York',
        state: 'NY',
        zipCode: '10001',
        country: 'USA',
        isDefault: true
      },
      preferences: {
        newsletter: false,
        notifications: true,
        theme: 'system'
      }
    },
    createdAt: '2024-01-10T09:15:00Z',
    lastLogin: '2024-01-22T12:45:00Z',
    isActive: true
  }
];

// Sample orders
export const orders: Order[] = [
  {
    id: 'ORD-001',
    userId: '2',
    items: [
      {
        productId: '1',
        productName: 'iPhone 15 Pro Max',
        productImage: 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=150',
        quantity: 1,
        price: 1099.99,
        total: 1099.99
      },
      {
        productId: '5',
        productName: 'Apple Watch Series 9',
        productImage: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=150',
        quantity: 1,
        price: 329.99,
        total: 329.99
      }
    ],
    subtotal: 1429.98,
    tax: 114.40,
    shipping: 0,
    total: 1544.38,
    status: 'delivered',
    paymentStatus: 'paid',
    paymentMethod: 'Credit Card',
    shippingAddress: {
      street: '456 Customer Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'USA'
    },
    billingAddress: {
      street: '456 Customer Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'USA'
    },
    trackingNumber: 'TRK123456789',
    createdAt: '2024-01-15T10:30:00Z',
    updatedAt: '2024-01-20T16:45:00Z'
  },
  {
    id: 'ORD-002',
    userId: '2',
    items: [
      {
        productId: '4',
        productName: 'Sony WH-1000XM5',
        productImage: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=150',
        quantity: 1,
        price: 399.99,
        total: 399.99
      }
    ],
    subtotal: 399.99,
    tax: 32.00,
    shipping: 9.99,
    total: 441.98,
    status: 'processing',
    paymentStatus: 'paid',
    paymentMethod: 'PayPal',
    shippingAddress: {
      street: '456 Customer Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'USA'
    },
    billingAddress: {
      street: '456 Customer Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'USA'
    },
    createdAt: '2024-01-20T14:15:00Z',
    updatedAt: '2024-01-21T09:30:00Z'
  }
];

// Analytics data
export const analyticsData = {
  revenue: {
    thisMonth: 125840.50,
    lastMonth: 98640.25,
    change: 27.6
  },
  orders: {
    thisMonth: 342,
    lastMonth: 287,
    change: 19.2
  },
  customers: {
    total: 2847,
    new: 124,
    change: 8.7
  },
  products: {
    total: 1245,
    outOfStock: 23,
    lowStock: 67
  },
  topProducts: products.slice(0, 5).map(p => ({
    id: p.id,
    name: p.name,
    sales: Math.floor(Math.random() * 100) + 20,
    revenue: Math.floor(Math.random() * 10000) + 5000
  })),
  salesByCategory: categories.map(c => ({
    name: c.name,
    value: Math.floor(Math.random() * 20000) + 5000
  })),
  recentOrders: orders.slice(0, 10)
};

// Export featured products for home page
export const getFeaturedProducts = (): Product[] => {
  return products.filter(p => p.featured);
};

// Export all products
export const getAllProducts = (): Product[] => {
  return products;
};

// Get products by category
export const getProductsByCategory = (categorySlug: string): Product[] => {
  return products.filter(p => p.category.toLowerCase() === categorySlug.toLowerCase());
};

// Get product by ID
export const getProductById = (id: string): Product | undefined => {
  return products.find(p => p.id === id);
};

// Get user by email (for login)
export const getUserByEmail = (email: string): User | undefined => {
  return users.find(u => u.email === email);
};

// Get orders by user ID
export const getOrdersByUserId = (userId: string): Order[] => {
  return orders.filter(o => o.userId === userId);
};