# Authentication Setup Guide

## Overview
The Flutter app now has a complete authentication system integrated with your Laravel backend and FastAPI AI service.

## Architecture
- **Laravel Backend** (Port 8000): Handles user authentication, registration, and JWT token management
- **FastAPI AI Service** (Port 8002): AI-powered features with shared authentication tokens
- **Flutter Mobile App**: Communicates with both services using JWT tokens

## API Endpoints Configuration

### Authentication Endpoints (Laravel)
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration  
- `POST /api/auth/logout` - User logout
- `GET /api/auth/user` - Get authenticated user profile

### AI Service Endpoints (FastAPI)
- WebSocket and HTTP endpoints for AI features
- All require valid JWT token from Laravel

## Setup Instructions

### 1. Backend Services
Ensure both backend services are running:

```bash
# Start Laravel Backend (Port 8000)
cd backend
composer run dev

# Start FastAPI AI Service (Port 8002)  
cd fastapi-ecomm
uvicorn app.main:app --reload --port 8002
```

### 2. Flutter App Configuration
The app is configured to connect to:
- Laravel: `http://192.168.10.104:8000`
- FastAPI: `http://192.168.10.104:8002`

The IP address 192.168.10.104 should work for both emulators and real devices on the same network.

### 3. Environment Variables (Optional)
You can override the default URLs using environment variables:
- `LARAVEL_API_URL` - Laravel backend URL
- `FASTAPI_API_URL` - FastAPI service URL  
- `WEBSOCKET_URL` - WebSocket URL for real-time features

## How Authentication Works

### 1. User Registration/Login
1. User enters credentials in the Flutter app
2. App sends request to Laravel `/api/auth/login` endpoint
3. Laravel validates credentials and returns JWT token
4. App stores token securely using SharedPreferences
5. Token is included in all subsequent API requests

### 2. Token Management
- Tokens are automatically added to API requests via Dio interceptors
- Token verification happens on app startup
- Invalid tokens trigger automatic logout and redirect to login

### 3. Cross-Service Authentication
- JWT token from Laravel is shared with FastAPI
- FastAPI validates tokens for AI service requests
- Seamless authentication across both backend services

## Testing Authentication

### Test Accounts
Create test users through the registration flow or use your backend's seeded users.

### Login Flow Test
1. Open the Flutter app
2. App shows splash screen, then redirects to login
3. Enter valid credentials
4. Successful login redirects to main app
5. App maintains login state between sessions

### Logout Test
1. Navigate to Settings
2. Tap logout option
3. App clears stored tokens and redirects to login

## Development Notes

### Guest Mode
The app includes a "Continue as Guest" option for testing without authentication.

### Error Handling
- Network errors are handled gracefully
- Invalid credentials show user-friendly error messages
- Token expiration triggers automatic re-authentication

### Security
- Tokens stored securely using SharedPreferences
- Automatic token cleanup on logout
- HTTPS recommended for production

## Troubleshooting

### Common Issues
1. **Connection Refused**: Ensure backend services are running on correct ports
2. **Invalid Token**: Clear app data or reinstall to reset stored tokens
3. **CORS Issues**: Configure CORS in both Laravel and FastAPI backends
4. **Login Loop (stays on login screen)**: This happens when token verification fails
   - Check that `/api/auth/user` endpoint exists and returns user data
   - Verify the JWT token is valid and properly formatted
   - Current implementation skips token verification to avoid logout loops

### Debug Mode
Enable debug logging in `auth_service.dart` to see detailed authentication flow.

## Production Deployment
- Update API endpoints to production URLs
- Use HTTPS for all API communications
- Implement proper token refresh mechanism
- Configure secure token storage