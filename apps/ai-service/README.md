# 🤖 NovaTech AI Service

> Part of the [NovaTech monorepo](../../README.md). The fastest way to run everything is `make up` from the repo root.
> Advanced AI microservice powering intelligent chat assistance and business intelligence

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python)](https://python.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?style=for-the-badge&logo=mongodb)](https://mongodb.com/)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.0-008CC1?style=for-the-badge&logo=neo4j)](https://neo4j.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

*🎓 University Graduation Project - Final Year Computer Science*

---

## ✨ AI-Powered Features

### 🛒 **Customer AI Assistant**
- 💬 **Real-time Chat** - Intelligent product recommendations and support
- 🛍️ **Personalized Shopping** - Graph-based similarity analysis
- 📱 **WebSocket Integration** - Live chat with instant responses
- 🎯 **Smart Search** - AI-powered product discovery
- 🤖 **Proactive Engagement** - Context-aware shopping assistance

### 🎙️ **Business Intelligence Voice Assistant**
- 🗣️ **Speech-to-Speech Analytics** - Voice queries with audio responses
- 📊 **Advanced Analytics** - Sales forecasting and customer insights
- 📈 **Real-time Dashboards** - Performance metrics and KPIs
- 🔮 **ML Forecasting** - Predictive analytics for inventory
- 📱 **Flutter Integration** - Mobile business intelligence

### 🚀 **Enterprise Architecture**
- 🔐 **Secure Authentication** - JWT integration with Laravel backend
- ⚡ **High Performance** - Rate limiting, caching, monitoring
- 🧪 **Tested** - pytest suite run in CI on every push
- 🌐 **WebSocket Support** - Real-time bidirectional communication

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    NovaTech AI Service                      │
├─────────────────────────────────────────────────────────────┤
│  🌐 React Widget      📱 Flutter Mobile                     │
│  (Customer Chat)      (Business Voice)                      │
│         │                     │                            │
│         └─────────────────────┼────────────────────────────┤
│                               │                            │
│              🤖 FastAPI AI Service (Python)                │
│              ├── Customer Chat Intelligence                │
│              ├── Business Voice Analytics                  │
│              └── Graph-based Recommendations              │
│                               │                            │
│  ┌─────────────────────────────┼─────────────────────────┐  │
│  │                             │                         │  │
│  🗄️ MongoDB          🕸️ Neo4j            ⚡ Redis        │
│  (Chat History)     (Product Graph)    (Cache Layer)      │
└─────────────────────────────────────────────────────────────┘
```

**Connected Services:**
- 🚀 **Laravel API** (`../backend/`) - Product data and authentication
- 🌐 **React Frontend** (`../final-project/`) - Customer chat widget
- 📱 **Flutter Mobile** (`../myapp/`) - Business voice interface

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+** with pip
- **OpenAI API Key** for AI functionality
- **MongoDB 7.0+** - Chat data storage
- **Neo4j 5.0+** - Graph-based recommendations
- **Redis 7.0+** - Caching and rate limiting

### 1. Clone & Setup
```bash
# Navigate to AI service directory
cd apps/ai-service

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Configure your environment
nano .env
```

**Required Environment Variables:**
```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_VOICE_MODEL=tts-1-hd

# Service Integration
LARAVEL_BASE_URL=http://localhost:8000
JWT_SECRET_KEY=shared-jwt-secret-with-laravel

# Database Configuration
MONGODB_URL=mongodb://localhost:27017/novatech_ai
NEO4J_URL=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-neo4j-password
REDIS_URL=redis://localhost:6379

# Application Settings
SECRET_KEY=your-secret-key
ENVIRONMENT=development
DEBUG=true
```

### 3. Database Setup
```bash
# Start your local databases first:
# - MongoDB on port 27017
# - Neo4j on port 7687  
# - Redis on port 6379

# Initialize databases with sample data
python scripts/setup_databases.py

# Verify database connections
python scripts/test_connections.py
```

### 4. Start the AI Service
```bash
# Start FastAPI development server
uvicorn app.main:app --host 0.0.0.0 --port 3001 --reload

# Service will be available at:
# - API: http://localhost:3001
# - Docs: http://localhost:3001/docs
# - WebSocket: ws://localhost:3001/ws/chat
```

### 5. Verify Installation
```bash
# Test API health
curl http://localhost:3001/health

# Test AI chat endpoint
curl -X POST http://localhost:3001/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello AI assistant!"}'

# View interactive API documentation
open http://localhost:3001/docs
```

---

## 🛠️ Tech Stack

### **Core Framework**
- 🐍 **FastAPI 0.104** - Modern async Python web framework
- 🔷 **Python 3.11+** - Latest Python with async/await support
- ⚡ **Uvicorn** - High-performance ASGI server
- 🌐 **WebSockets** - Real-time bidirectional communication

### **AI & Machine Learning**
- 🤖 **OpenAI GPT-4** - Advanced language model for conversations
- 🗣️ **OpenAI TTS/Whisper** - Text-to-speech and speech-to-text
- 🧠 **Graph Neural Networks** - Product recommendation algorithms
- 📊 **Predictive Analytics** - Sales forecasting and insights

### **Databases & Storage**
- 🗄️ **MongoDB 7.0** - Document store for chat history
- 🕸️ **Neo4j 5.0** - Graph database for recommendations
- ⚡ **Redis 7.0** - Caching and rate limiting
- 🔍 **Full-text Search** - Advanced product search

### **Integration & Security**
- 🔐 **JWT Authentication** - Secure token-based auth
- 🌐 **CORS Support** - Cross-origin resource sharing
- 📡 **Rate Limiting** - API protection and throttling
- 🔒 **Input Validation** - Pydantic data models

---

## 📁 Project Structure

```
app/
├── api/v1/                  # API endpoints
│   ├── auth.py             # Authentication endpoints
│   ├── chat.py             # Customer chat AI
│   ├── voice.py            # Voice processing
│   ├── business_ai.py      # Business intelligence
│   └── recommendations.py  # Product recommendations
├── core/                   # Core functionality
│   ├── auth.py            # JWT authentication
│   ├── middleware.py      # Request middleware
│   └── websocket_manager.py # WebSocket handling
├── models/                 # Pydantic data models
│   ├── conversation.py    # Chat models
│   ├── user.py           # User models
│   └── ai_actions.py     # AI action models
├── services/              # Business logic
│   ├── ai_service.py     # OpenAI integration
│   ├── voice_service.py  # Voice processing
│   ├── memory_service.py # Conversation memory
│   └── recommendation_engine.py # ML recommendations
├── database/              # Database operations
│   ├── mongodb.py        # MongoDB client
│   └── neo4j_db.py       # Neo4j operations
└── main.py               # FastAPI application
```

---

## 🌐 API Endpoints

### **🤖 Customer AI Chat**
```
POST /api/v1/chat/message          # Send chat message
GET  /api/v1/chat/history          # Get conversation history
POST /api/v1/chat/feedback         # Rate AI response
WS   /ws/chat                      # WebSocket chat connection
```

### **🎙️ Business Voice Intelligence**
```
POST /api/v1/voice/query           # Voice business query
POST /api/v1/voice/upload          # Upload audio file
GET  /api/v1/voice/history         # Voice query history
POST /api/v1/business/analytics    # Get business insights
```

### **🎯 AI Recommendations**
```
GET  /api/v1/recommendations/user/{id}     # User-based recommendations
GET  /api/v1/recommendations/product/{id}  # Product similarities
POST /api/v1/recommendations/feedback      # Recommendation feedback
```

### **🔐 Authentication & Health**
```
POST /api/v1/auth/verify           # Verify JWT token
GET  /health                       # Service health check
GET  /docs                         # Interactive API docs
```

---

## 🧪 Testing & Development

### **Development Commands**
```bash
# Start development server
uvicorn app.main:app --host 0.0.0.0 --port 3001 --reload

# Run tests with coverage
pytest tests/ --cov=app --cov-report=html

# Code quality checks
flake8 app/
black app/
mypy app/

# Database operations
python scripts/setup_databases.py
python scripts/test_connections.py
```

### **Testing Suite**
```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/test_api_endpoints.py     # API tests
pytest tests/test_ai_service.py        # AI functionality
pytest tests/test_websocket.py         # WebSocket tests
pytest tests/test_integration.py       # Integration tests

# View test coverage
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

---

## 📚 Integration & Ecosystem

This AI service is the intelligence layer of the **NovaTech E-Commerce Ecosystem**:

### **🌐 React Frontend Integration** (`../final-project/`)
- **WebSocket Connection**: Real-time chat widget
- **Product Recommendations**: AI-driven suggestions
- **Smart Search**: Enhanced product discovery
- **Proactive Engagement**: Context-aware assistance

### **📱 Flutter Mobile Integration** (`../myapp/`)
- **Voice Business Intelligence**: Speech-to-speech analytics
- **Mobile Notifications**: Real-time business alerts
- **Offline Support**: Local conversation caching
- **Audio Processing**: Voice command handling

### **🚀 Laravel Backend Integration** (`../backend/`)
- **JWT Authentication**: Shared user sessions
- **Product Data**: Real-time catalog access
- **Order Context**: Purchase history analysis
- **User Preferences**: Personalization data

---

## 🔧 Configuration

### **AI Model Configuration**
```env
# OpenAI Models
OPENAI_MODEL=gpt-4-turbo-preview        # Chat conversations
OPENAI_VOICE_MODEL=tts-1-hd             # Text-to-speech
OPENAI_WHISPER_MODEL=whisper-1          # Speech-to-text

# AI Behavior
MAX_CONVERSATION_HISTORY=15             # Context window
AI_RESPONSE_TEMPERATURE=0.7             # Creativity level
PROACTIVE_ENGAGEMENT_DELAY=30           # Seconds before proactive chat
```

### **Performance Configuration**
```env
# Rate Limiting
RATE_LIMIT_PER_MINUTE=60               # General API calls
AI_RATE_LIMIT_PER_MINUTE=10            # AI service calls
VOICE_RATE_LIMIT_PER_MINUTE=5          # Voice processing

# Caching
REDIS_CACHE_TTL=3600                   # Cache expiration (seconds)
CONVERSATION_CACHE_SIZE=1000           # Max cached conversations
```

---

## 🤝 Contributing

This is a university graduation project showcasing modern AI and microservice architecture.

### **Development Standards**
- **Type Hints** - Full Python type annotations
- **Async/Await** - Modern async Python patterns
- **Pydantic Models** - Data validation and serialization
- **OpenAPI/Swagger** - Comprehensive API documentation
- **pytest** - Test-driven development

### **Code Quality**
```bash
# Format code
black app/

# Type checking
mypy app/

# Linting
flake8 app/

# Security checks
bandit -r app/
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../../LICENSE) file for details.

---

## 👨‍🎓 Academic Achievement

**NovaTech AI Service**  
*Final Year Computer Science Project*  
*University Graduation Project - 2024*

**Technical Implementation:**
- ✅ **Dual AI Architecture** - Customer chat + Business intelligence
- ✅ **Modern Python Stack** - FastAPI, async/await, type hints
- ✅ **Graph-based ML** - Neo4j product recommendations
- ✅ **Real-time Communication** - WebSocket chat and voice processing
- ✅ **Enterprise Integration** - JWT auth, rate limiting, monitoring
- ✅ **Production Architecture** - Scalable microservice design

**🎯 Demonstrates expertise in AI/ML integration, modern Python development, and microservice architecture.**

---

**🤖 Powering intelligent commerce with cutting-edge AI technology!**