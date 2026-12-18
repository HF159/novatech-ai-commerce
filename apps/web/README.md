# 🛍️ NovaTech E-Commerce Platform - Frontend
> Modern React-based e-commerce web application with AI-powered shopping assistance

[![React](https://img.shields.io/badge/React-19.1.0-61DAFB?style=for-the-badge&logo=react)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.8.3-3178C6?style=for-the-badge&logo=typescript)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-7.0.0-646CFF?style=for-the-badge&logo=vite)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4.17-38B2AC?style=for-the-badge&logo=tailwind-css)](https://tailwindcss.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

## 🎥 Live Demo
[![🎬 Watch Demo - React Web App](https://img.shields.io/badge/▶️%20Watch%20Demo-React%20Web%20App-red?style=for-the-badge&logo=youtube)](YOUR_REACT_DEMO_YOUTUBE_LINK_HERE)

*🎓 University Graduation Project - Final Year Computer Science*

---

## ✨ Key Features

### 🛒 **Core E-Commerce**
- 🏪 **Product Catalog** - Advanced filtering, search, and category navigation
- 🛍️ **Smart Shopping Cart** - Real-time cart management with persistent storage
- ❤️ **Wishlist System** - Save favorites with one-click cart migration
- 📦 **Order Management** - Complete order lifecycle tracking
- 👤 **User Profiles** - Account management and order history
- 🔐 **Secure Authentication** - JWT-based auth with Laravel Sanctum

### 🤖 **AI-Powered Experience**
- 💬 **Nova AI Chat Widget** - Intelligent shopping assistant
- 🎯 **Product Recommendations** - AI-driven personalized suggestions
- 🔍 **Smart Search** - Enhanced product discovery
- 📈 **Real-time Stock Notifications** - Live inventory updates
- 🎨 **Proactive Engagement** - Context-aware assistance

### 👨‍💼 **Admin Dashboard**
- 📊 **Analytics Dashboard** - Sales, revenue, and customer metrics
- 📋 **Product Management** - CRUD operations with image uploads
- 🛒 **Order Administration** - Status updates and fulfillment
- 👥 **User Management** - Customer accounts and roles
- 📈 **Business Intelligence** - Performance insights and reports

### 🎨 **Modern UI/UX**
- ⚡ **Lightning Fast** - Vite build system with lazy loading
- 📱 **Fully Responsive** - Mobile-first design approach
- 🌙 **Modern Design** - Clean, professional interface
- ♿ **Accessible** - WCAG compliant components
- 🎭 **Smooth Animations** - Framer Motion integration

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    NovaTech Ecosystem                       │
├─────────────────────────────────────────────────────────────┤
│  🌐 React Frontend     📱 Flutter Mobile     🤖 AI Service  │
│  (Customer Portal)     (Business App)       (FastAPI)       │
│         │                     │                   │         │
│         └─────────────────────┼───────────────────┘         │
│                               │                             │
│              📊 Laravel Backend API (PHP)                   │
│              (Authentication & E-commerce Logic)            │
└─────────────────────────────────────────────────────────────┘
```

**This Frontend Connects To:**
- 🚀 **Laravel API** (`../backend/`) - Authentication, products, orders
- 🤖 **FastAPI Service** (`../fastapi-ecomm/`) - AI chat and recommendations  
- 📱 **Flutter Mobile** (`../myapp/`) - Shared customer data

---

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+** & **npm/yarn**
- **Laravel Backend** running on `http://localhost:8000`
- **FastAPI AI Service** running on `http://localhost:3001`

### 1. Clone & Install
```bash
# Navigate to React frontend
cd final-project

# Install dependencies
npm install
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Configure your environment
nano .env
```

**Required Environment Variables:**
```env
# API Endpoints
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_URL=ws://localhost:3001

# Nova AI Configuration  
VITE_NOVA_AI_ENABLED=true
VITE_NOVA_AI_PROACTIVE_DELAY=30
VITE_NOVA_AI_MAX_RETRIES=3
VITE_NOVA_AI_RECONNECT_DELAY=5000

# Branding
VITE_NOVA_AI_PRIMARY_COLOR=#3B82F6
VITE_NOVA_AI_SECONDARY_COLOR=#1E40AF
VITE_NOVA_AI_COMPANY_NAME=NovaTech
```

### 3. Start Development Server
```bash
# Start React development server
npm run dev

# Access application
open http://localhost:5173
```

### 4. Build for Production
```bash
# Create production build
npm run build

# Preview production build
npm run preview
```

---

## 🛠️ Tech Stack

### **Core Framework**
- ⚛️ **React 19.1.0** - Latest React with concurrent features
- 🔷 **TypeScript 5.8.3** - Type safety and developer experience
- ⚡ **Vite 7.0.0** - Next-generation build tool
- 🎨 **Tailwind CSS 3.4.17** - Utility-first CSS framework

### **State Management & Routing**
- 🗃️ **Redux Toolkit** - Predictable state management
- 🧭 **React Router 7.6.2** - Declarative routing
- 🔄 **React Redux 9.2.0** - React-Redux bindings

### **Networking & API**
- 🌐 **Axios** - HTTP client with interceptors
- 🔌 **WebSocket** - Real-time AI chat communication
- 🔐 **JWT Authentication** - Secure token-based auth

### **UI/UX Enhancement**
- 🎭 **Framer Motion** - Smooth animations and transitions
- 📅 **date-fns** - Modern date utility library
- 📝 **Tailwind Forms** - Beautiful form components

### **Development Tools**
- 🔍 **ESLint** - Code linting and quality
- 📏 **TypeScript ESLint** - TypeScript-specific rules
- 🎯 **Vite React Plugin** - Hot module replacement

---

## 📁 Project Structure

```
src/
├── components/           # Reusable UI components
│   ├── admin/           # Admin dashboard components
│   ├── ai-widget/       # Nova AI chat widget
│   ├── auth/            # Authentication forms
│   ├── cart/            # Shopping cart components
│   ├── header/          # Navigation header
│   ├── home/            # Homepage sections
│   ├── products/        # Product catalog components
│   ├── profile/         # User profile management
│   ├── shared/          # Common UI components
│   └── wishlist/        # Wishlist functionality
├── hooks/               # Custom React hooks
├── pages/               # Page-level components
├── services/            # API integration services
├── store/               # Redux store and slices
├── types/               # TypeScript type definitions
├── utils/               # Utility functions
└── main.tsx            # Application entry point
```

---

## 🔑 Key Components

### 🤖 **Nova AI Widget**
```typescript
// Intelligent shopping assistant with proactive engagement
<NovaAIWidget
  position="bottom-right"
  theme="auto"
  proactiveEngagement={{
    enabled: true,
    delaySeconds: 30,
    message: "Hi! I'm your AI shopping assistant."
  }}
/>
```

### 🛒 **Shopping Cart**
- Real-time cart synchronization
- Persistent storage across sessions
- Coupon and discount application
- Guest checkout support

### 🔐 **Authentication Flow**
- JWT token management
- Automatic token refresh
- Role-based access control
- Secure logout handling

### 📊 **Admin Dashboard**
- Real-time sales analytics
- Product management interface
- Order fulfillment system
- Customer management

---

## 🌐 API Integration

### **Laravel Backend Integration**
```typescript
// Service configuration
const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
});
```

**Key API Endpoints:**
- `POST /auth/login` - User authentication
- `GET /products` - Product catalog
- `POST /cart` - Cart management  
- `GET /orders` - Order history
- `GET /admin/dashboard/stats` - Admin analytics

### **FastAPI AI Service Integration**
```typescript
// WebSocket connection for real-time AI chat
const wsUrl = 'ws://localhost:3001/ws/chat';
const socket = new WebSocket(wsUrl);
```

---

## 🧪 Testing & Development

### **Development Commands**
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Run linting
npm run lint

# Preview production build
npm run preview
```

### **Code Quality**
- ✅ **ESLint** - Comprehensive code linting
- ✅ **TypeScript** - Full type checking
- ✅ **Modern React** - Latest React patterns
- ✅ **Responsive Design** - Mobile-first approach

---

## 🔧 Configuration

### **Customizing Nova AI Widget**
```env
# AI Widget Settings
VITE_NOVA_AI_ENABLED=true
VITE_NOVA_AI_PROACTIVE_DELAY=30
VITE_NOVA_AI_PRIMARY_COLOR=#3B82F6
```

### **API Configuration**
```env
# Backend Services
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_URL=ws://localhost:3001
```

---

## 📚 Related Projects

This React frontend is part of the **NovaTech E-Commerce Ecosystem**:

- 🚀 **[Laravel Backend](../backend/)** - REST API and admin dashboard
- 🤖 **[FastAPI AI Service](../fastapi-ecomm/)** - AI chat and recommendations
- 📱 **[Flutter Mobile App](../myapp/)** - Business intelligence mobile app

---

## 🤝 Contributing

This is a university graduation project, but contributions and suggestions are welcome!

### **Development Setup**
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with proper TypeScript types
4. Test your changes thoroughly
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### **Code Standards**
- Use TypeScript for all new components
- Follow existing component structure
- Maintain responsive design principles
- Add proper error handling
- Update documentation as needed

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍🎓 Academic Project

**NovaTech E-Commerce Platform**  
*Final Year Computer Science Project*  
*University Graduation Project - 2024*

**Features Implemented:**
- ✅ Modern React architecture with TypeScript
- ✅ AI-powered shopping assistance  
- ✅ Complete e-commerce functionality
- ✅ Admin dashboard and analytics
- ✅ Real-time features and notifications
- ✅ Responsive design and accessibility

---

**🚀 Ready to explore the future of AI-powered e-commerce!**
