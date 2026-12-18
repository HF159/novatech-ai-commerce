# AI Ecommerce Service Makefile

.PHONY: help install dev-install clean test lint security build run run-dev docker-build docker-run docker-stop setup-db migration

# Default target
help:
	@echo "AI Ecommerce Service - Available Commands:"
	@echo ""
	@echo "🔧 Development:"
	@echo "  install      - Install production dependencies"
	@echo "  dev-install  - Install development dependencies"
	@echo "  setup-db     - Initialize databases"
	@echo "  run          - Run application in production mode"
	@echo "  run-dev      - Run application in development mode"
	@echo ""
	@echo "🧪 Testing:"
	@echo "  test         - Run all tests"
	@echo "  test-unit    - Run unit tests only"
	@echo "  test-api     - Run API tests only"
	@echo "  test-smoke   - Run smoke tests"
	@echo "  test-coverage - Run tests with coverage report"
	@echo ""
	@echo "🔍 Code Quality:"
	@echo "  lint         - Run code linting and formatting"
	@echo "  format       - Format code with black and isort"
	@echo "  security     - Run security checks"
	@echo "  type-check   - Run type checking with mypy"
	@echo ""
	@echo "🐳 Docker:"
	@echo "  docker-build     - Build Docker image"
	@echo "  docker-run       - Run with Docker Compose"
	@echo "  docker-run-dev   - Run development environment"
	@echo "  docker-stop      - Stop Docker containers"
	@echo "  docker-clean     - Clean Docker resources"
	@echo ""
	@echo "🧹 Maintenance:"
	@echo "  clean        - Clean up temporary files"
	@echo "  migration    - Run database migrations"
	@echo "  logs         - View application logs"

# Installation
install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt -r requirements-dev.txt
	pre-commit install

# Database setup
setup-db:
	python scripts/setup_databases.py

migration:
	python scripts/run_migrations.py

# Application
run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

run-dev:
	python scripts/run_local.py

run-dev-direct:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug

# Testing
test:
	python scripts/run_tests.py --all

test-unit:
	python scripts/run_tests.py --unit

test-integration:
	python scripts/run_tests.py --integration

test-api:
	python scripts/run_tests.py --api

test-smoke:
	python scripts/run_tests.py --smoke

test-performance:
	python scripts/run_tests.py --performance

test-coverage:
	python scripts/run_tests.py --report

test-ci:
	python scripts/run_tests.py --ci

# Code Quality
lint:
	python scripts/run_tests.py --lint

format:
	black app tests scripts
	isort app tests scripts

security:
	python scripts/run_tests.py --security

type-check:
	mypy app

# Docker
docker-build:
	docker build -t fastapi-ai-ecommerce .

docker-build-dev:
	docker build -f Dockerfile.dev -t fastapi-ai-ecommerce:dev .

docker-run:
	docker-compose up -d

docker-run-dev:
	docker-compose -f docker-compose.dev.yml up -d

docker-run-test:
	docker-compose -f docker-compose.dev.yml --profile testing up --abort-on-container-exit test-runner

docker-stop:
	docker-compose down
	docker-compose -f docker-compose.dev.yml down

docker-clean:
	docker-compose down -v --remove-orphans
	docker-compose -f docker-compose.dev.yml down -v --remove-orphans
	docker system prune -f

docker-logs:
	docker-compose logs -f fastapi-ai

# Development workflow
dev: dev-install setup-db run-dev

# Production deployment
deploy: docker-build docker-run

# CI/CD
ci: lint security test-ci

# Maintenance
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf coverage.xml
	rm -rf test-results.xml

logs:
	tail -f logs/app.log

# Database management
db-reset:
	docker-compose down -v
	docker-compose up -d mongodb neo4j redis
	sleep 10
	make setup-db

# Health checks
health:
	curl -f http://localhost:8000/health || echo "Service is down"

health-services:
	curl -f http://localhost:8000/health | jq '.services'

# Monitoring
metrics:
	curl -f http://localhost:8000/metrics | jq '.'

# Load testing
load-test:
	locust -f tests/load_tests.py --host=http://localhost:8000

# Documentation
docs:
	mkdocs serve

docs-build:
	mkdocs build

# Complete setup for new developers
setup: dev-install setup-db
	@echo "✅ Development environment setup complete!"
	@echo "🚀 Run 'make run-dev' to start the application"
	@echo "🧪 Run 'make test-smoke' to verify everything works"

# Production readiness check
production-ready: lint security test-ci
	@echo "✅ Production readiness check complete!"
	@echo "🚀 Ready for deployment"

# Quick development cycle
quick-test: format test-unit

# Full quality check
quality: format lint type-check security test-coverage
	@echo "✅ Code quality check complete!"