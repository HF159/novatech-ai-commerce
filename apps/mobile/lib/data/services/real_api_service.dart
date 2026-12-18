import 'dart:convert';
import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import '../../core/constants/api_endpoints.dart';

class RealApiService {
  static final RealApiService _instance = RealApiService._internal();
  factory RealApiService() => _instance;
  RealApiService._internal() {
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
            _logger.d('🔑 Auth token added to request: ${options.path}');
          } else {
            _logger.w('⚠️  No auth token available for request: ${options.path}');
          }
          
          // Add common headers (but don't override Content-Type if already set)
          if (!options.headers.containsKey('Content-Type')) {
            options.headers['Content-Type'] = 'application/json';
          }
          options.headers['Accept'] = 'application/json';
          
          _logger.d('Real API Request: ${options.method} ${options.path}');
          _logger.d('Headers: ${options.headers}');
          handler.next(options);
        },
        onResponse: (response, handler) {
          _logger.d('Real API Response: ${response.statusCode ?? 0} ${response.requestOptions.path}');
          handler.next(response);
        },
        onError: (error, handler) {
          _logger.e('Real API Error: ${error.requestOptions.path} - ${error.message}');
          handler.next(error);
        },
      ),
    );
    
    // Add timeout - longer for AI operations
    _dio.options.connectTimeout = const Duration(seconds: 15);
    _dio.options.receiveTimeout = const Duration(seconds: 30); // AI queries can be slow
    _dio.options.sendTimeout = const Duration(seconds: 15);
  }

  /// Set access token for authenticated requests
  void setAccessToken(String token) {
    _accessToken = token;
  }

  /// Clear access token
  void clearAccessToken() {
    _accessToken = null;
  }

  // ========================
  // VOICE API ENDPOINTS
  // ========================

  /// Get available voices
  Future<Map<String, dynamic>> getAvailableVoices() async {
    try {
      final response = await _dio.get(ApiEndpoints.availableVoices);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved available voices');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get available voices', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get voice settings for the user
  Future<Map<String, dynamic>> getVoiceSettings() async {
    try {
      final response = await _dio.get(ApiEndpoints.voiceSettings);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved voice settings');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get voice settings', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Update voice settings
  Future<Map<String, dynamic>> updateVoiceSettings({
    required String preferredVoice,
    required double speechSpeed,
    required bool autoPlayResponses,
    int voiceInputTimeout = 5,
    bool backgroundNoiseReduction = true,
    String responseLanguage = 'en',
    bool voiceActivationEnabled = false,
  }) async {
    try {
      final formData = FormData.fromMap({
        'preferred_voice': preferredVoice,
        'speech_speed': speechSpeed,
        'auto_play_responses': autoPlayResponses,
        'voice_input_timeout': voiceInputTimeout,
        'background_noise_reduction': backgroundNoiseReduction,
        'response_language': responseLanguage,
        'voice_activation_enabled': voiceActivationEnabled,
      });

      final response = await _dio.put(
        ApiEndpoints.voiceSettings,
        data: formData,
        options: Options(
          validateStatus: (status) {
            return status != null && status < 500;
          },
        ),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Updated voice settings');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to update voice settings', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Test voice synthesis - returns audio bytes
  Future<Uint8List> testVoiceSynthesis({
    required String text,
    required String voice,
  }) async {
    try {
      final formData = FormData.fromMap({
        'text': text,
        'voice': voice,
      });

      final response = await _dio.post(
        ApiEndpoints.testVoice,
        data: formData,
        options: Options(
          responseType: ResponseType.bytes,
          validateStatus: (status) {
            return status != null && status < 500;
          },
        ),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Generated voice synthesis for text: ${text.substring(0, text.length > 50 ? 50 : text.length)}...');
        return response.data as Uint8List;
      }
      
      throw RealApiException('Failed to generate voice synthesis', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get voice health status
  Future<Map<String, dynamic>> getVoiceHealth() async {
    try {
      final response = await _dio.get(ApiEndpoints.voiceHealth);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved voice health status');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get voice health', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get voice statistics
  Future<Map<String, dynamic>> getVoiceStats() async {
    try {
      final response = await _dio.get(ApiEndpoints.voiceStats);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved voice statistics');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get voice stats', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // ========================
  // BUSINESS AI ENDPOINTS
  // ========================

  /// Send text query to business AI
  Future<Map<String, dynamic>> sendTextQuery({
    required String query,
    String? conversationId,
    String queryType = 'analytics',
    String priority = 'medium',
  }) async {
    try {
      final requestData = {
        'message': query,
        if (conversationId != null) 'conversation_id': conversationId,
      };
      
      _logger.d('Sending text query to: ${ApiEndpoints.textQuery}');
      _logger.d('Request data: $requestData');
      _logger.i('🔑 RealApiService token available: ${_accessToken != null ? "YES" : "NO"}');
      if (_accessToken != null) {
        _logger.i('🔑 RealApiService token preview: ${_accessToken!.substring(0, _accessToken!.length > 20 ? 20 : _accessToken!.length)}...');
      }
      
      final response = await _dio.post(
        ApiEndpoints.textQuery,
        data: requestData,
        options: Options(
          validateStatus: (status) {
            // Allow all status codes so we can see the actual error response
            return status != null && status < 500;
          },
        ),
      );
      
      _logger.d('Response status: ${response.statusCode}');
      _logger.d('Response data: ${response.data}');
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Sent text query successfully: ${query.substring(0, query.length > 50 ? 50 : query.length)}...');
        return response.data as Map<String, dynamic>;
      } else if ((response.statusCode ?? 0) == 422) {
        _logger.e('422 Validation Error - Response data: ${response.data}');
        throw RealApiException('Validation error: ${response.data}', response.statusCode ?? 0);
      }
      
      throw RealApiException('Failed to send text query - Status: ${response.statusCode}, Data: ${response.data}', response.statusCode ?? 0);
    } on DioException catch (e) {
      // Log the full error details for debugging
      _logger.e('DioException - Status: ${e.response?.statusCode}');
      _logger.e('DioException - Response data: ${e.response?.data}');
      _logger.e('DioException - Message: ${e.message}');
      
      throw _handleDioException(e);
    }
  }

  /// Send voice query to business AI (audio file)
  Future<Map<String, dynamic>> sendVoiceQuery({
    required Uint8List audioData,
    String queryType = 'analytics',
    String fileName = 'voice_query.wav',
  }) async {
    try {
      final formData = FormData.fromMap({
        'audio_file': MultipartFile.fromBytes(
          audioData,
          filename: fileName,
          contentType: DioMediaType('audio', 'wav'),
        ),
        'query_type': queryType,
      });

      _logger.d('Sending voice query to: ${ApiEndpoints.voiceQuery}');
      _logger.d('Query type: $queryType, File: $fileName');

      final response = await _dio.post(
        ApiEndpoints.voiceQuery,
        data: formData,
        options: Options(
          validateStatus: (status) {
            // Allow all status codes so we can see the actual error response
            return status != null && status < 500;
          },
        ),
      );
      
      _logger.d('Response status: ${response.statusCode}');
      _logger.d('Response data: ${response.data}');
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Sent voice query successfully');
        return response.data as Map<String, dynamic>;
      } else if ((response.statusCode ?? 0) == 422) {
        _logger.e('422 Validation Error - Response data: ${response.data}');
        throw RealApiException('Validation error: ${response.data}', response.statusCode ?? 0);
      }
      
      throw RealApiException('Failed to send voice query - Status: ${response.statusCode}, Data: ${response.data}', response.statusCode ?? 0);
    } on DioException catch (e) {
      // Log the full error details for debugging
      _logger.e('DioException - Status: ${e.response?.statusCode}');
      _logger.e('DioException - Response data: ${e.response?.data}');
      _logger.e('DioException - Message: ${e.message}');
      
      throw _handleDioException(e);
    }
  }

  /// Get AI capabilities
  Future<Map<String, dynamic>> getAICapabilities() async {
    try {
      final response = await _dio.get(ApiEndpoints.aiCapabilities);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved AI capabilities');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get AI capabilities', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get sales forecast
  Future<Map<String, dynamic>> getSalesForecast({int days = 30}) async {
    try {
      final response = await _dio.get(ApiEndpoints.salesForecastWithDays(days: days));
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved sales forecast for $days days');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get sales forecast', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get customer churn analysis
  Future<Map<String, dynamic>> getCustomerChurn() async {
    try {
      final response = await _dio.get(ApiEndpoints.customerChurn);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved customer churn analysis');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get customer churn', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get inventory prediction
  Future<Map<String, dynamic>> getInventoryPrediction() async {
    try {
      final response = await _dio.get(ApiEndpoints.inventoryPrediction);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved inventory prediction');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get inventory prediction', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // ========================
  // FLUTTER API ENDPOINTS
  // ========================

  /// Get chat sessions
  Future<List<Map<String, dynamic>>> getChatSessions({int limit = 20, int offset = 0}) async {
    try {
      final response = await _dio.get('${ApiEndpoints.flutterChatSessions}?limit=$limit&offset=$offset');
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved $limit chat sessions');
        // Assuming the response is a list or has a list property
        final data = response.data;
        if (data is List) {
          return data.cast<Map<String, dynamic>>();
        } else if (data is Map && data['sessions'] != null) {
          return (data['sessions'] as List).cast<Map<String, dynamic>>();
        }
        return [];
      }
      
      throw RealApiException('Failed to get chat sessions', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get business settings
  Future<Map<String, dynamic>> getBusinessSettings() async {
    try {
      final response = await _dio.get(ApiEndpoints.flutterBusinessSettings);
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Retrieved business settings');
        return response.data as Map<String, dynamic>;
      }
      
      throw RealApiException('Failed to get business settings', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // ========================
  // HEALTH CHECK
  // ========================

  /// Check API health
  Future<bool> checkHealth() async {
    try {
      final response = await _dio.get(ApiEndpoints.health);
      return (response.statusCode ?? 0) == 200;
    } on DioException catch (e) {
      _logger.w('Health check failed: ${e.message}');
      return false;
    }
  }

  /// Check voice health specifically
  Future<bool> checkVoiceHealth() async {
    try {
      final healthData = await getVoiceHealth();
      return healthData['status'] == 'healthy';
    } catch (e) {
      _logger.w('Voice health check failed: $e');
      return false;
    }
  }

  // ========================
  // ERROR HANDLING
  // ========================

  RealApiException _handleDioException(DioException e) {
    if (e.response != null) {
      final data = e.response?.data;
      if (data is Map<String, dynamic>) {
        return RealApiException(
          data['message'] ?? data['detail'] ?? e.message ?? 'Unknown error',
          e.response?.statusCode ?? 0,
        );
      }
    }
    return RealApiException(e.message ?? 'Network error', 0);
  }
}

class RealApiException implements Exception {
  final String message;
  final int statusCode;

  RealApiException(this.message, this.statusCode);

  @override
  String toString() => 'RealApiException: $message (Status: $statusCode)';
}