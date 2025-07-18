# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an AI-powered ecommerce extension system that integrates with existing Laravel v12 ecommerce platforms to provide intelligent customer assistance and business analytics through dual AI agents. The system leverages existing 69+ Laravel API endpoints while adding sophisticated AI capabilities through a microservices architecture.

**Core Value Proposition**: Transform any Laravel-based ecommerce store into an AI-enhanced platform that increases customer engagement, improves conversion rates, and provides data-driven business insights.

## System Architecture

### Dual AI System
1. **Customer AI Assistant**: Real-time WebSocket-based chat widget for React frontends
2. **Business Intelligence AI**: Voice-powered analytics and insights for Flutter mobile apps

### Data Flow Architecture
```
React Frontend (Customer Interface) → FastAPI AI Service → Laravel API
Mobile App (Business AI) → FastAPI AI Service → Laravel API

FastAPI AI Service connects to:
├── OpenAI GPT-4 (Brain AI with Function Calling)
├── MongoDB (Chat History, User Profiles, Events)
└── Neo4j (Interest Graph, Relationships)
```

### Technology Stack
- **Framework**: FastAPI with async/await support
- **AI**: OpenAI GPT-4 with function calling
- **Real-time**: WebSockets for chat communication
- **Databases**: 
  - MongoDB (conversations, user profiles)
  - Neo4j (interest graphs, relationships)
  - PostgreSQL (existing Laravel data)
- **Integration**: Laravel v12 API via HTTP client
- **Authentication**: JWT token sharing with Laravel
- **Voice**: OpenAI Whisper (STT) + TTS for mobile app

## Common Development Commands

### Environment Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r documentation/requirements_txt.txt

# Environment configuration
cp .env.example .env
# Edit .env with your configuration

# Database setup
python scripts/setup_databases.py
```

### Development Server
```bash
# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8003

# Run with specific configuration
python -m app.main

# Health check
curl http://localhost:8003/health
```

### Testing
```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/test_websocket.py
pytest tests/test_ai_service.py
pytest tests/test_integration.py

# Run with coverage
pytest --cov=app tests/
```

### Code Quality
```bash
# Format code
black .
isort .

# Lint code
flake8 .
mypy .
```

### Database Operations
```bash
# Database initialization
python scripts/setup_databases.py

# Sample data seeding
python scripts/seed_data.py

# Run migrations
python scripts/run_migrations.py
```

### Docker Deployment
```bash
# Build Docker image
docker build -t ai-ecommerce-service .

# Run with docker-compose
docker-compose up -d
```

## Detailed Architecture Components

### File Structure
```
app/
├── main.py                          # FastAPI application entry point
├── config/
│   ├── settings.py                  # Environment variables and configuration
│   └── database.py                  # Database connection configurations
├── core/
│   ├── auth.py                      # JWT authentication handling
│   ├── websocket_manager.py         # WebSocket connection management
│   └── error_handler.py             # Global error handling
├── models/
│   ├── user.py                      # User data models
│   ├── conversation.py              # Chat conversation models
│   ├── business.py                  # Business intelligence models
│   └── neo4j_models.py              # Neo4j graph models
├── services/
│   ├── ai_service.py                # OpenAI integration and AI processing
│   ├── laravel_integration.py       # Laravel API integration functions
│   ├── recommendation_engine.py     # Product recommendation logic
│   ├── business_intelligence.py     # Business analytics and insights
│   └── voice_assistant.py           # Voice processing for mobile app
├── database/
│   ├── mongodb.py                   # MongoDB connection and operations
│   ├── neo4j_db.py                  # Neo4j connection and operations
│   └── migrations/                  # Database migration scripts
├── api/
│   ├── websocket/
│   │   └── chat.py                  # WebSocket endpoints for real-time chat
│   ├── v1/
│   │   ├── auth.py                  # Authentication endpoints
│   │   ├── chat.py                  # Chat REST API endpoints
│   │   ├── business.py              # Business intelligence endpoints
│   │   ├── recommendations.py       # Product recommendation endpoints
│   │   └── voice.py                 # Voice assistant endpoints
│   └── deps.py                      # API dependencies (auth, db connections)
├── utils/
│   ├── constants.py                 # Application constants
│   ├── helpers.py                   # Utility functions
│   └── validators.py                # Input validation functions
└── middleware/
    ├── cors.py                      # CORS middleware
    ├── rate_limiting.py             # Rate limiting middleware
    └── logging.py                   # Request logging middleware
```

## Laravel Integration Patterns

### Key Laravel API Endpoints Used
```bash
# Authentication & User Data
GET    /api/auth/user              # User profile for AI personalization
PUT    /api/auth/profile           # Profile updates from AI insights

# Product Data for AI Recommendations
GET    /api/products               # Product catalog for recommendations
GET    /api/products/{slug}        # Detailed product info for AI responses

# Shopping Experience Integration
GET    /api/cart                   # Cart contents for AI analysis
POST   /api/cart                   # Add recommended items to cart
POST   /api/orders                 # Order creation with AI attribution

# Admin Analytics for Business AI
GET    /api/admin/orders           # Order data for business insights
GET    /api/admin/orders/stats     # Statistics for AI analysis
GET    /api/admin/users/stats      # User analytics for AI reporting
```

### Function Calling Implementation
The AI service uses OpenAI function calling to integrate with Laravel APIs:

```python
# Available AI Functions
{
    "get_products": "Search and retrieve products from the store",
    "check_inventory": "Check product availability and stock levels",
    "get_user_orders": "Retrieve user's order history and status",
    "add_to_cart": "Add recommended products to user's cart",
    "create_discount": "Create personalized discount for user",
    "get_recommendations": "Get personalized product recommendations"
}
```

### Laravel Function Examples
```python
async def get_products_from_laravel(category=None, price_range=None, limit=10):
    """Fetch products from Laravel API with filtering"""
    params = {"limit": limit}
    if category: params["category"] = category
    if price_range: params["price_min"], params["price_max"] = price_range
    
    response = await http_client.get(
        f"{LARAVEL_BASE_URL}/api/products",
        headers={"Authorization": f"Bearer {SERVICE_TOKEN}"},
        params=params
    )
    return response.json()

async def create_dynamic_discount(product_id: str, user_id: str, discount_percent: float):
    """Create targeted discount for specific user and product"""
    discount_data = {
        "product_id": product_id,
        "user_id": user_id,
        "discount_percent": discount_percent,
        "expires_at": (datetime.now() + timedelta(hours=24)).isoformat(),
        "usage_limit": 1,
        "created_by": "ai_system"
    }
    
    response = await http_client.post(
        f"{LARAVEL_BASE_URL}/api/admin/discounts",
        headers={"Authorization": f"Bearer {SERVICE_TOKEN}"},
        json=discount_data
    )
    return response.json()
```

## Database Architecture Details

### MongoDB Schema (FastAPI)
```javascript
// User Behavior Events
{
    "user_id": "uuid4",
    "event_type": "product_click|search_query|add_to_cart",
    "event_data": {
        "product_id": "string",
        "category": "string",
        "price": "number",
        "query": "string"
    },
    "timestamp": "datetime",
    "session_id": "string"
}

// Chat Conversations
{
    "user_id": "uuid4",
    "conversation_id": "uuid4",
    "messages": [
        {
            "role": "user|assistant|system",
            "content": "string",
            "timestamp": "datetime",
            "function_calls": []
        }
    ],
    "session_context": {
        "current_interests": [],
        "cart_items": [],
        "purchase_intent": "browsing|considering|buying"
    }
}

// User Profiles
{
    "universal_id": "uuid4",
    "email": "primary_identifier",
    "laravel_user_id": "existing_user_reference",
    "ai_profile": {
        "personality_traits": [],
        "preferences": {},
        "purchase_patterns": {},
        "engagement_score": "number"
    },
    "created_at": "timestamp",
    "last_seen": "timestamp"
}
```

### Neo4j Graph Schema
```cypher
// Core Entities
(:User {universal_id, email, created_at, last_active})
(:Category {name, parent_id, level, popularity_score})
(:PriceSegment {range, label, percentage_of_products})
(:BehaviorPattern {pattern_name, description, frequency})
(:Interest {category, subcategory, intensity_score})
(:Brand {name, reputation_score, price_tier})

// Relationship Types with Properties
(:User)-[INTERESTED_IN {strength: 0.8, updated_at: timestamp}]->(:Category)
(:User)-[PREFERS_PRICE {preference: "mid_range", confidence: 0.9}]->(:PriceSegment)
(:User)-[EXHIBITS {frequency: "high", consistency: 0.7}]->(:BehaviorPattern)
(:Category)-[FREQUENTLY_BOUGHT_WITH {correlation: 0.85}]->(:Category)
```

### Graph Analytics Queries
```cypher
// Find user's strongest interests
MATCH (u:User {universal_id: $user_id})-[r:INTERESTED_IN]->(c:Category)
WHERE r.updated_at > datetime() - duration('P30D')
RETURN c.name, r.strength
ORDER BY r.strength DESC, r.updated_at DESC
LIMIT 5

// Product recommendation engine
MATCH (u:User {universal_id: $user_id})-[:INTERESTED_IN]->(c1:Category)
MATCH (c1)-[r:FREQUENTLY_BOUGHT_WITH]->(c2:Category)
WHERE NOT (u)-[:BOUGHT_FROM]->(c2)
RETURN c2.name, AVG(r.correlation) as recommendation_score
ORDER BY recommendation_score DESC
LIMIT 10
```

## WebSocket Communication Patterns

### Connection Management
```python
class AIConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_sessions: Dict[str, SessionContext] = {}
        
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.user_sessions[user_id] = SessionContext()
        
    async def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            await self.save_session_to_mongo(user_id)
            del self.user_sessions[user_id]
```

### Message Flow
1. **Message Receipt** → WebSocket receives user message
2. **Context Loading** → Retrieve conversation history and user profile
3. **Intent Analysis** → OpenAI processes message for intent and entities
4. **Function Calling** → AI determines needed Laravel API calls
5. **Response Generation** → AI creates personalized response
6. **Memory Update** → Store interaction and update user profile
7. **Graph Analysis** → Queue Neo4j relationship updates

### React Integration
```javascript
// Connect to WebSocket
const ws = new WebSocket(`ws://localhost:8000/ws/chat?token=${jwt_token}&user_id=${user_id}`);

// Send message
ws.send(JSON.stringify({
    type: "chat",
    content: "Show me electronics products"
}));

// Receive AI response
ws.onmessage = (event) => {
    const response = JSON.parse(event.data);
    console.log(response.content); // AI message
    console.log(response.recommendations); // Product recommendations
};
```

## Memory Management System

### Multi-Layer Memory Architecture
- **Short-term Memory**: Current conversation context (10-15 messages) stored in RAM
- **Long-term Memory**: Complete conversation history in MongoDB with searchable indexes
- **Summary Memory**: User profile with personality traits, preferences, buying patterns
- **Session Memory**: Current session tracking with 30-minute timeout or page exit

### Interest Tracking Pipeline
1. **Event Capture**: React frontend sends user interactions to FastAPI
2. **Real-time Analysis**: AI analyzes events and updates user interests
3. **Graph Updates**: Neo4j relationships updated based on behavior patterns
4. **Recommendation Engine**: Uses graph data for personalized suggestions

## Voice Assistant Implementation

### Speech-to-Speech Pipeline
1. **Audio Capture** → Mobile app records owner's voice input
2. **Speech-to-Text** → Convert audio to text using OpenAI Whisper
3. **AI Processing** → Business AI analyzes query and accesses data
4. **Response Generation** → AI creates comprehensive business insights
5. **Text-to-Speech** → Convert AI response to natural speech
6. **Audio Playback** → Stream audio response back to mobile app

### Business AI Capabilities
- **Real-time Analytics**: "What are today's sales numbers?"
- **Inventory Management**: "Which products are running low?"
- **Customer Insights**: "Who are our top customers this month?"
- **Strategic Planning**: "Should we increase prices on electronics?"
- **Market Analysis**: "How are we performing compared to last quarter?"

## Error Handling and Monitoring

### Comprehensive Error Handling
```python
class AISystemErrorHandler:
    async def handle_ai_service_error(self, error: Exception, context: dict):
        if isinstance(error, OpenAIRateLimitError):
            # Use cached responses or fallback to simpler recommendations
            return await self.fallback_to_cached_responses(context["user_id"])
        
        elif isinstance(error, LaravelAPIError):
            # Laravel API is down, use cached product data
            return await self.use_cached_product_data(context["query"])
        
        elif isinstance(error, Neo4jConnectionError):
            # Neo4j unavailable, use MongoDB-based recommendations
            return await self.mongodb_fallback_recommendations(context["user_id"])
```

### Performance Monitoring
- **AI Response Time**: < 2 seconds for simple queries, < 5 seconds for complex analysis
- **Database Query Performance**: < 100ms for MongoDB queries, < 200ms for Neo4j queries
- **Voice Processing**: < 3 seconds for speech-to-speech round trip
- **Concurrent WebSocket Connections**: 1,000+ simultaneous users

## Environment Configuration

### Required Environment Variables
```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_VOICE_MODEL=tts-1-hd

# Laravel Integration  
LARAVEL_BASE_URL=http://localhost:8000
LARAVEL_JWT_SECRET=shared-jwt-secret
SERVICE_API_KEY=your-service-api-key

# Database Connections
MONGODB_URL=mongodb://localhost:27017/ai_ecommerce
NEO4J_URL=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-neo4j-password

# WebSocket Configuration
WEBSOCKET_HOST=0.0.0.0
WEBSOCKET_PORT=8003
MAX_CONNECTIONS=1000

# Security
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=shared-with-laravel

# Mobile App Configuration
MOBILE_APP_SECRET=your-mobile-app-secret
PUSH_NOTIFICATION_KEY=your-push-key
```

## API Endpoints

### WebSocket Endpoints
- `GET /ws/chat` - Real-time chat for React widget  
- `GET /ws/chat/admin` - Admin monitoring interface

### REST API v1
- `POST /api/v1/auth/verify` - Token verification
- `GET /api/v1/chat/history` - Conversation history
- `POST /api/v1/recommendations` - Get product recommendations
- `POST /api/v1/voice/process` - Voice query processing
- `GET /api/v1/business/analytics` - Business intelligence data

### Health & Monitoring
- `GET /` - Service health check
- `GET /health` - Detailed health status
- `GET /docs` - API documentation (development)

## Development Guidelines

### AI Integration Best Practices
- Always check inventory before making product recommendations
- Use function calling for real-time Laravel API integration
- Implement fallback responses for OpenAI API failures
- Track recommendation outcomes for continuous improvement
- Implement comprehensive error handling with graceful degradation

### Authentication Patterns
- JWT token sharing with Laravel using shared secret
- WebSocket authentication via query parameter token
- Service-to-service authentication with API keys
- Rate limiting on AI processing endpoints

### Database Best Practices
- Use async database operations throughout
- Implement proper connection pooling and cleanup
- Store user interactions for behavior analysis
- Update Neo4j relationships based on user behavior patterns
- Implement database migration management

## Business Intelligence Features

### Advanced Analytics Capabilities
```python
async def generate_business_forecasts(time_horizon: str = "30d"):
    """Generate predictive business insights"""
    
    # Sales forecasting
    historical_sales = await get_historical_sales_data("90d")
    sales_forecast = await ml_forecast_sales(historical_sales, time_horizon)
    
    # Inventory optimization
    inventory_data = await get_inventory_turnover_data()
    reorder_recommendations = await calculate_optimal_reorder_points(inventory_data)
    
    # Customer lifetime value prediction
    customer_data = await get_customer_behavior_data()
    ltv_predictions = await predict_customer_ltv(customer_data)
    
    return {
        "sales_forecast": sales_forecast,
        "inventory_recommendations": reorder_recommendations,
        "customer_insights": ltv_predictions,
        "product_trends": product_performance
    }
```

### Strategic Recommendation Engine
- Pricing strategy analysis with underpriced product identification
- Inventory optimization with slow-moving product identification
- Customer retention opportunities with at-risk customer analysis
- Automated marketing campaign recommendations

## Security and Compliance

### Authentication and Authorization
```python
async def verify_jwt_token(token: str):
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        user_role = payload.get("role")
        
        # Verify token with Laravel if needed
        if not await verify_token_with_laravel(token):
            raise HTTPException(status_code=401, detail="Invalid token")
            
        return {"user_id": user_id, "role": user_role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

### Data Privacy and Protection
- End-to-end encryption for conversation data
- User consent management for AI analysis
- Data anonymization for analytics
- GDPR compliance for EU users
- Regular security audits and penetration testing

## Implementation Status

**Current Phase**: Phase 2 - Stubbed Implementation
**Next Phase**: Phase 3 - Full Implementation

The codebase provides complete structural foundation with:
- ✅ Project architecture and file organization
- ✅ Stub implementations for all major components
- ✅ Configuration and dependency management
- ✅ Integration patterns with Laravel and databases
- ⏳ Full implementation of business logic (Phase 3)
- ⏳ Production deployment configurations (Phase 3)

## Future Roadmap

### Short-term Enhancements (6 months)
- Multi-language support for global expansion
- Image recognition for visual product search
- Sentiment analysis for customer mood detection
- Advanced personalization with behavioral AI

### Medium-term Expansion (12 months)
- WhatsApp Business API integration
- Social media integration for broader engagement
- Email marketing automation with AI-generated content
- Omnichannel customer experience orchestration

### Long-term Vision (24 months)
- Third-party plugin marketplace for additional AI capabilities
- Multi-tenant SaaS platform for unlimited stores
- Industry-specific AI models (fashion, electronics, home goods)
- Enterprise-grade AI with custom model training