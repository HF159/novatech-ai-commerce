# 🤖 AI Ecommerce Service

A comprehensive FastAPI-based AI ecommerce platform featuring dual AI agents: **customer chat assistance** and **business intelligence voice assistant**. Built with modern async Python, graph databases, and advanced analytics.

## 🌟 Features

### Customer Features
- 🤖 **Real-time AI Chat**: Intelligent product recommendations and customer support
- 🛍️ **Personalized Shopping**: Graph-based similarity analysis and recommendations  
- 📱 **WebSocket Support**: Live chat with instant responses
- 🎯 **Smart Search**: AI-powered product discovery

### Business Features  
- 🎙️ **Voice Business Intelligence**: Speech-to-speech analytics queries
- 📊 **Advanced Analytics**: Sales forecasting, customer segmentation, market analysis
- 📈 **Real-time Dashboards**: Performance metrics and KPIs
- 🔮 **ML Forecasting**: Predictive analytics for sales and inventory

### Enterprise Features
- 🔐 **Secure Authentication**: JWT integration with Laravel backend
- 🚀 **High Performance**: Rate limiting, caching, monitoring
- 🐳 **Docker Ready**: Complete containerization for production
- 🧪 **Comprehensive Testing**: 80%+ code coverage, CI/CD ready

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Widget  │    │  Flutter Mobile │    │ Laravel Backend │
│  (Customer AI)  │    │ (Business Voice)│    │   (E-commerce)  │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────▼──────────────┐
                    │      FastAPI Service       │
                    │   (AI Ecommerce Core)      │
                    └─────────────┬──────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
  ┌─────▼─────┐            ┌─────▼─────┐            ┌─────▼─────┐
  │  MongoDB  │            │   Neo4j   │            │   Redis   │
  │(Chat Data)│            │ (Graph)   │            │ (Cache)   │
  └───────────┘            └───────────┘            └───────────┘
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Docker & Docker Compose**
- **OpenAI API Key**
- **MongoDB, Neo4j, Redis** (or use Docker)

### 1. Clone & Setup

```bash
git clone <repository-url>
cd fastapi-ecomm

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
make dev-install
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

**Required Environment Variables:**
```env
OPENAI_API_KEY=sk-your-openai-api-key
LARAVEL_BASE_URL=http://localhost:8000
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=shared-jwt-secret-with-laravel
MONGODB_URL=mongodb://localhost:27017/ai_ecommerce
NEO4J_URL=bolt://localhost:7687
NEO4J_PASSWORD=your-neo4j-password
```

### 3. Database Setup

**Option A: Docker (Recommended)**
```bash
# Start all services
make docker-run-dev

# Initialize databases
make setup-db
```

**Option B: Local Databases**
```bash
# Start local MongoDB, Neo4j, Redis
# Then initialize
make setup-db
```

### 4. Run the Application

**Development Mode:**
```bash
make run-dev
# Server starts at http://localhost:8000
```

**Production Mode:**
```bash
make docker-run
# Full production stack with monitoring
```

### 5. Verify Installation

```bash
# Run smoke tests
make test-smoke

# Check health
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

## 🧪 Testing

### Run Tests
```bash
# All tests with coverage
make test

# Specific test types
make test-unit          # Unit tests only
make test-api           # API endpoint tests
make test-integration   # Integration tests
make test-performance   # Performance tests

# Code quality
make lint               # Linting and formatting
make security          # Security checks
```

### Test Coverage
```bash
make test-coverage
# View report: htmlcov/index.html
```

## 🐳 Docker Deployment

### Development Environment
```bash
make docker-run-dev
```
Services:
- FastAPI: http://localhost:8000
- MongoDB: localhost:27018
- Neo4j Browser: http://localhost:7475
- Redis: localhost:6380

### Production Environment
```bash
make docker-run
```
Services:
- FastAPI: http://localhost:8000
- Nginx: http://localhost:80
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090
- Neo4j Browser: http://localhost:7474

### Docker Management
```bash
make docker-stop        # Stop all containers
make docker-clean       # Clean up resources
make docker-logs        # View application logs
```

## 📚 API Documentation

### Authentication
```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Get token for subsequent requests
export TOKEN="your-jwt-token"
```

### Customer AI Chat
```bash
# Send chat message
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "I need a gaming laptop under $1500"}'

# Get recommendations  
curl -X GET http://localhost:8000/api/v1/recommendations/users/user-id \
  -H "Authorization: Bearer $TOKEN"
```

### Business Intelligence (Admin/Owner only)
```bash
# Business query
curl -X POST http://localhost:8000/api/v1/business/query \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "What are our sales trends this month?",
    "query_type": "sales_trends",
    "time_frame": "monthly"
  }'

# Voice query (upload audio file)
curl -X POST http://localhost:8000/api/v1/voice/query \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -F "audio_file=@query.wav" \
  -F "voice_preference=alloy"
```

### Interactive API Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🛠️ Development

### Project Structure
```
fastapi-ecomm/
├── app/
│   ├── api/v1/           # REST API endpoints
│   ├── core/             # Auth, middleware, monitoring
│   ├── database/         # Database operations
│   ├── models/           # Pydantic data models
│   ├── services/         # Business logic
│   └── main.py           # FastAPI application
├── tests/                # Comprehensive test suite
├── scripts/              # Utility scripts
├── docker-compose.yml    # Production deployment
├── Dockerfile            # Application container
└── Makefile             # Development commands
```

### Development Commands
```bash
# Setup development environment
make setup

# Code formatting
make format

# Run development server with auto-reload
make run-dev

# Run specific tests
make test-unit
python scripts/run_tests.py --specific tests/test_auth.py

# Database operations
make setup-db
make db-reset

# Health checks
make health
make health-services
```

### Adding New Features

1. **Create feature branch**
2. **Add models** in `app/models/`
3. **Implement services** in `app/services/`
4. **Add API endpoints** in `app/api/v1/`
5. **Write tests** in `tests/`
6. **Update documentation**

## 📊 Monitoring & Observability

### Application Metrics
```bash
# View metrics
curl http://localhost:8000/metrics

# Health status
curl http://localhost:8000/health | jq
```

### Grafana Dashboards
Access Grafana at http://localhost:3000 (admin/admin123)

**Available Dashboards:**
- Application Performance
- Database Metrics  
- AI Service Analytics
- Business Intelligence KPIs

### Logs
```bash
# Application logs
make logs

# Docker logs
make docker-logs

# Structured logging available in JSON format
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Runtime environment | `development` |
| `DEBUG` | Enable debug mode | `false` |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `LARAVEL_BASE_URL` | Laravel backend URL | Required |
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `NEO4J_URL` | Neo4j connection string | `bolt://localhost:7687` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |

See `.env.example` for complete configuration options.

### Rate Limiting
```env
RATE_LIMIT_PER_MINUTE=60          # General API rate limit
AI_RATE_LIMIT_PER_MINUTE=10       # AI service rate limit  
VOICE_RATE_LIMIT_PER_MINUTE=5     # Voice assistant rate limit
```

### AI Configuration
```env
OPENAI_MODEL=gpt-4-turbo-preview   # Chat model
OPENAI_VOICE_MODEL=tts-1-hd        # Text-to-speech model
OPENAI_WHISPER_MODEL=whisper-1     # Speech-to-text model
MAX_CONVERSATION_HISTORY=15        # Chat context limit
```

## 🚀 Production Deployment

### Prerequisites
- **Docker & Docker Compose**
- **SSL Certificates** (for HTTPS)
- **External Databases** (recommended)
- **OpenAI API Key**
- **Domain Name**

### Deployment Steps

1. **Clone repository on production server**
2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with production values
   ```

3. **Deploy with Docker**:
   ```bash
   make docker-build
   make docker-run
   ```

4. **Initialize databases**:
   ```bash
   make setup-db
   ```

5. **Verify deployment**:
   ```bash
   make health
   curl https://your-domain.com/health
   ```

### Production Checklist
- [ ] Environment variables configured
- [ ] SSL certificates installed
- [ ] Database backups configured
- [ ] Monitoring alerts set up
- [ ] Log aggregation configured
- [ ] Security scanning completed
- [ ] Load testing performed

## 🔐 Security

### Authentication Flow
1. **User authenticates** with Laravel backend
2. **Laravel returns JWT** token
3. **FastAPI validates JWT** for API access
4. **Role-based authorization** enforced

### Security Features
- JWT token validation
- Rate limiting per user/IP
- Input validation & sanitization
- CORS protection
- Security headers (HSTS, CSP, etc.)
- SQL injection prevention
- XSS protection

### Security Best Practices
- Use HTTPS in production
- Rotate JWT secrets regularly
- Monitor for suspicious activity
- Keep dependencies updated
- Regular security scans

## 🤝 Contributing

### Development Workflow
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes with tests
4. Run quality checks (`make ci`)
5. Commit changes (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open Pull Request

### Code Quality
- **100% test coverage** for new features
- **Type hints** required
- **Docstrings** for all public functions
- **Black** formatting
- **Flake8** linting
- **MyPy** type checking

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Getting Help
- **Documentation**: Check this README and `/docs`
- **Issues**: Open GitHub issue
- **Discussions**: GitHub Discussions
- **Email**: support@yourcompany.com

### Common Issues

**Connection Errors:**
```bash
# Check service health
make health-services

# Restart services
make docker-stop && make docker-run
```

**Database Issues:**
```bash
# Reset databases
make db-reset

# Check logs
make docker-logs
```

**OpenAI API Errors:**
- Verify API key in `.env`
- Check rate limits and billing
- Monitor usage at platform.openai.com

### Troubleshooting
```bash
# Run diagnostics
python scripts/setup_databases.py

# Check all dependencies
make production-ready

# View detailed logs
docker-compose logs -f fastapi-ai
```

## 🎯 Roadmap

### Upcoming Features
- [ ] Multi-language support
- [ ] Advanced ML models
- [ ] Mobile SDK
- [ ] Real-time notifications
- [ ] Advanced analytics
- [ ] A/B testing framework

### Performance Improvements
- [ ] Database query optimization
- [ ] Caching layer enhancement
- [ ] CDN integration
- [ ] Load balancing
- [ ] Microservices architecture

---

## 🚀 **Ready to Launch!**

The AI Ecommerce Service is production-ready with enterprise-grade features:

✅ **Dual AI Architecture** - Customer chat + Business intelligence  
✅ **Scalable Infrastructure** - Docker, monitoring, health checks  
✅ **Comprehensive Testing** - 80%+ coverage, CI/CD ready  
✅ **Developer Experience** - Easy setup, clear documentation  

**Start building the future of AI-powered ecommerce! 🛍️🤖**#   e c o m m - a i  
 