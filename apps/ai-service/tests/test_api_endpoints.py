"""
API Endpoints Test Suite

Tests for all REST API endpoints including authentication, business intelligence, 
voice assistant, and chat functionality.
"""

import pytest
import json
import io
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import status
from httpx import AsyncClient

from app.models.user import UserRole
from app.models.business import AnalyticsQueryType, TimeFrame


@pytest.mark.api
@pytest.mark.auth
class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    async def test_login_success(self, async_client: AsyncClient, mock_laravel_client):
        """Test successful login"""
        login_data = {
            "email": "test@example.com",
            "password": "password123"
        }
        
        # Mock Laravel response
        mock_laravel_client.authenticate_user.return_value = {
            "universal_id": "test-user-123",
            "email": "test@example.com",
            "role": "customer",
            "name": "Test User"
        }
        
        response = await async_client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
    
    async def test_login_invalid_credentials(self, async_client: AsyncClient, mock_laravel_client):
        """Test login with invalid credentials"""
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        # Mock Laravel authentication failure
        mock_laravel_client.authenticate_user.side_effect = Exception("Invalid credentials")
        
        response = await async_client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    async def test_refresh_token_success(self, async_client: AsyncClient, auth_headers):
        """Test token refresh"""
        response = await async_client.post("/api/v1/auth/refresh", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
    
    async def test_user_profile(self, async_client: AsyncClient, auth_headers, mock_mongodb, test_user_data):
        """Test get user profile"""
        mock_mongodb.users.find_one.return_value = AsyncMock(return_value=test_user_data)
        
        response = await async_client.get("/api/v1/auth/profile", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["universal_id"] == "test-user-123"
        assert data["email"] == "test@example.com"


@pytest.mark.api
class TestChatEndpoints:
    """Test chat API endpoints"""
    
    async def test_send_message(self, async_client: AsyncClient, auth_headers, mock_openai, mock_mongodb):
        """Test sending a chat message"""
        message_data = {
            "message": "Hello, I need help finding a laptop",
            "conversation_id": "conv-123"
        }
        
        # Mock database operations
        mock_mongodb.conversations.find_one.return_value = AsyncMock(return_value={
            "conversation_id": "conv-123",
            "user_id": "test-user-123",
            "messages": []
        })
        mock_mongodb.conversations.update_one.return_value = AsyncMock()
        
        response = await async_client.post(
            "/api/v1/chat/message", 
            json=message_data, 
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "response" in data
        assert "conversation_id" in data
    
    async def test_get_conversation_history(self, async_client: AsyncClient, auth_headers, mock_mongodb, test_conversation_data):
        """Test retrieving conversation history"""
        mock_mongodb.conversations.find_one.return_value = AsyncMock(return_value=test_conversation_data)
        
        response = await async_client.get(
            "/api/v1/chat/conversations/conv-123", 
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["conversation_id"] == "conv-123"
        assert "messages" in data
    
    async def test_list_conversations(self, async_client: AsyncClient, auth_headers, mock_mongodb):
        """Test listing user conversations"""
        mock_conversations = [
            {"conversation_id": "conv-1", "title": "Laptop Search", "updated_at": "2024-01-01T00:00:00Z"},
            {"conversation_id": "conv-2", "title": "Order Status", "updated_at": "2024-01-01T01:00:00Z"}
        ]
        
        mock_mongodb.conversations.find.return_value.sort.return_value.limit.return_value.to_list = AsyncMock(
            return_value=mock_conversations
        )
        
        response = await async_client.get("/api/v1/chat/conversations", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "conversations" in data
        assert len(data["conversations"]) == 2
    
    async def test_delete_conversation(self, async_client: AsyncClient, auth_headers, mock_mongodb):
        """Test deleting a conversation"""
        mock_mongodb.conversations.delete_one.return_value = AsyncMock(return_value=MagicMock(deleted_count=1))
        
        response = await async_client.delete(
            "/api/v1/chat/conversations/conv-123", 
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK


@pytest.mark.api
@pytest.mark.business
class TestBusinessIntelligenceEndpoints:
    """Test business intelligence API endpoints"""
    
    async def test_process_business_query(self, async_client: AsyncClient, admin_headers, mock_laravel_client):
        """Test processing business intelligence query"""
        query_data = {
            "query_text": "What are our sales trends this month?",
            "query_type": "sales_trends",
            "time_frame": "monthly",
            "include_charts": True,
            "include_recommendations": True
        }
        
        # Mock Laravel analytics data
        mock_laravel_client.get_sales_analytics.return_value = {
            "total_revenue": 50000.0,
            "growth_rate": 15.5,
            "total_orders": 500,
            "avg_order_value": 100.0,
            "daily_breakdown": []
        }
        
        response = await async_client.post(
            "/api/v1/business/query", 
            json=query_data, 
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "analytics_data" in data
        assert "insights" in data
        assert "recommendations" in data
    
    async def test_get_sales_analytics(self, async_client: AsyncClient, admin_headers, mock_laravel_client):
        """Test getting sales analytics"""
        mock_laravel_client.get_sales_analytics.return_value = {
            "total_revenue": 50000.0,
            "growth_rate": 15.5,
            "total_orders": 500,
            "daily_breakdown": []
        }
        
        response = await async_client.get(
            "/api/v1/business/analytics/sales?time_frame=monthly", 
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "period_summary" in data
    
    async def test_get_inventory_analytics(self, async_client: AsyncClient, admin_headers, mock_laravel_client):
        """Test getting inventory analytics"""
        mock_laravel_client.get_inventory_analytics.return_value = {
            "total_products": 1000,
            "total_inventory_value": 100000.0,
            "low_stock_count": 50,
            "out_of_stock_count": 10
        }
        
        response = await async_client.get(
            "/api/v1/business/analytics/inventory", 
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "inventory_summary" in data
    
    async def test_get_business_dashboard(self, async_client: AsyncClient, admin_headers, mock_laravel_client):
        """Test getting business dashboard data"""
        # Mock multiple analytics endpoints
        mock_laravel_client.get_sales_analytics.return_value = {
            "total_revenue": 50000.0,
            "growth_rate": 15.5,
            "total_orders": 500
        }
        
        response = await async_client.get(
            "/api/v1/business/dashboard", 
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "dashboard_data" in data
        assert "last_updated" in data
    
    async def test_unauthorized_business_access(self, async_client: AsyncClient, auth_headers):
        """Test unauthorized access to business endpoints"""
        response = await async_client.get(
            "/api/v1/business/analytics/sales", 
            headers=auth_headers  # Regular user headers, not admin
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.api
@pytest.mark.voice
class TestVoiceAssistantEndpoints:
    """Test voice assistant API endpoints"""
    
    async def test_process_voice_query(self, async_client: AsyncClient, admin_headers, mock_openai, test_audio_file):
        """Test processing voice query"""
        # Create mock audio file
        audio_content = test_audio_file["content"]
        
        files = {
            "audio_file": ("test.wav", io.BytesIO(audio_content), "audio/wav")
        }
        data = {
            "voice_preference": "alloy"
        }
        
        response = await async_client.post(
            "/api/v1/voice/query",
            files=files,
            data=data,
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert "transcribed_text" in response_data
        assert "response_text" in response_data
    
    async def test_transcribe_audio(self, async_client: AsyncClient, admin_headers, mock_openai, test_audio_file):
        """Test audio transcription"""
        audio_content = test_audio_file["content"]
        
        files = {
            "audio_file": ("test.wav", io.BytesIO(audio_content), "audio/wav")
        }
        
        response = await async_client.post(
            "/api/v1/voice/transcribe",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "transcription" in data
        assert "audio_info" in data
    
    async def test_synthesize_speech(self, async_client: AsyncClient, admin_headers, mock_openai):
        """Test speech synthesis"""
        data = {
            "text": "Hello, this is a test message for speech synthesis.",
            "voice": "alloy"
        }
        
        response = await async_client.post(
            "/api/v1/voice/synthesize",
            data=data,
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.headers["content-type"] == "audio/mpeg"
    
    async def test_get_available_voices(self, async_client: AsyncClient, admin_headers):
        """Test getting available TTS voices"""
        response = await async_client.get(
            "/api/v1/voice/voices",
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "voices" in data
        assert "default_voice" in data
        assert len(data["voices"]) > 0
    
    async def test_voice_query_history(self, async_client: AsyncClient, admin_headers, mock_mongodb):
        """Test getting voice query history"""
        mock_queries = [
            {
                "query_id": "voice-1",
                "transcribed_text": "What are sales this month?",
                "response_text": "Sales are up 15%",
                "created_at": "2024-01-01T00:00:00Z"
            }
        ]
        
        mock_mongodb.voice_queries.find.return_value.sort.return_value.skip.return_value.limit.return_value.to_list = AsyncMock(
            return_value=mock_queries
        )
        mock_mongodb.voice_queries.count_documents.return_value = AsyncMock(return_value=1)
        
        response = await async_client.get(
            "/api/v1/voice/history",
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "voice_queries" in data
        assert "total_queries" in data
    
    async def test_invalid_audio_format(self, async_client: AsyncClient, admin_headers):
        """Test uploading invalid audio format"""
        files = {
            "audio_file": ("test.txt", io.BytesIO(b"not audio content"), "text/plain")
        }
        
        response = await async_client.post(
            "/api/v1/voice/query",
            files=files,
            headers=admin_headers
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.api
class TestRecommendationEndpoints:
    """Test recommendation API endpoints"""
    
    async def test_get_user_recommendations(self, async_client: AsyncClient, auth_headers, mock_neo4j):
        """Test getting user recommendations"""
        mock_recommendations = [
            {"product_id": "prod-1", "score": 0.95, "reason": "Similar interests"},
            {"product_id": "prod-2", "score": 0.87, "reason": "Popular in category"}
        ]
        
        mock_neo4j.get_user_recommendations.return_value = mock_recommendations
        
        response = await async_client.get(
            "/api/v1/recommendations/users/test-user-123",
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) == 2
    
    async def test_record_product_interaction(self, async_client: AsyncClient, auth_headers, mock_neo4j):
        """Test recording product interaction"""
        interaction_data = {
            "product_id": "prod-123",
            "interaction_type": "view",
            "duration": 30
        }
        
        mock_neo4j.record_interaction.return_value = True
        
        response = await async_client.post(
            "/api/v1/recommendations/interactions",
            json=interaction_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
    
    async def test_get_trending_products(self, async_client: AsyncClient, auth_headers):
        """Test getting trending products"""
        with patch('app.database.neo4j_advanced.advanced_neo4j_service') as mock_service:
            mock_trending = [
                {
                    "product_id": "prod-1",
                    "trend_score": 0.95,
                    "recent_interactions": 150,
                    "categories": ["electronics"]
                }
            ]
            mock_service.detect_trending_products.return_value = mock_trending
            
            response = await async_client.get(
                "/api/v1/recommendations/trending",
                headers=auth_headers
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "trending_products" in data


@pytest.mark.api
class TestHealthAndMonitoring:
    """Test health check and monitoring endpoints"""
    
    async def test_health_check(self, async_client: AsyncClient):
        """Test application health check"""
        response = await async_client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert "services" in data
        assert "timestamp" in data
    
    async def test_metrics_endpoint(self, async_client: AsyncClient, admin_headers):
        """Test metrics endpoint"""
        response = await async_client.get("/metrics", headers=admin_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "timestamp" in data
        assert "system" in data
        assert "application" in data


@pytest.mark.api
@pytest.mark.integration
class TestEndToEndWorkflows:
    """End-to-end API workflow tests"""
    
    async def test_complete_customer_journey(
        self, 
        async_client: AsyncClient, 
        mock_mongodb, 
        mock_neo4j, 
        mock_openai,
        test_user_data
    ):
        """Test complete customer journey from login to purchase recommendation"""
        
        # Step 1: Login (mock successful authentication)
        with patch('app.services.laravel_integration.laravel_client') as mock_laravel:
            mock_laravel.authenticate_user.return_value = test_user_data
            
            login_response = await async_client.post("/api/v1/auth/login", json={
                "email": "test@example.com",
                "password": "password123"
            })
            
            assert login_response.status_code == status.HTTP_200_OK
            auth_token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Step 2: Start chat conversation
        mock_mongodb.conversations.find_one.return_value = AsyncMock(return_value=None)
        mock_mongodb.conversations.insert_one.return_value = AsyncMock()
        mock_mongodb.conversations.update_one.return_value = AsyncMock()
        
        chat_response = await async_client.post(
            "/api/v1/chat/message",
            json={"message": "I'm looking for a gaming laptop under $1500"},
            headers=headers
        )
        
        assert chat_response.status_code == status.HTTP_200_OK
        conversation_id = chat_response.json()["conversation_id"]
        
        # Step 3: Record product interaction
        mock_neo4j.record_interaction.return_value = True
        
        interaction_response = await async_client.post(
            "/api/v1/recommendations/interactions",
            json={
                "product_id": "laptop-gaming-001",
                "interaction_type": "view"
            },
            headers=headers
        )
        
        assert interaction_response.status_code == status.HTTP_200_OK
        
        # Step 4: Get personalized recommendations
        mock_neo4j.get_user_recommendations.return_value = [
            {"product_id": "laptop-gaming-002", "score": 0.95}
        ]
        
        recommendations_response = await async_client.get(
            f"/api/v1/recommendations/users/{test_user_data['universal_id']}",
            headers=headers
        )
        
        assert recommendations_response.status_code == status.HTTP_200_OK
        recommendations = recommendations_response.json()["recommendations"]
        assert len(recommendations) > 0
    
    async def test_business_intelligence_workflow(
        self,
        async_client: AsyncClient,
        admin_headers,
        mock_laravel_client
    ):
        """Test complete business intelligence workflow"""
        
        # Mock Laravel analytics responses
        mock_laravel_client.get_sales_analytics.return_value = {
            "total_revenue": 100000.0,
            "growth_rate": 20.0,
            "total_orders": 1000,
            "daily_breakdown": []
        }
        
        # Step 1: Get sales analytics
        sales_response = await async_client.get(
            "/api/v1/business/analytics/sales",
            headers=admin_headers
        )
        assert sales_response.status_code == status.HTTP_200_OK
        
        # Step 2: Get business recommendations
        recommendations_response = await async_client.get(
            "/api/v1/business/recommendations",
            headers=admin_headers
        )
        assert recommendations_response.status_code == status.HTTP_200_OK
        
        # Step 3: Get business dashboard
        dashboard_response = await async_client.get(
            "/api/v1/business/dashboard",
            headers=admin_headers
        )
        assert dashboard_response.status_code == status.HTTP_200_OK
        
        dashboard_data = dashboard_response.json()["dashboard_data"]
        assert "sales_overview" in dashboard_data
        assert "key_metrics" in dashboard_data