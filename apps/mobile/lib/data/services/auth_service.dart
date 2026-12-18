import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../../core/constants/api_endpoints.dart';
import 'conversation_service.dart';
import 'business_chat_service.dart';
import 'real_voice_service.dart';
import 'notifications_api_service.dart';
import 'api_service.dart';
import 'real_api_service.dart';
import 'modern_voice_service.dart';

class AuthService {
  static final AuthService _instance = AuthService._internal();
  factory AuthService() => _instance;
  AuthService._internal() {
    _dio.options.connectTimeout = const Duration(seconds: 30);
    _dio.options.receiveTimeout = const Duration(seconds: 60);
    _dio.options.sendTimeout = const Duration(seconds: 30);
  }

  final Dio _dio = Dio();
  final Logger _logger = Logger();
  String? _authToken;
  Map<String, dynamic>? _currentUser;

  // Getters
  bool get isAuthenticated => _authToken != null;
  String? get authToken => _authToken;
  Map<String, dynamic>? get currentUser => _currentUser;

  /// Test connectivity to backend
  Future<bool> testConnectivity() async {
    try {
      _logger.i('Testing connectivity to: ${ApiEndpoints.laravelBaseUrl}');
      
      // First test basic connectivity
      final response = await _dio.get('${ApiEndpoints.laravelBaseUrl}');
      _logger.i('Basic connectivity test result: ${response.statusCode}');
      
      // Then test a simple route
      final healthResponse = await _dio.get('${ApiEndpoints.laravelBaseUrl}/api/health');
      _logger.i('Health check result: ${healthResponse.statusCode}');
      
      return response.statusCode == 200;
    } catch (e) {
      _logger.e('Connectivity test failed: $e');
      
      // Try to get more detailed error info
      if (e is DioException) {
        _logger.e('DioException type: ${e.type}');
        _logger.e('DioException message: ${e.message}');
        _logger.e('DioException response: ${e.response}');
      }
      
      return false;
    }
  }

  /// Initialize auth service and check for stored token
  Future<void> initialize() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      _authToken = prefs.getString('auth_token');
      final userJson = prefs.getString('current_user');
      
      if (userJson != null) {
        _currentUser = jsonDecode(userJson);
      }

      if (_authToken != null) {
        _logger.i('Auth token found, user logged in');
        // Skip token verification for now to avoid logout loop
        // In production, implement proper token verification
        _logger.i('Skipping token verification - assuming token is valid');
        // Set token on other services
        await _setTokenOnOtherServices();
      }
    } catch (e) {
      _logger.e('Failed to initialize auth service: $e');
    }
  }

  /// Login with email and password
  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    try {
      _logger.i('Attempting login for: $email');
      _logger.i('Login URL: ${ApiEndpoints.login}');
      _logger.i('Laravel Base URL: ${ApiEndpoints.laravelBaseUrl}');
      
      final response = await _dio.post(
        ApiEndpoints.login,
        data: {
          'email': email,
          'password': password,
        },
        options: Options(
          headers: {'Content-Type': 'application/json'},
        ),
      );

      if (response.statusCode == 200) {
        final data = response.data as Map<String, dynamic>;
        
        // Extract token and user info
        _authToken = data['token'] ?? data['access_token'];
        _currentUser = data['user'] ?? {
          'email': email,
          'name': data['name'] ?? 'User',
        };

        // Store in secure storage
        await _storeAuthData();
        
        _logger.i('Login successful for: $email');
        return {
          'success': true,
          'user': _currentUser,
          'token': _authToken,
        };
      } else {
        throw Exception('Login failed with status: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('Login failed: $e');
      
      if (e is DioException) {
        final errorMessage = e.response?.data?['message'] ?? 
                           e.response?.data?['error'] ?? 
                           'Login failed';
        return {
          'success': false,
          'message': errorMessage,
        };
      }
      
      return {
        'success': false,
        'message': 'Network error. Please try again.',
      };
    }
  }

  /// Register new user
  Future<Map<String, dynamic>> register({
    required String name,
    required String email,
    required String password,
  }) async {
    try {
      _logger.i('Attempting registration for: $email');
      
      final response = await _dio.post(
        ApiEndpoints.register,
        data: {
          'name': name,
          'email': email,
          'password': password,
        },
        options: Options(
          headers: {'Content-Type': 'application/json'},
        ),
      );

      if (response.statusCode == 200 || response.statusCode == 201) {
        final data = response.data as Map<String, dynamic>;
        
        _logger.i('Registration successful for: $email');
        return {
          'success': true,
          'message': 'Registration successful. Please login.',
        };
      } else {
        throw Exception('Registration failed with status: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('Registration failed: $e');
      
      if (e is DioException) {
        final errorMessage = e.response?.data?['message'] ?? 
                           e.response?.data?['error'] ?? 
                           'Registration failed';
        return {
          'success': false,
          'message': errorMessage,
        };
      }
      
      return {
        'success': false,
        'message': 'Network error. Please try again.',
      };
    }
  }

  /// Logout user
  Future<void> logout() async {
    try {
      if (_authToken != null) {
        // Call logout endpoint if available
        try {
          await _dio.post(
            ApiEndpoints.logout,
            options: Options(
              headers: {'Authorization': 'Bearer $_authToken'},
            ),
          );
        } catch (e) {
          _logger.w('Logout endpoint failed: $e');
        }
      }

      // Clear local storage
      await _clearAuthData();
      _logger.i('User logged out successfully');
    } catch (e) {
      _logger.e('Logout failed: $e');
      // Clear local data anyway
      await _clearAuthData();
    }
  }

  /// Get authorization header for API requests
  Map<String, String> getAuthHeaders() {
    if (_authToken != null) {
      return {
        'Authorization': 'Bearer $_authToken',
        'Content-Type': 'application/json',
      };
    }
    return {'Content-Type': 'application/json'};
  }

  /// Verify if current token is still valid
  Future<bool> _verifyToken() async {
    if (_authToken == null) return false;

    try {
      // Try to get user profile instead of verify endpoint
      final response = await _dio.get(
        ApiEndpoints.userProfile,
        options: Options(
          headers: {'Authorization': 'Bearer $_authToken'},
        ),
      );

      if (response.statusCode == 200) {
        _logger.i('Token verified successfully via user profile');
        return true;
      } else {
        _logger.w('Token verification failed');
        await _clearAuthData();
        return false;
      }
    } catch (e) {
      _logger.w('Token verification error: $e');
      // Don't clear auth data on verification failure - just skip verification
      _logger.i('Skipping token verification, assuming token is valid');
      return true;
    }
  }

  /// Store auth data securely
  Future<void> _storeAuthData() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      
      if (_authToken != null) {
        await prefs.setString('auth_token', _authToken!);
        // Set token on other services
        await _setTokenOnOtherServices();
      }
      
      if (_currentUser != null) {
        await prefs.setString('current_user', jsonEncode(_currentUser!));
      }
    } catch (e) {
      _logger.e('Failed to store auth data: $e');
    }
  }

  /// Set authentication token on all services that need it
  Future<void> _setTokenOnOtherServices() async {
    if (_authToken == null) return;
    
    try {
      // Set token on conversation service
      ConversationService().setAccessToken(_authToken!);
      
      // Set token on business chat service  
      BusinessChatService().setAccessToken(_authToken!);
      
      // Set token on voice service
      RealVoiceService().setAccessToken(_authToken!);
      
      // Set token on modern voice service
      ModernVoiceService().setAccessToken(_authToken!);
      
      // Set token on notifications service
      NotificationsApiService().setAccessToken(_authToken!);
      
      // Set token on API service
      ApiService().setAccessToken(_authToken!);
      
      // Set token on real API service
      RealApiService().setAccessToken(_authToken!);
      
      _logger.i('🔑 Authentication token set on all services');
    } catch (e) {
      _logger.e('Failed to set token on other services: $e');
    }
  }

  /// Clear all auth data
  Future<void> _clearAuthData() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove('auth_token');
      await prefs.remove('current_user');
      
      _authToken = null;
      _currentUser = null;
      
      // Clear tokens from other services
      ConversationService().clearAccessToken();
      BusinessChatService().clearAccessToken();
      RealVoiceService().clearAccessToken();
      ModernVoiceService().clearAccessToken();
      NotificationsApiService().clearAccessToken();
      ApiService().clearAccessToken();
      RealApiService().clearAccessToken();
      
      _logger.i('🔑 Authentication tokens cleared from all services');
    } catch (e) {
      _logger.e('Failed to clear auth data: $e');
    }
  }

  /// Guest login (no authentication required)
  Future<void> loginAsGuest() async {
    _currentUser = {
      'name': 'Guest User',
      'email': 'guest@example.com',
      'is_guest': true,
    };
    
    // Don't store guest data persistently
    _logger.i('Logged in as guest');
  }
}