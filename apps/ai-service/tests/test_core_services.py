"""
Core Services Test Suite

Tests for AI service, authentication, and core functionality.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException
from datetime import datetime, timedelta

from app.services.ai_service import ai_service
from app.core.auth import create_access_token, verify_token, get_current_user
from app.models.user import UserRole
from app.models.conversation import Message, MessageRole


@pytest.mark.unit
@pytest.mark.ai
class TestAIService:
    """Test AI service functionality"""
    
    async def test_process_message_success(self, mock_openai, test_user_data):
        """Test successful message processing"""
        user_message = "Hello, I'm looking for a laptop"
        
        with patch('app.services.ai_service.get_user_context') as mock_context:
            mock_context.return_value = {"preferences": ["electronics"]}
            
            response = await ai_service.process_message(
                user_message, 
                test_user_data["universal_id"]
            )
            
            assert response is not None
            assert "Mock AI response" in response.content
            assert response.role == MessageRole.ASSISTANT
    
    async def test_process_message_with_function_calling(self, mock_openai, mock_laravel_client):
        """Test message processing with function calling"""
        user_message = "What's my order status?"
        
        # Mock function calling response
        mock_openai["chat"].return_value.choices[0].message.function_call = MagicMock(
            name="get_order_status",
            arguments='{"user_id": "test-user-123"}'
        )
        
        response = await ai_service.process_message(user_message, "test-user-123")
        
        assert response is not None
        mock_laravel_client.get_user_orders.assert_called_once()
    
    async def test_get_user_context(self, mock_mongodb, test_user_data):
        """Test user context retrieval"""
        # Setup mock user data
        mock_mongodb.users.find_one.return_value = AsyncMock(return_value=test_user_data)
        
        context = await ai_service.get_user_context("test-user-123")
        
        assert context is not None
        assert "preferences" in context
        assert context["preferences"] == ["electronics", "books"]
    
    async def test_generate_product_recommendations(self, mock_neo4j):
        """Test product recommendation generation"""
        mock_neo4j.get_user_recommendations.return_value = [
            {"product_id": "prod-1", "score": 0.9},
            {"product_id": "prod-2", "score": 0.8}
        ]
        
        recommendations = await ai_service.generate_product_recommendations(
            "test-user-123", limit=5
        )
        
        assert len(recommendations) == 2
        assert recommendations[0]["score"] == 0.9


@pytest.mark.unit
@pytest.mark.auth
class TestAuthentication:
    """Test authentication functionality"""
    
    def test_create_access_token(self):
        """Test JWT token creation"""
        user_data = {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "customer"
        }
        
        token = create_access_token(data=user_data)
        
        assert token is not None
        assert isinstance(token, str)
    
    async def test_verify_token_valid(self):
        """Test valid token verification"""
        user_data = {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "customer"
        }
        
        token = create_access_token(data=user_data)
        payload = await verify_token(token)
        
        assert payload["sub"] == "test-user-123"
        assert payload["email"] == "test@example.com"
        assert payload["role"] == "customer"
    
    async def test_verify_token_expired(self):
        """Test expired token verification"""
        user_data = {
            "sub": "test-user-123",
            "email": "test@example.com",
            "role": "customer"
        }
        
        # Create token with past expiration
        with patch('app.core.auth.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value = datetime.utcnow() - timedelta(hours=2)
            expired_token = create_access_token(data=user_data)
        
        with pytest.raises(HTTPException) as exc_info:
            await verify_token(expired_token)
        
        assert exc_info.value.status_code == 401
    
    async def test_get_current_user_success(self, mock_mongodb, test_user_data):
        """Test successful user retrieval"""
        # Setup mock
        mock_mongodb.users.find_one.return_value = AsyncMock(return_value=test_user_data)
        
        token_data = MagicMock()
        token_data.user_id = "test-user-123"
        token_data.email = "test@example.com"
        token_data.role = UserRole.CUSTOMER
        
        user = await get_current_user(token_data)
        
        assert user.universal_id == "test-user-123"
        assert user.email == "test@example.com"
    
    async def test_get_current_user_not_found(self, mock_mongodb):
        """Test user not found scenario"""
        mock_mongodb.users.find_one.return_value = AsyncMock(return_value=None)
        
        token_data = MagicMock()
        token_data.user_id = "nonexistent-user"
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(token_data)
        
        assert exc_info.value.status_code == 404


@pytest.mark.unit
class TestConversationModels:
    """Test conversation data models"""
    
    def test_message_creation(self):
        """Test message model creation"""
        message = Message(
            role=MessageRole.USER,
            content="Hello, AI!",
            timestamp=datetime.now()
        )
        
        assert message.role == MessageRole.USER
        assert message.content == "Hello, AI!"
        assert message.timestamp is not None
    
    def test_message_validation(self):
        """Test message validation"""
        with pytest.raises(ValueError):
            Message(
                role=MessageRole.USER,
                content="",  # Empty content should fail
                timestamp=datetime.now()
            )


@pytest.mark.integration
@pytest.mark.slow
class TestAIServiceIntegration:
    """Integration tests for AI service with external dependencies"""
    
    async def test_full_conversation_flow(
        self, 
        mock_mongodb, 
        mock_neo4j, 
        mock_laravel_client,
        test_user_data,
        test_conversation_data
    ):
        """Test complete conversation flow"""
        # Setup mocks
        mock_mongodb.users.find_one.return_value = AsyncMock(return_value=test_user_data)
        mock_mongodb.conversations.find_one.return_value = AsyncMock(return_value=test_conversation_data)
        mock_mongodb.conversations.insert_one.return_value = AsyncMock()
        mock_mongodb.conversations.update_one.return_value = AsyncMock()
        
        # Process multiple messages in sequence
        messages = [
            "Hello, I'm looking for a laptop",
            "What's the best gaming laptop under $1500?",
            "Can you show me the specifications?"
        ]
        
        conversation_id = "conv-123"
        user_id = "test-user-123"
        
        for message_content in messages:
            with patch('app.services.ai_service.openai.ChatCompletion.acreate') as mock_chat:
                mock_chat.return_value = AsyncMock()
                mock_chat.return_value.choices = [
                    MagicMock(message=MagicMock(content=f"Response to: {message_content}"))
                ]
                
                response = await ai_service.process_message(
                    message_content, 
                    user_id, 
                    conversation_id
                )
                
                assert response is not None
                assert message_content.lower() in response.content.lower() or "response" in response.content.lower()
        
        # Verify conversation was updated
        assert mock_mongodb.conversations.update_one.call_count >= len(messages)


@pytest.mark.integration
class TestDatabaseConnections:
    """Test database connection functionality"""
    
    async def test_mongodb_connection(self, mock_mongodb):
        """Test MongoDB operations"""
        # Test insert
        test_doc = {"test": "data", "timestamp": datetime.now()}
        result = await mock_mongodb.test_collection.insert_one(test_doc)
        assert result is not None
        
        # Test find
        found_doc = await mock_mongodb.test_collection.find_one({"test": "data"})
        # Note: mongomock doesn't perfectly simulate async operations
    
    async def test_neo4j_connection(self, mock_neo4j):
        """Test Neo4j operations"""
        # Test user node creation
        result = await mock_neo4j.create_user_node("test-user", {"email": "test@example.com"})
        assert result is True
        
        # Test product node creation
        result = await mock_neo4j.create_product_node("test-product", {"name": "Test Product"})
        assert result is True
        
        # Test interaction recording
        result = await mock_neo4j.record_interaction("test-user", "test-product", "view")
        assert result is True


@pytest.mark.api
class TestHealthChecks:
    """Test system health checks"""
    
    async def test_app_health_endpoint(self, async_client):
        """Test application health endpoint"""
        response = await async_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "services" in data
        assert "timestamp" in data
    
    async def test_ai_service_health(self, mock_openai):
        """Test AI service health"""
        # This would test actual AI service health
        # For now, we'll test that the service can be initialized
        assert ai_service is not None
        
        # Test a simple operation
        with patch('app.services.ai_service.openai.ChatCompletion.acreate') as mock_chat:
            mock_chat.return_value = AsyncMock()
            mock_chat.return_value.choices = [
                MagicMock(message=MagicMock(content="Health check OK"))
            ]
            
            response = await ai_service.process_message("health check", "test-user")
            assert response is not None


@pytest.mark.performance
@pytest.mark.slow
class TestPerformance:
    """Performance tests for core services"""
    
    async def test_concurrent_ai_requests(self, mock_openai, test_user_data):
        """Test handling concurrent AI requests"""
        async def make_request(message, user_id):
            return await ai_service.process_message(message, user_id)
        
        # Create multiple concurrent requests
        tasks = [
            make_request(f"Message {i}", "test-user-123")
            for i in range(10)
        ]
        
        # Execute concurrently
        start_time = datetime.now()
        responses = await asyncio.gather(*tasks)
        end_time = datetime.now()
        
        # Verify all requests completed
        assert len(responses) == 10
        assert all(response is not None for response in responses)
        
        # Check performance (should complete within reasonable time)
        duration = (end_time - start_time).total_seconds()
        assert duration < 10  # Should complete within 10 seconds
    
    async def test_memory_usage_under_load(self, mock_openai):
        """Test memory usage under load"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Process many messages
        for i in range(100):
            await ai_service.process_message(f"Test message {i}", "test-user")
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 50MB)
        assert memory_increase < 50 * 1024 * 1024