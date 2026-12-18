"""Shared test setup: safe defaults so the app imports without real services or secrets."""

import os

_DEFAULTS = {
    "ENVIRONMENT": "testing",
    "SECRET_KEY": "test-secret",
    "JWT_SECRET_KEY": "test-jwt-secret",
    "LARAVEL_JWT_SECRET": "test-jwt-secret",
    "LARAVEL_BASE_URL": "http://laravel.test",
    "LARAVEL_SERVICE_TOKEN": "test-service-token",
    "MONGODB_URL": "mongodb://localhost:27017/ai_ecommerce_test",
    "NEO4J_URL": "bolt://localhost:7687",
    "NEO4J_PASSWORD": "test",
    "MOBILE_APP_SECRET": "test-mobile-secret",
}
for key, value in _DEFAULTS.items():
    os.environ.setdefault(key, value)
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("OPENAI_API_KEY", "sk-test")
os.environ.setdefault("ALLOWED_HOSTS", "*")
os.environ.setdefault("SKIP_NEO4J", "true")
