import 'dart:convert';
import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import '../../core/constants/api_endpoints.dart';
import '../models/chat_message.dart';
import '../models/chat_session.dart';
import '../models/business_conversation.dart';
import 'user_service.dart';

class BusinessChatService {
  static final BusinessChatService _instance = BusinessChatService._internal();
  factory BusinessChatService() => _instance;
  BusinessChatService._internal() {
    _dio = Dio();
    _setupInterceptors();
  }

  late final Dio _dio;
  final Logger _logger = Logger();
  final UserService _userService = UserService();
  String? _accessToken;
  String? _currentSessionId;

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
          
          _logger.d('Business Chat Request: ${options.method} ${options.path}');
          handler.next(options);
        },
        onResponse: (response, handler) {
          _logger.d('Business Chat Response: ${response.statusCode ?? 0} ${response.requestOptions.path}');
          handler.next(response);
        },
        onError: (error, handler) {
          _logger.e('Business Chat Error: ${error.requestOptions.path} - ${error.message}');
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

  // Create a new chat session
  Future<ChatSession> createChatSession({
    String? sessionName,
    String businessFocus = "analytics",
  }) async {
    try {
      final requestData = <String, dynamic>{
        'business_focus': businessFocus,
      };
      
      if (sessionName != null) {
        requestData['session_name'] = sessionName;
      }

      final response = await _dio.post(
        ApiEndpoints.chatSessions,
        data: requestData,
      );
      
      if ((response.statusCode ?? 0) == 200 || (response.statusCode ?? 0) == 201) {
        final data = response.data as Map<String, dynamic>;
        final session = ChatSession.fromJson(data);
        _currentSessionId = session.sessionId;
        _logger.i('Chat session created: $_currentSessionId');
        return session;
      }
      
      throw BusinessChatException('Failed to create chat session', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Send a text message to the current session
  Future<Map<String, dynamic>> sendTextMessage({
    required String message,
    String? sessionId,
    bool voiceEnabled = false,
    String priority = "normal",
  }) async {
    try {
      final targetSessionId = sessionId ?? _currentSessionId;
      if (targetSessionId == null) {
        throw BusinessChatException('No active session. Create a session first.', 400);
      }

      final response = await _dio.post(
        ApiEndpoints.chatSessionMessages(targetSessionId),
        data: {
          'message': message,
          'voice_enabled': voiceEnabled,
          'priority': priority,
        },
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Text message sent successfully');
        return data;
      }
      
      throw BusinessChatException('Failed to send text message', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Send a voice message (audio data) to the current session
  Future<Map<String, dynamic>> sendVoiceMessage({
    required Uint8List audioData,
    String? sessionId,
    bool enableVoiceResponse = true,
    String voicePreference = 'alloy',
  }) async {
    try {
      final targetSessionId = sessionId ?? _currentSessionId;
      if (targetSessionId == null) {
        throw BusinessChatException('No active session. Create a session first.', 400);
      }

      final formData = FormData.fromMap({
        'audio': MultipartFile.fromBytes(
          audioData,
          filename: 'voice_message.wav',
          contentType: DioMediaType('audio', 'wav'),
        ),
        'enable_voice_response': enableVoiceResponse,
        'voice_preference': voicePreference,
      });

      final response = await _dio.post(
        ApiEndpoints.chatSessionMessages(targetSessionId),
        data: formData,
        options: Options(
          contentType: 'multipart/form-data',
        ),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Voice message sent successfully');
        return data;
      }
      
      throw BusinessChatException('Failed to send voice message', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get all chat sessions for the user
  Future<List<ChatSession>> getChatSessions({bool includeExpired = false}) async {
    try {
      final response = await _dio.get(
        '${ApiEndpoints.chatSessions}?include_expired=$includeExpired',
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as List<dynamic>;
        _logger.i('Retrieved ${data.length} chat sessions');
        return data.map((json) => ChatSession.fromJson(json)).toList();
      }
      
      throw BusinessChatException('Failed to get chat sessions', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get a specific chat session with its messages
  Future<ChatSessionWithMessages> getChatSession(String sessionId) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.chatSession(sessionId),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Retrieved chat session: $sessionId');
        return ChatSessionWithMessages.fromJson(data);
      }
      
      throw BusinessChatException('Failed to get chat session', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get messages for a specific chat session
  Future<List<ChatSessionMessage>> getChatSessionMessages({
    required String sessionId,
    int limit = 50,
  }) async {
    try {
      final response = await _dio.get(
        '${ApiEndpoints.chatSessionMessages(sessionId)}?limit=$limit',
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as List<dynamic>;
        _logger.i('Retrieved ${data.length} messages for session: $sessionId');
        return data.map((json) => ChatSessionMessage.fromJson(json)).toList();
      }
      
      throw BusinessChatException('Failed to get chat session messages', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Archive (delete) a chat session
  Future<bool> archiveChatSession(String sessionId) async {
    try {
      final response = await _dio.delete(
        ApiEndpoints.chatSession(sessionId),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Chat session archived: $sessionId');
        if (_currentSessionId == sessionId) {
          _currentSessionId = null;
        }
        return true;
      }
      
      throw BusinessChatException('Failed to archive chat session', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Check health of the API
  Future<bool> checkHealth() async {
    try {
      final response = await _dio.get(ApiEndpoints.health);
      return (response.statusCode ?? 0) == 200;
    } on DioException catch (e) {
      _logger.w('Health check failed: ${e.message}');
      return false;
    }
  }

  // Get voice capabilities
  Future<Map<String, dynamic>> getVoiceCapabilities() async {
    try {
      final response = await _dio.get(ApiEndpoints.voiceCapabilities);
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Retrieved voice capabilities');
        return data;
      }
      
      throw BusinessChatException('Failed to get voice capabilities', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get available voices
  Future<Map<String, dynamic>> getAvailableVoices() async {
    try {
      final response = await _dio.get(ApiEndpoints.availableVoices);
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Retrieved available voices');
        return data;
      }
      
      throw BusinessChatException('Failed to get available voices', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Helper method to convert API message format to ChatMessage model
  ChatMessage convertTochatMessage(Map<String, dynamic> apiMessage) {
    return ChatMessage(
      id: apiMessage['message_id'],
      text: apiMessage['content'],
      isUser: apiMessage['role'] == 'user',
      timestamp: DateTime.parse(apiMessage['timestamp']),
      isVoice: apiMessage['is_voice'] ?? false,
      audioUrl: apiMessage['voice_response_url'],
    );
  }

  // Get current session ID
  String? get currentSessionId => _currentSessionId;

  // Set current session ID
  void setCurrentSessionId(String sessionId) {
    _currentSessionId = sessionId;
  }

  // ==========================================
  // BUSINESS AI CONVERSATION METHODS (Updated for new API)
  // ==========================================

  // Create new Business AI conversation
  Future<BusinessAIResponse> createBusinessConversation({
    String? initialMessage,
    String conversationType = 'support',
  }) async {
    try {
      final requestData = {
        'email': _userService.userEmail,
        'conversation_type': conversationType,
      };
      
      if (initialMessage != null && initialMessage.trim().isNotEmpty) {
        requestData['initial_message'] = initialMessage;
      }

      final response = await _dio.post(
        ApiEndpoints.createBusinessConversation,
        data: requestData,
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Business AI conversation created successfully');
        return BusinessAIResponse.fromJson(data);
      }
      
      throw BusinessChatException('Failed to create business conversation', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Continue existing Business AI conversation
  Future<BusinessAIResponse> continueBusinessConversation({
    required String conversationId,
    required String message,
  }) async {
    try {
      final response = await _dio.post(
        ApiEndpoints.continueBusinessConversation,
        data: {
          'conversation_id': conversationId,
          'message': message,
          'email': _userService.userEmail,
        },
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Business AI conversation continued successfully');
        return BusinessAIResponse.fromJson(data);
      }
      
      throw BusinessChatException('Failed to continue business conversation', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get conversation history for Business AI conversation
  Future<BusinessConversation> getBusinessConversationHistory(String conversationId) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.conversationHistory(conversationId),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as Map<String, dynamic>;
        _logger.i('Retrieved business conversation history: $conversationId');
        return BusinessConversation.fromJson(data);
      }
      
      throw BusinessChatException('Failed to get conversation history', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Clear/Delete a Business AI conversation
  Future<bool> clearBusinessConversation(String conversationId) async {
    try {
      final response = await _dio.delete(
        ApiEndpoints.deleteConversation(conversationId),
      );
      
      if ((response.statusCode ?? 0) == 200) {
        _logger.i('Business conversation cleared: $conversationId');
        return true;
      }
      
      throw BusinessChatException('Failed to clear conversation', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get all Business AI conversations (when API becomes available)
  Future<List<ConversationSummary>> getAllBusinessConversations() async {
    try {
      final response = await _dio.get(ApiEndpoints.allBusinessConversations);
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as List<dynamic>;
        _logger.i('Retrieved ${data.length} business conversations');
        return data.map((json) => ConversationSummary.fromJson(json)).toList();
      }
      
      throw BusinessChatException('Failed to get conversations', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Get conversations by user email - now uses current user
  Future<List<ConversationSummary>> getConversationsByUser([String? email]) async {
    try {
      final userEmail = email ?? _userService.userEmail;
      final response = await _dio.get(ApiEndpoints.conversationsByUser(userEmail));
      
      if ((response.statusCode ?? 0) == 200) {
        final data = response.data as List<dynamic>;
        _logger.i('Retrieved ${data.length} conversations for user: $userEmail');
        return data.map((json) => ConversationSummary.fromJson(json)).toList();
      }
      
      throw BusinessChatException('Failed to get user conversations', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  // Start a fresh conversation (helper method) - Updated to use new API
  Future<BusinessAIResponse> startFreshConversation(String message) async {
    return await createBusinessConversation(
      initialMessage: message,
      conversationType: 'support',
    );
  }

  // Continue existing conversation (helper method) - Updated to use new API
  Future<BusinessAIResponse> continueConversation({
    required String conversationId,
    required String message,
  }) async {
    return await continueBusinessConversation(
      conversationId: conversationId,
      message: message,
    );
  }

  // Legacy method support (for backward compatibility)
  @Deprecated('Use createBusinessConversation or continueBusinessConversation instead')
  Future<BusinessAIResponse> sendBusinessAIMessage({
    required String message,
    String? conversationId,
  }) async {
    if (conversationId == null) {
      return await createBusinessConversation(initialMessage: message);
    } else {
      return await continueBusinessConversation(
        conversationId: conversationId,
        message: message,
      );
    }
  }

  // Error handling
  BusinessChatException _handleDioException(DioException e) {
    if (e.response != null) {
      final data = e.response?.data;
      if (data is Map<String, dynamic>) {
        return BusinessChatException(
          data['message'] ?? e.message ?? 'Unknown error',
          e.response?.statusCode ?? 0,
        );
      }
    }
    return BusinessChatException(e.message ?? 'Network error', 0);
  }
}

class BusinessChatException implements Exception {
  final String message;
  final int statusCode;

  BusinessChatException(this.message, this.statusCode);

  @override
  String toString() => 'BusinessChatException: $message (Status: $statusCode)';
}