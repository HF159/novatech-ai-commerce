import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/constants/app_constants.dart';
import '../models/conversation_model.dart';
import '../models/notification_model_simple.dart';
import '../models/user_model_simple.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal() {
    _dio = Dio();
    _setupInterceptors();
  }

  late final Dio _dio;
  final Logger _logger = Logger();
  String? _accessToken;

  void _setupInterceptors() {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          // Add authorization header if token exists
          if (_accessToken != null) {
            options.headers['Authorization'] = 'Bearer $_accessToken';
          }
          
          // Add common headers
          options.headers['Content-Type'] = 'application/json';
          options.headers['Accept'] = 'application/json';
          options.headers['User-Agent'] = '${AppConstants.appName}/${AppConstants.appVersion}';
          
          _logger.d('API Request: ${options.method} ${options.path}');
          handler.next(options);
        },
        onResponse: (response, handler) {
          _logger.d('API Response: ${response.statusCode ?? 0} ${response.requestOptions.path}');
          handler.next(response);
        },
        onError: (error, handler) {
          _logger.e('API Error: ${error.requestOptions.path} - ${error.message}');
          handler.next(error);
        },
      ),
    );
    
    // Add timeout
    _dio.options.connectTimeout = const Duration(seconds: 30);
    _dio.options.receiveTimeout = const Duration(seconds: 30);
    _dio.options.sendTimeout = const Duration(seconds: 30);
  }

  void setAccessToken(String token) {
    _accessToken = token;
  }

  void clearAccessToken() {
    _accessToken = null;
  }

  // Authentication Methods
  Future<Map<String, dynamic>> login(String email, String password) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.login,
        data: {
          'email': email,
          'password': password,
        },
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        if (data['access_token'] != null) {
          setAccessToken(data['access_token']);
        }
        return data;
      }
      
      throw ApiException('Login failed', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Map<String, dynamic>> register({
    required String name,
    required String email,
    required String password,
    String? businessName,
    String? businessCategory,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.register,
        data: {
          'name': name,
          'email': email,
          'password': password,
          if (businessName != null) 'business_name': businessName,
          if (businessCategory != null) 'business_category': businessCategory,
        },
      );
      
      if ((response.statusCode ?? 0) == 201) {
        return response.data as Map<String, dynamic>;
      }
      
      throw ApiException('Registration failed', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<void> logout() async {
    try {
      await _dio.post(ApiEndpoints.logout);
      clearAccessToken();
    } on DioException catch (e) {
      _logger.w('Logout error: ${e.message}');
      // Clear token even if logout fails
      clearAccessToken();
    }
  }

  Future<User> getUserProfile() async {
    try {
      final response = await _dio.get(ApiEndpoints.userProfile);
      
      if ((response.statusCode ?? 0) == 200) {
        return User.fromJson(response.data as Map<String, dynamic>);
      }
      
      throw ApiException('Failed to fetch user profile', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Voice & Conversation Methods
  Future<Map<String, dynamic>> sendVoiceMessage({
    required String conversationId,
    required Uint8List audioData,
    bool enableRealTimeUpdates = true,
  }) async {
    try {
      final formData = FormData.fromMap({
        'conversation_id': conversationId,
        'audio': MultipartFile.fromBytes(
          audioData,
          filename: 'voice_message.wav',
        ),
        'enable_real_time_updates': enableRealTimeUpdates,
      });

      final response = await _dio.post(
        ApiEndpoints.voiceMessage,
        data: formData,
        options: Options(
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        ),
      );

      if ((response.statusCode ?? 0) == 200) {
        return response.data as Map<String, dynamic>;
      }

      throw ApiException('Failed to send voice message', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Map<String, dynamic>> sendTextMessage({
    required String conversationId,
    required String message,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.textMessage,
        data: {
          'conversation_id': conversationId,
          'message': message,
        },
      );

      if ((response.statusCode ?? 0) == 200) {
        return response.data as Map<String, dynamic>;
      }

      throw ApiException('Failed to send text message', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<List<Conversation>> getConversations({
    int limit = 50,
    int offset = 0,
  }) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.conversations,
        queryParameters: {
          'limit': limit,
          'offset': offset,
        },
      );

      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        final conversations = (data['conversations'] as List<dynamic>)
            .map((e) => Conversation.fromJson(e as Map<String, dynamic>))
            .toList();
        return conversations;
      }

      throw ApiException('Failed to fetch conversations', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Conversation> getConversation(String conversationId) async {
    try {
      final response = await _dio.get(ApiEndpoints.conversation(conversationId));

      if ((response.statusCode ?? 0) == 200) {
        return Conversation.fromJson(response.data as Map<String, dynamic>);
      }

      throw ApiException('Failed to fetch conversation', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Notification Methods
  Future<List<AppNotification>> getNotifications({
    int limit = 50,
    int offset = 0,
    NotificationCategory? category,
  }) async {
    try {
      final queryParams = <String, dynamic>{
        'limit': limit,
        'offset': offset,
      };
      
      if (category != null) {
        queryParams['category'] = category.toString().split('.').last;
      }

      final response = await _dio.get(
        ApiEndpoints.notifications,
        queryParameters: queryParams,
      );

      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        final notifications = (data['notifications'] as List<dynamic>)
            .map((e) => AppNotification.fromJson(e as Map<String, dynamic>))
            .toList();
        return notifications;
      }

      throw ApiException('Failed to fetch notifications', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<void> markNotificationAsRead(String notificationId) async {
    try {
      final response = await _dio.put(ApiEndpoints.markAsRead(notificationId));

      if ((response.statusCode ?? 0) != 200) {
        throw ApiException('Failed to mark notification as read', response.statusCode ?? 0);
      }
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<void> markAllNotificationsAsRead() async {
    try {
      final response = await _dio.put(ApiEndpoints.markAllRead);

      if ((response.statusCode ?? 0) != 200) {
        throw ApiException('Failed to mark all notifications as read', response.statusCode ?? 0);
      }
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Business Intelligence Methods
  Future<Map<String, dynamic>> getBusinessAnalytics({
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    try {
      final queryParams = <String, dynamic>{};
      
      if (startDate != null) {
        queryParams['start_date'] = startDate.toIso8601String();
      }
      if (endDate != null) {
        queryParams['end_date'] = endDate.toIso8601String();
      }

      final response = await _dio.get(
        ApiEndpoints.businessAnalytics,
        queryParameters: queryParams,
      );

      if ((response.statusCode ?? 0) == 200) {
        return response.data as Map<String, dynamic>;
      }

      throw ApiException('Failed to fetch business analytics', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Map<String, dynamic>> getSalesMetrics() async {
    try {
      final response = await _dio.get(ApiEndpoints.salesMetrics);

      if ((response.statusCode ?? 0) == 200) {
        return response.data as Map<String, dynamic>;
      }

      throw ApiException('Failed to fetch sales metrics', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Map<String, dynamic>> getRevenueAnalysis() async {
    try {
      final response = await _dio.get(ApiEndpoints.revenueAnalysis);

      if ((response.statusCode ?? 0) == 200) {
        return response.data as Map<String, dynamic>;
      }

      throw ApiException('Failed to fetch revenue analysis', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Audio Processing Methods
  Future<String> transcribeAudio(Uint8List audioData) async {
    try {
      final formData = FormData.fromMap({
        'audio': MultipartFile.fromBytes(
          audioData,
          filename: 'audio.wav',
        ),
      });

      final response = await _dio.post(
        ApiEndpoints.audioTranscribe,
        data: formData,
        options: Options(
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        ),
      );

      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        return data['transcription'] as String;
      }

      throw ApiException('Failed to transcribe audio', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  Future<Uint8List> synthesizeAudio(String text, {
    String? voice,
    double? speed,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.audioSynthesize,
        data: {
          'text': text,
          if (voice != null) 'voice': voice,
          if (speed != null) 'speed': speed,
        },
        options: Options(
          responseType: ResponseType.bytes,
        ),
      );

      if ((response.statusCode ?? 0) == 200) {
        return Uint8List.fromList(response.data);
      }

      throw ApiException('Failed to synthesize audio', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Health Check
  Future<bool> checkHealth() async {
    try {
      final response = await _dio.get(ApiEndpoints.health);
      return (response.statusCode ?? 0) == 200;
    } on DioException catch (e) {
      _logger.w('Health check failed: ${e.message}');
      return false;
    }
  }

  // Error Handling
  ApiException _handleDioException(DioException e) {
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
        return ApiException('Connection timeout. Please check your internet connection.', 408);
      
      case DioExceptionType.badResponse:
        final statusCode = e.response?.statusCode ?? 0;
        final message = _getErrorMessage(e.response?.data, statusCode);
        return ApiException(message, statusCode);
      
      case DioExceptionType.cancel:
        return ApiException('Request was cancelled.', 0);
      
      case DioExceptionType.connectionError:
        return ApiException('No internet connection.', 0);
      
      default:
        return ApiException('An unexpected error occurred.', 0);
    }
  }

  String _getErrorMessage(dynamic responseData, int statusCode) {
    if (responseData is Map<String, dynamic>) {
      if (responseData.containsKey('message')) {
        return responseData['message'] as String;
      }
      if (responseData.containsKey('error')) {
        return responseData['error'] as String;
      }
    }

    switch (statusCode) {
      case 401:
        return 'Authentication failed. Please login again.';
      case 403:
        return 'Access denied. You don\'t have permission to perform this action.';
      case 404:
        return 'The requested resource was not found.';
      case 422:
        return 'Invalid data provided. Please check your input.';
      case 429:
        return 'Too many requests. Please try again later.';
      case 500:
        return 'Server error. Please try again later.';
      case 503:
        return 'Service temporarily unavailable. Please try again later.';
      default:
        return 'An error occurred. Please try again.';
    }
  }
}

class ApiException implements Exception {
  final String message;
  final int statusCode;

  ApiException(this.message, this.statusCode);

  @override
  String toString() => 'ApiException: $message (Status: $statusCode)';
}