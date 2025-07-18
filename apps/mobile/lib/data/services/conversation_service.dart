import 'dart:convert';
import 'dart:typed_data';
import 'package:dio/dio.dart';
import 'package:hive/hive.dart';
import 'package:logger/logger.dart';
import 'package:uuid/uuid.dart';
import '../models/conversation_model.dart';
import '../models/chat_message.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/constants/storage_keys.dart';

class ConversationService {
  static final ConversationService _instance = ConversationService._internal();
  factory ConversationService() => _instance;
  ConversationService._internal();

  final Logger _logger = Logger();
  final Dio _dio = Dio();
  final Uuid _uuid = Uuid();
  Box<Conversation>? _conversationBox;
  Box<ConversationMessage>? _messageBox;
  String? _accessToken;

  // Initialize Hive boxes
  Future<void> initialize() async {
    try {
      _conversationBox = await Hive.openBox<Conversation>(StorageKeys.conversationsBox);
      _messageBox = await Hive.openBox<ConversationMessage>(StorageKeys.messagesBox);
      _setupDioInterceptors();
      _logger.i('💾 Conversation service initialized successfully');
    } catch (e) {
      _logger.e('❌ Failed to initialize conversation service: $e');
      rethrow;
    }
  }

  // Set up Dio interceptors for authentication
  void _setupDioInterceptors() {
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
          
          _logger.d('Conversation Request: ${options.method} ${options.path}');
          handler.next(options);
        },
        onResponse: (response, handler) {
          _logger.d('Conversation Response: ${response.statusCode ?? 0} ${response.requestOptions.path}');
          handler.next(response);
        },
        onError: (error, handler) {
          _logger.e('Conversation Error: ${error.requestOptions.path} - ${error.message}');
          handler.next(error);
        },
      ),
    );
    
    // Add timeout
    _dio.options.connectTimeout = const Duration(seconds: 30);
    _dio.options.receiveTimeout = const Duration(seconds: 30);
    _dio.options.sendTimeout = const Duration(seconds: 30);
  }

  // Set access token for API calls
  void setAccessToken(String token) {
    _accessToken = token;
    _logger.i('🔑 Access token set for conversation service');
  }

  // Clear access token
  void clearAccessToken() {
    _accessToken = null;
    _logger.i('🔑 Access token cleared for conversation service');
  }

  // Get all conversations
  Future<List<Conversation>> getAllConversations() async {
    try {
      if (_conversationBox == null) await initialize();
      
      final conversations = _conversationBox!.values.toList();
      
      // Sort by last message time (newest first)
      conversations.sort((a, b) => b.lastMessageAt.compareTo(a.lastMessageAt));
      
      _logger.i('📋 Retrieved ${conversations.length} conversations');
      return conversations;
    } catch (e) {
      _logger.e('❌ Failed to get conversations: $e');
      return [];
    }
  }

  // Get paginated conversations from API
  Future<List<Conversation>> getConversationsFromAPI({
    String? userEmail,
    int page = 1,
    int limit = 20,
    String? search,
  }) async {
    try {
      if (userEmail == null) {
        throw Exception('User email is required');
      }
      
      final response = await _dio.get(
        ApiEndpoints.conversationsByUser(userEmail),
      );

      if (response.statusCode == 200) {
        final data = response.data;
        
        if (data['success'] == true) {
          final conversationsData = data['conversations'] as List<dynamic>;
          final conversations = conversationsData.map((convData) {
            return Conversation.fromBusinessApiJson(convData);
          }).toList();
          
          // Cache conversations locally
          await _cacheConversations(conversations);
          
          _logger.i('📡 Retrieved ${conversations.length} conversations from API');
          return conversations;
        } else {
          throw Exception('API returned success: false');
        }
      } else {
        _logger.w('⚠️ API returned ${response.statusCode}, using cached data');
        return await getAllConversations();
      }
    } catch (e) {
      _logger.e('❌ Failed to get conversations from API: $e');
      // Fallback to cached data
      return await getAllConversations();
    }
  }

  // Get specific conversation by ID
  Future<Conversation?> getConversation(String conversationId) async {
    try {
      if (_conversationBox == null) await initialize();
      
      // Try local cache first
      final cachedConversation = _conversationBox!.get(conversationId);
      if (cachedConversation != null) {
        _logger.i('📋 Retrieved conversation from cache: $conversationId');
        return cachedConversation;
      }
      
      // Since there's no single conversation endpoint, we can't fetch from API
      // The conversation should be available from the conversations list
      _logger.w('⚠️ Conversation $conversationId not found in cache and no single conversation API endpoint available');
      return null;
    } catch (e) {
      _logger.e('❌ Failed to get conversation $conversationId: $e');
      return null;
    }
  }

  // Send message using unified text-query endpoint (creates conversation if needed)
  Future<Map<String, dynamic>> sendMessage({
    required String userEmail,
    required String message,
    String? conversationId,
    ConversationType type = ConversationType.textChat,
  }) async {
    try {
      final requestData = {
        'message': message,
        'user_email': userEmail,
      };
      
      // Only add conversation_id if it exists (for continuing conversations)
      if (conversationId != null) {
        requestData['conversation_id'] = conversationId;
      }
      
      final response = await _dio.post(
        ApiEndpoints.businessAITextQuery,
        data: requestData,
      );

      if (response.statusCode == 200) {
        final data = response.data;
        
        _logger.i('💬 Message sent successfully');
        _logger.d('Response data: $data');
        return data;
      } else {
        throw Exception('Failed to send message: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ Failed to send message: $e');
      rethrow;
    }
  }

  // Create a new conversation (simplified to use text-query)
  Future<Conversation> createConversation({
    required String userEmail,
    String? title,
    ConversationType type = ConversationType.textChat,
    String? firstMessage,
  }) async {
    try {
      if (firstMessage != null) {
        // Use text-query to create conversation with first message
        final response = await sendMessage(
          userEmail: userEmail,
          message: firstMessage,
          conversationId: null, // No conversation ID = new conversation
          type: type,
        );
        
        final conversationId = response['conversation_id'] as String;
        final now = DateTime.now();
        
        final conversation = Conversation(
          id: conversationId,
          title: title ?? _generateTitle(firstMessage),
          preview: firstMessage,
          createdAt: now,
          lastMessageAt: now,
          messages: [], // Messages will be loaded from API
          type: type,
          userId: userEmail,
        );

        // Save locally
        if (_conversationBox == null) await initialize();
        await _conversationBox!.put(conversationId, conversation);
        
        _logger.i('💬 Created new conversation: $conversationId');
        return conversation;
      } else {
        // Create empty conversation locally (will be created on server when first message is sent)
        final conversationId = 'local_${_uuid.v4()}';
        final now = DateTime.now();
        
        final conversation = Conversation(
          id: conversationId,
          title: title ?? 'New Conversation',
          preview: 'New conversation started',
          createdAt: now,
          lastMessageAt: now,
          messages: [],
          type: type,
          userId: userEmail,
        );

        _logger.i('💬 Created local conversation: $conversationId');
        return conversation;
      }
    } catch (e) {
      _logger.e('❌ Failed to create conversation: $e');
      rethrow;
    }
  }

  // Add message to conversation
  Future<void> addMessageToConversation({
    required String conversationId,
    required String text,
    required bool isUser,
    bool hasAudio = false,
    Uint8List? audioData,
    MessageType type = MessageType.text,
  }) async {
    try {
      if (_conversationBox == null || _messageBox == null) await initialize();
      
      final messageId = _uuid.v4();
      final now = DateTime.now();
      
      final message = ConversationMessage(
        id: messageId,
        text: text,
        isUser: isUser,
        timestamp: now,
        hasAudio: hasAudio,
        audioData: audioData,
        conversationId: conversationId,
        type: type,
      );

      // Save message
      await _messageBox!.put(messageId, message);
      
      // Update conversation
      final conversation = await getConversation(conversationId);
      if (conversation != null) {
        final updatedConversation = conversation.copyWith(
          messages: [...conversation.messages, message],
          lastMessageAt: now,
          preview: _truncateText(text, 100),
        );
        
        await _conversationBox!.put(conversationId, updatedConversation);
      }
      
      _logger.i('💬 Added message to conversation $conversationId');
    } catch (e) {
      _logger.e('❌ Failed to add message to conversation: $e');
      rethrow;
    }
  }

  // Continue existing conversation via API (using text-query)
  Future<Map<String, dynamic>> continueConversation({
    required String conversationId,
    required String message,
    required String userEmail,
    bool isVoiceInput = false,
    Uint8List? audioData,
  }) async {
    try {
      // Use the unified sendMessage method
      final response = await sendMessage(
        userEmail: userEmail,
        message: message,
        conversationId: conversationId, // Include conversation ID to continue
      );
      
      _logger.i('📡 Continued conversation $conversationId via text-query');
      return response;
    } catch (e) {
      _logger.e('❌ Failed to continue conversation: $e');
      rethrow;
    }
  }

  // Delete conversation
  Future<void> deleteConversation(String conversationId, String userEmail) async {
    try {
      final response = await _dio.delete(
        ApiEndpoints.deleteConversation(conversationId),
        queryParameters: {
          'email': userEmail,
        },
      );

      if (response.statusCode == 200) {
        final data = response.data;
        
        if (data['success'] == true) {
          // Delete from local storage
          if (_conversationBox == null) await initialize();
          
          final conversation = await getConversation(conversationId);
          if (conversation != null) {
            // Delete all messages
            for (final message in conversation.messages) {
              await _messageBox!.delete(message.id);
            }
            
            // Delete conversation
            await _conversationBox!.delete(conversationId);
          }
          
          _logger.i('🗑️ Deleted conversation: $conversationId');
        } else {
          throw Exception('API returned success: false');
        }
      } else {
        throw Exception('Failed to delete conversation: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ Failed to delete conversation: $e');
      rethrow;
    }
  }

  // Update conversation title
  Future<void> updateConversationTitle(String conversationId, String title, String userEmail) async {
    try {
      final response = await _dio.put(
        ApiEndpoints.updateConversationTitle(conversationId),
        data: {
          'conversation_id': conversationId,
          'title': title,
          'email': userEmail,
        },
      );

      if (response.statusCode == 200) {
        final data = response.data;
        
        if (data['success'] == true) {
          // Update local storage if conversation exists in cache
          if (_conversationBox == null) await initialize();
          
          final cachedConversation = _conversationBox!.get(conversationId);
          if (cachedConversation != null) {
            final updatedConversation = cachedConversation.copyWith(title: title);
            await _conversationBox!.put(conversationId, updatedConversation);
          }
          
          _logger.i('✏️ Updated conversation title: $conversationId');
        } else {
          throw Exception('API returned success: false');
        }
      } else {
        throw Exception('Failed to update conversation title: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ Failed to update conversation title: $e');
      rethrow;
    }
  }

  // Get conversation messages/history
  Future<List<ConversationMessage>> getConversationMessages(String conversationId, String userEmail) async {
    try {
      final response = await _dio.get(
        ApiEndpoints.conversationHistory(conversationId),
        queryParameters: {
          'email': userEmail,
        },
      );

      if (response.statusCode == 200) {
        final data = response.data;
        
        if (data['success'] == true) {
          final messagesData = data['messages'] as List<dynamic>? ?? [];
          final messages = messagesData.map((msgData) {
            return ConversationMessage.fromBusinessApiJson(msgData);
          }).toList();
          
          _logger.i('📨 Retrieved ${messages.length} messages for conversation: $conversationId');
          return messages;
        } else {
          throw Exception('API returned success: false');
        }
      } else {
        throw Exception('Failed to get conversation messages: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ Failed to get conversation messages: $e');
      return [];
    }
  }

  // Archive conversation
  Future<void> archiveConversation(String conversationId) async {
    try {
      final conversation = await getConversation(conversationId);
      if (conversation != null) {
        final updatedConversation = conversation.copyWith(isArchived: true);
        await _conversationBox!.put(conversationId, updatedConversation);
        _logger.i('📦 Archived conversation: $conversationId');
      }
    } catch (e) {
      _logger.e('❌ Failed to archive conversation: $e');
      rethrow;
    }
  }

  // Search conversations
  Future<List<Conversation>> searchConversations(String query) async {
    try {
      final allConversations = await getAllConversations();
      
      return allConversations.where((conversation) {
        return conversation.title.toLowerCase().contains(query.toLowerCase()) ||
               conversation.preview.toLowerCase().contains(query.toLowerCase()) ||
               conversation.messages.any((message) =>
                   message.text.toLowerCase().contains(query.toLowerCase()));
      }).toList();
    } catch (e) {
      _logger.e('❌ Failed to search conversations: $e');
      return [];
    }
  }

  // Helper methods
  Future<void> _cacheConversations(List<Conversation> conversations) async {
    try {
      if (_conversationBox == null) await initialize();
      
      for (final conversation in conversations) {
        await _conversationBox!.put(conversation.id, conversation);
      }
      
      _logger.i('💾 Cached ${conversations.length} conversations');
    } catch (e) {
      _logger.e('❌ Failed to cache conversations: $e');
    }
  }

  String _generateTitle(String firstMessage) {
    if (firstMessage.length <= 30) {
      return firstMessage;
    }
    return '${firstMessage.substring(0, 30)}...';
  }

  String _truncateText(String text, int maxLength) {
    if (text.length <= maxLength) {
      return text;
    }
    return '${text.substring(0, maxLength)}...';
  }

  // Get conversation statistics
  Future<Map<String, dynamic>> getConversationStats() async {
    try {
      final conversations = await getAllConversations();
      final totalMessages = conversations.fold<int>(
        0,
        (sum, conversation) => sum + conversation.messages.length,
      );
      
      return {
        'total_conversations': conversations.length,
        'total_messages': totalMessages,
        'voice_conversations': conversations.where((c) => c.type == ConversationType.voiceChat).length,
        'text_conversations': conversations.where((c) => c.type == ConversationType.textChat).length,
        'archived_conversations': conversations.where((c) => c.isArchived).length,
      };
    } catch (e) {
      _logger.e('❌ Failed to get conversation stats: $e');
      return {};
    }
  }

  // Dispose resources
  Future<void> dispose() async {
    await _conversationBox?.close();
    await _messageBox?.close();
    _logger.i('🔄 Conversation service disposed');
  }
}