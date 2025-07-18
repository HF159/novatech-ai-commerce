# 📱 Flutter Implementation Guide - Business AI Conversation System

## 🎯 Complete Conversation Flow for Flutter

This guide provides everything you need to implement the conversation system in your Flutter app.

## 🌐 API Base Configuration

```dart
class ApiConfig {
  static const String baseUrl = 'http://localhost:8001'; // Change to your server URL
  static const String apiPrefix = '/api/v1/business-ai';
  
  // Full endpoints
  static const String createConversation = '$apiPrefix/conversations/create';
  static const String continueConversation = '$apiPrefix/conversations/continue';
  static const String getConversationHistory = '$apiPrefix/conversations';
  static const String getUserConversations = '$apiPrefix/conversations/user';
  static const String deleteConversation = '$apiPrefix/conversations';
}
```

## 📋 Data Models

### 1. Conversation Models
```dart
class Conversation {
  final String conversationId;
  final String email;
  final String conversationType;
  final int messageCount;
  final DateTime createdAt;
  final DateTime updatedAt;
  final String preview;
  final String status;
  final List<Message> messages;

  Conversation({
    required this.conversationId,
    required this.email,
    required this.conversationType,
    required this.messageCount,
    required this.createdAt,
    required this.updatedAt,
    required this.preview,
    this.status = 'active',
    this.messages = const [],
  });

  factory Conversation.fromJson(Map<String, dynamic> json) {
    return Conversation(
      conversationId: json['conversation_id'] ?? '',
      email: json['email'] ?? '',
      conversationType: json['conversation_type'] ?? 'general',
      messageCount: json['message_count'] ?? 0,
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: DateTime.parse(json['updated_at']),
      preview: json['preview'] ?? '',
      status: json['status'] ?? 'active',
      messages: (json['messages'] as List<dynamic>?)
          ?.map((m) => Message.fromJson(m))
          .toList() ?? [],
    );
  }
}

class Message {
  final String messageId;
  final String role; // 'user' or 'assistant'
  final String content;
  final DateTime timestamp;
  final String? userEmail;
  final MessageMetadata? metadata;

  Message({
    required this.messageId,
    required this.role,
    required this.content,
    required this.timestamp,
    this.userEmail,
    this.metadata,
  });

  factory Message.fromJson(Map<String, dynamic> json) {
    return Message(
      messageId: json['message_id'] ?? '',
      role: json['role'] ?? 'user',
      content: json['content'] ?? '',
      timestamp: DateTime.parse(json['timestamp']),
      userEmail: json['user_email'],
      metadata: json['metadata'] != null 
          ? MessageMetadata.fromJson(json['metadata'])
          : null,
    );
  }

  bool get isFromUser => role == 'user';
  bool get isFromAI => role == 'assistant';
}

class MessageMetadata {
  final double? processingTime;
  final int? tokensUsed;
  final String? userIntent;
  final List<FunctionCall>? functionCalls;

  MessageMetadata({
    this.processingTime,
    this.tokensUsed,
    this.userIntent,
    this.functionCalls,
  });

  factory MessageMetadata.fromJson(Map<String, dynamic> json) {
    return MessageMetadata(
      processingTime: json['processing_time']?.toDouble(),
      tokensUsed: json['tokens_used'],
      userIntent: json['user_intent'],
      functionCalls: (json['function_calls'] as List<dynamic>?)
          ?.map((f) => FunctionCall.fromJson(f))
          .toList(),
    );
  }
}

class FunctionCall {
  final String name;
  final Map<String, dynamic> arguments;
  final Map<String, dynamic> result;

  FunctionCall({
    required this.name,
    required this.arguments,
    required this.result,
  });

  factory FunctionCall.fromJson(Map<String, dynamic> json) {
    return FunctionCall(
      name: json['name'] ?? '',
      arguments: json['arguments'] ?? {},
      result: json['result'] ?? {},
    );
  }
}
```

### 2. API Response Models
```dart
class CreateConversationResponse {
  final bool success;
  final String conversationId;
  final String email;
  final String conversationType;
  final int messageCount;
  final DateTime createdAt;
  final bool initialMessageAdded;
  final AIResponse? aiResponse;

  CreateConversationResponse({
    required this.success,
    required this.conversationId,
    required this.email,
    required this.conversationType,
    required this.messageCount,
    required this.createdAt,
    required this.initialMessageAdded,
    this.aiResponse,
  });

  factory CreateConversationResponse.fromJson(Map<String, dynamic> json) {
    return CreateConversationResponse(
      success: json['success'] ?? false,
      conversationId: json['conversation_id'] ?? '',
      email: json['email'] ?? '',
      conversationType: json['conversation_type'] ?? 'general',
      messageCount: json['message_count'] ?? 0,
      createdAt: DateTime.parse(json['created_at']),
      initialMessageAdded: json['initial_message_added'] ?? false,
      aiResponse: json['ai_response'] != null 
          ? AIResponse.fromJson(json['ai_response'])
          : null,
    );
  }
}

class ContinueConversationResponse {
  final bool success;
  final String conversationId;
  final Message userMessageAdded;
  final AIResponse aiResponse;
  final int totalMessages;
  final DateTime updatedAt;
  final String conversationStatus;

  ContinueConversationResponse({
    required this.success,
    required this.conversationId,
    required this.userMessageAdded,
    required this.aiResponse,
    required this.totalMessages,
    required this.updatedAt,
    required this.conversationStatus,
  });

  factory ContinueConversationResponse.fromJson(Map<String, dynamic> json) {
    return ContinueConversationResponse(
      success: json['success'] ?? false,
      conversationId: json['conversation_id'] ?? '',
      userMessageAdded: Message.fromJson(json['user_message_added']),
      aiResponse: AIResponse.fromJson(json['ai_response']),
      totalMessages: json['total_messages'] ?? 0,
      updatedAt: DateTime.parse(json['updated_at']),
      conversationStatus: json['conversation_status'] ?? 'active',
    );
  }
}

class AIResponse {
  final String content;
  final String messageId;
  final double processingTime;
  final int tokensUsed;
  final String userIntent;
  final List<FunctionCall> functionCalls;
  final DateTime timestamp;
  final String? error;

  AIResponse({
    required this.content,
    required this.messageId,
    required this.processingTime,
    required this.tokensUsed,
    required this.userIntent,
    required this.functionCalls,
    required this.timestamp,
    this.error,
  });

  factory AIResponse.fromJson(Map<String, dynamic> json) {
    return AIResponse(
      content: json['content'] ?? '',
      messageId: json['message_id'] ?? '',
      processingTime: json['processing_time']?.toDouble() ?? 0.0,
      tokensUsed: json['tokens_used'] ?? 0,
      userIntent: json['user_intent'] ?? '',
      functionCalls: (json['function_calls'] as List<dynamic>?)
          ?.map((f) => FunctionCall.fromJson(f))
          .toList() ?? [],
      timestamp: DateTime.parse(json['timestamp']),
      error: json['error'],
    );
  }

  bool get hasError => error != null;
  bool get hasFunctionCalls => functionCalls.isNotEmpty;
}
```

## 🚀 API Service Implementation

```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

class ConversationService {
  final String baseUrl;
  final String userEmail;

  ConversationService({
    required this.baseUrl,
    required this.userEmail,
  });

  // 1. Create a new conversation
  Future<CreateConversationResponse> createConversation({
    required String initialMessage,
    String conversationType = 'general',
  }) async {
    final url = Uri.parse('$baseUrl${ApiConfig.createConversation}');
    
    final body = {
      'email': userEmail,
      'initial_message': initialMessage,
      'conversation_type': conversationType,
    };

    print('🚀 Creating conversation with: $body');

    try {
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: json.encode(body),
      );

      print('📥 Create response: ${response.statusCode} - ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        return CreateConversationResponse.fromJson(data);
      } else {
        throw Exception('Failed to create conversation: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Error creating conversation: $e');
      rethrow;
    }
  }

  // 2. Continue an existing conversation
  Future<ContinueConversationResponse> continueConversation({
    required String conversationId,
    required String message,
  }) async {
    final url = Uri.parse('$baseUrl${ApiConfig.continueConversation}');
    
    final body = {
      'conversation_id': conversationId,
      'message': message,
      'email': userEmail,
    };

    print('🚀 Continuing conversation: $conversationId with: $message');

    try {
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: json.encode(body),
      );

      print('📥 Continue response: ${response.statusCode} - ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        return ContinueConversationResponse.fromJson(data);
      } else {
        throw Exception('Failed to continue conversation: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Error continuing conversation: $e');
      rethrow;
    }
  }

  // 3. Get conversation history
  Future<List<Message>> getConversationHistory(String conversationId) async {
    final url = Uri.parse('$baseUrl${ApiConfig.getConversationHistory}/$conversationId/history');

    print('🚀 Getting history for: $conversationId');

    try {
      final response = await http.get(url);

      print('📥 History response: ${response.statusCode} - ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (data['success'] == true) {
          return (data['messages'] as List<dynamic>)
              .map((m) => Message.fromJson(m))
              .toList();
        } else {
          throw Exception('Failed to get conversation history');
        }
      } else {
        throw Exception('Failed to get conversation history: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Error getting conversation history: $e');
      rethrow;
    }
  }

  // 4. Get all conversations for user
  Future<List<Conversation>> getUserConversations() async {
    final url = Uri.parse('$baseUrl${ApiConfig.getUserConversations}/$userEmail');

    print('🚀 Getting conversations for: $userEmail');

    try {
      final response = await http.get(url);

      print('📥 User conversations response: ${response.statusCode} - ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (data['success'] == true) {
          return (data['conversations'] as List<dynamic>)
              .map((c) => Conversation.fromJson(c))
              .toList();
        } else {
          throw Exception('Failed to get user conversations');
        }
      } else {
        throw Exception('Failed to get user conversations: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Error getting user conversations: $e');
      rethrow;
    }
  }

  // 5. Delete a conversation
  Future<bool> deleteConversation(String conversationId) async {
    final url = Uri.parse('$baseUrl${ApiConfig.deleteConversation}/$conversationId?email=$userEmail');

    print('🚀 Deleting conversation: $conversationId');

    try {
      final response = await http.delete(url);

      print('📥 Delete response: ${response.statusCode} - ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        return data['success'] == true;
      } else {
        throw Exception('Failed to delete conversation: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Error deleting conversation: $e');
      return false;
    }
  }
}
```

## 🎮 State Management with Provider

```dart
import 'package:flutter/material.dart';

class ConversationProvider extends ChangeNotifier {
  final ConversationService _service;
  
  List<Conversation> _conversations = [];
  Conversation? _currentConversation;
  List<Message> _currentMessages = [];
  bool _isLoading = false;
  String? _error;

  ConversationProvider(this._service);

  // Getters
  List<Conversation> get conversations => _conversations;
  Conversation? get currentConversation => _currentConversation;
  List<Message> get currentMessages => _currentMessages;
  bool get isLoading => _isLoading;
  String? get error => _error;

  // Load all conversations
  Future<void> loadConversations() async {
    _setLoading(true);
    try {
      _conversations = await _service.getUserConversations();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // Create new conversation
  Future<void> createConversation(String initialMessage) async {
    _setLoading(true);
    try {
      final response = await _service.createConversation(
        initialMessage: initialMessage,
      );
      
      // Create conversation object
      final conversation = Conversation(
        conversationId: response.conversationId,
        email: response.email,
        conversationType: response.conversationType,
        messageCount: response.messageCount,
        createdAt: response.createdAt,
        updatedAt: response.createdAt,
        preview: initialMessage,
      );
      
      _currentConversation = conversation;
      _conversations.insert(0, conversation);
      
      // Initialize messages with user message and AI response
      _currentMessages = [
        Message(
          messageId: 'user_initial',
          role: 'user',
          content: initialMessage,
          timestamp: response.createdAt,
        ),
      ];
      
      // Add AI response if available
      if (response.aiResponse != null) {
        _currentMessages.add(
          Message(
            messageId: response.aiResponse!.messageId,
            role: 'assistant',
            content: response.aiResponse!.content,
            timestamp: response.aiResponse!.timestamp,
            metadata: MessageMetadata(
              processingTime: response.aiResponse!.processingTime,
              tokensUsed: response.aiResponse!.tokensUsed,
              userIntent: response.aiResponse!.userIntent,
              functionCalls: response.aiResponse!.functionCalls,
            ),
          ),
        );
      }
      
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // Continue conversation
  Future<void> sendMessage(String message) async {
    if (_currentConversation == null) return;
    
    _setLoading(true);
    try {
      final response = await _service.continueConversation(
        conversationId: _currentConversation!.conversationId,
        message: message,
      );
      
      // Add user message
      _currentMessages.add(response.userMessageAdded);
      
      // Add AI response
      _currentMessages.add(
        Message(
          messageId: response.aiResponse.messageId,
          role: 'assistant',
          content: response.aiResponse.content,
          timestamp: response.aiResponse.timestamp,
          metadata: MessageMetadata(
            processingTime: response.aiResponse.processingTime,
            tokensUsed: response.aiResponse.tokensUsed,
            userIntent: response.aiResponse.userIntent,
            functionCalls: response.aiResponse.functionCalls,
          ),
        ),
      );
      
      // Update conversation
      _currentConversation = _currentConversation!.copyWith(
        messageCount: response.totalMessages,
        updatedAt: response.updatedAt,
      );
      
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // Load conversation history
  Future<void> loadConversationHistory(String conversationId) async {
    _setLoading(true);
    try {
      _currentMessages = await _service.getConversationHistory(conversationId);
      _currentConversation = _conversations.firstWhere(
        (c) => c.conversationId == conversationId,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // Delete conversation
  Future<void> deleteConversation(String conversationId) async {
    _setLoading(true);
    try {
      final success = await _service.deleteConversation(conversationId);
      if (success) {
        _conversations.removeWhere((c) => c.conversationId == conversationId);
        if (_currentConversation?.conversationId == conversationId) {
          _currentConversation = null;
          _currentMessages = [];
        }
      }
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _setLoading(false);
    }
  }

  // Clear current conversation
  void clearCurrentConversation() {
    _currentConversation = null;
    _currentMessages = [];
    notifyListeners();
  }

  // Helper methods
  void _setLoading(bool loading) {
    _isLoading = loading;
    notifyListeners();
  }
}

// Extension for Conversation model
extension ConversationExtension on Conversation {
  Conversation copyWith({
    String? conversationId,
    String? email,
    String? conversationType,
    int? messageCount,
    DateTime? createdAt,
    DateTime? updatedAt,
    String? preview,
    String? status,
    List<Message>? messages,
  }) {
    return Conversation(
      conversationId: conversationId ?? this.conversationId,
      email: email ?? this.email,
      conversationType: conversationType ?? this.conversationType,
      messageCount: messageCount ?? this.messageCount,
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
      preview: preview ?? this.preview,
      status: status ?? this.status,
      messages: messages ?? this.messages,
    );
  }
}
```

## 🎨 UI Implementation Examples

### 1. Conversation List Screen
```dart
class ConversationListScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Business AI Conversations'),
        actions: [
          IconButton(
            icon: Icon(Icons.add),
            onPressed: () => _showCreateConversationDialog(context),
          ),
        ],
      ),
      body: Consumer<ConversationProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading) {
            return Center(child: CircularProgressIndicator());
          }
          
          if (provider.error != null) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.error, size: 48, color: Colors.red),
                  SizedBox(height: 16),
                  Text('Error: ${provider.error}'),
                  SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => provider.loadConversations(),
                    child: Text('Retry'),
                  ),
                ],
              ),
            );
          }
          
          if (provider.conversations.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.chat_bubble_outline, size: 48),
                  SizedBox(height: 16),
                  Text('No conversations yet'),
                  SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => _showCreateConversationDialog(context),
                    child: Text('Start New Conversation'),
                  ),
                ],
              ),
            );
          }
          
          return ListView.builder(
            itemCount: provider.conversations.length,
            itemBuilder: (context, index) {
              final conversation = provider.conversations[index];
              return ConversationTile(
                conversation: conversation,
                onTap: () => _openConversation(context, conversation),
                onDelete: () => _deleteConversation(context, conversation),
              );
            },
          );
        },
      ),
    );
  }

  void _showCreateConversationDialog(BuildContext context) {
    final controller = TextEditingController();
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Start New Conversation'),
        content: TextField(
          controller: controller,
          decoration: InputDecoration(
            hintText: 'Enter your question...',
          ),
          maxLines: 3,
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () {
              if (controller.text.isNotEmpty) {
                Provider.of<ConversationProvider>(context, listen: false)
                    .createConversation(controller.text);
                Navigator.pop(context);
                // Navigate to conversation screen
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ConversationScreen(),
                  ),
                );
              }
            },
            child: Text('Create'),
          ),
        ],
      ),
    );
  }

  void _openConversation(BuildContext context, Conversation conversation) {
    Provider.of<ConversationProvider>(context, listen: false)
        .loadConversationHistory(conversation.conversationId);
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => ConversationScreen(),
      ),
    );
  }

  void _deleteConversation(BuildContext context, Conversation conversation) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Delete Conversation'),
        content: Text('Are you sure you want to delete this conversation?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () {
              Provider.of<ConversationProvider>(context, listen: false)
                  .deleteConversation(conversation.conversationId);
              Navigator.pop(context);
            },
            child: Text('Delete'),
          ),
        ],
      ),
    );
  }
}

class ConversationTile extends StatelessWidget {
  final Conversation conversation;
  final VoidCallback onTap;
  final VoidCallback onDelete;

  ConversationTile({
    required this.conversation,
    required this.onTap,
    required this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.symmetric(horizontal: 16, vertical: 4),
      child: ListTile(
        leading: CircleAvatar(
          child: Icon(Icons.chat),
        ),
        title: Text(
          conversation.preview,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('${conversation.messageCount} messages'),
            Text(
              _formatDate(conversation.updatedAt),
              style: TextStyle(fontSize: 12),
            ),
          ],
        ),
        trailing: IconButton(
          icon: Icon(Icons.delete),
          onPressed: onDelete,
        ),
        onTap: onTap,
      ),
    );
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final diff = now.difference(date);
    
    if (diff.inDays > 0) {
      return '${diff.inDays} days ago';
    } else if (diff.inHours > 0) {
      return '${diff.inHours} hours ago';
    } else if (diff.inMinutes > 0) {
      return '${diff.inMinutes} minutes ago';
    } else {
      return 'Just now';
    }
  }
}
```

### 2. Conversation Screen
```dart
class ConversationScreen extends StatefulWidget {
  @override
  _ConversationScreenState createState() => _ConversationScreenState();
}

class _ConversationScreenState extends State<ConversationScreen> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Business AI Assistant'),
        actions: [
          IconButton(
            icon: Icon(Icons.info),
            onPressed: () => _showConversationInfo(context),
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: Consumer<ConversationProvider>(
              builder: (context, provider, child) {
                if (provider.isLoading && provider.currentMessages.isEmpty) {
                  return Center(child: CircularProgressIndicator());
                }
                
                return ListView.builder(
                  controller: _scrollController,
                  itemCount: provider.currentMessages.length,
                  itemBuilder: (context, index) {
                    final message = provider.currentMessages[index];
                    return MessageBubble(message: message);
                  },
                );
              },
            ),
          ),
          _buildMessageInput(),
        ],
      ),
    );
  }

  Widget _buildMessageInput() {
    return Container(
      padding: EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.grey.withOpacity(0.3),
            blurRadius: 5,
            offset: Offset(0, -2),
          ),
        ],
      ),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _controller,
              decoration: InputDecoration(
                hintText: 'Type your message...',
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(24),
                ),
                contentPadding: EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
              ),
              maxLines: null,
              textCapitalization: TextCapitalization.sentences,
            ),
          ),
          SizedBox(width: 8),
          Consumer<ConversationProvider>(
            builder: (context, provider, child) {
              return FloatingActionButton(
                onPressed: provider.isLoading ? null : _sendMessage,
                child: provider.isLoading
                    ? CircularProgressIndicator(
                        valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                      )
                    : Icon(Icons.send),
                mini: true,
              );
            },
          ),
        ],
      ),
    );
  }

  void _sendMessage() {
    final message = _controller.text.trim();
    if (message.isNotEmpty) {
      Provider.of<ConversationProvider>(context, listen: false)
          .sendMessage(message);
      _controller.clear();
      _scrollToBottom();
    }
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  void _showConversationInfo(BuildContext context) {
    final provider = Provider.of<ConversationProvider>(context, listen: false);
    final conversation = provider.currentConversation;
    
    if (conversation != null) {
      showDialog(
        context: context,
        builder: (context) => AlertDialog(
          title: Text('Conversation Info'),
          content: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('ID: ${conversation.conversationId}'),
              Text('Type: ${conversation.conversationType}'),
              Text('Messages: ${conversation.messageCount}'),
              Text('Created: ${_formatDate(conversation.createdAt)}'),
              Text('Updated: ${_formatDate(conversation.updatedAt)}'),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: Text('Close'),
            ),
          ],
        ),
      );
    }
  }

  String _formatDate(DateTime date) {
    return '${date.day}/${date.month}/${date.year} ${date.hour}:${date.minute.toString().padLeft(2, '0')}';
  }
}

class MessageBubble extends StatelessWidget {
  final Message message;

  MessageBubble({required this.message});

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: EdgeInsets.symmetric(vertical: 4, horizontal: 16),
      child: Row(
        mainAxisAlignment: message.isFromUser 
            ? MainAxisAlignment.end 
            : MainAxisAlignment.start,
        children: [
          if (message.isFromAI) _buildAIAvatar(),
          SizedBox(width: 8),
          Flexible(
            child: Container(
              padding: EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: message.isFromUser 
                    ? Colors.blue 
                    : Colors.grey[200],
                borderRadius: BorderRadius.circular(16),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    message.content,
                    style: TextStyle(
                      color: message.isFromUser 
                          ? Colors.white 
                          : Colors.black,
                    ),
                  ),
                  SizedBox(height: 4),
                  Text(
                    _formatTime(message.timestamp),
                    style: TextStyle(
                      fontSize: 12,
                      color: message.isFromUser 
                          ? Colors.white70 
                          : Colors.grey[600],
                    ),
                  ),
                  if (message.metadata?.functionCalls?.isNotEmpty ?? false)
                    _buildFunctionCallsInfo(),
                ],
              ),
            ),
          ),
          SizedBox(width: 8),
          if (message.isFromUser) _buildUserAvatar(),
        ],
      ),
    );
  }

  Widget _buildAIAvatar() {
    return CircleAvatar(
      radius: 16,
      backgroundColor: Colors.blue,
      child: Icon(Icons.smart_toy, size: 16, color: Colors.white),
    );
  }

  Widget _buildUserAvatar() {
    return CircleAvatar(
      radius: 16,
      backgroundColor: Colors.grey,
      child: Icon(Icons.person, size: 16, color: Colors.white),
    );
  }

  Widget _buildFunctionCallsInfo() {
    return Container(
      margin: EdgeInsets.only(top: 8),
      padding: EdgeInsets.all(8),
      decoration: BoxDecoration(
        color: Colors.blue.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Function Calls:',
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
            ),
          ),
          ...message.metadata!.functionCalls!.map(
            (call) => Text(
              '• ${call.name}',
              style: TextStyle(fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }

  String _formatTime(DateTime time) {
    return '${time.hour}:${time.minute.toString().padLeft(2, '0')}';
  }
}
```

## 🔧 App Setup and Integration

### 1. Main App Setup
```dart
void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (context) => ConversationProvider(
        ConversationService(
          baseUrl: 'http://localhost:8001', // Change to your server URL
          userEmail: 'admin@admin.com', // Get from user authentication
        ),
      ),
      child: MaterialApp(
        title: 'Business AI Assistant',
        theme: ThemeData(
          primarySwatch: Colors.blue,
        ),
        home: ConversationListScreen(),
      ),
    );
  }
}
```

### 2. Dependencies (pubspec.yaml)
```yaml
dependencies:
  flutter:
    sdk: flutter
  http: ^1.1.0
  provider: ^6.1.1
  
dev_dependencies:
  flutter_test:
    sdk: flutter
```

## 🎯 Implementation Flow Summary

### **Step 1: Initial Setup**
1. Add dependencies to `pubspec.yaml`
2. Set up API configuration with your server URL
3. Create data models for conversations and messages

### **Step 2: API Service**
1. Implement `ConversationService` with all 5 endpoints
2. Add proper error handling and logging
3. Test each endpoint individually

### **Step 3: State Management**
1. Set up `ConversationProvider` with Provider pattern
2. Implement all conversation operations
3. Add loading states and error handling

### **Step 4: UI Implementation**
1. Create conversation list screen
2. Implement chat interface with message bubbles
3. Add input field for sending messages
4. Include conversation management features

### **Step 5: Testing**
1. Test creating new conversations
2. Test sending messages and receiving AI responses
3. Test conversation history loading
4. Test conversation deletion

## 🚨 Error Handling

```dart
class ErrorHandler {
  static void handleError(BuildContext context, String error) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Error: $error'),
        backgroundColor: Colors.red,
        action: SnackBarAction(
          label: 'Dismiss',
          onPressed: () {},
        ),
      ),
    );
  }
}
```

## 🎉 Ready to Implement!

This guide provides everything you need to implement the conversation system in Flutter. The API endpoints are ready and working, and you now have complete Flutter code examples for:

✅ **Data Models** - All conversation and message structures
✅ **API Service** - Complete HTTP client implementation  
✅ **State Management** - Provider-based state handling
✅ **UI Components** - Chat interface and conversation list
✅ **Error Handling** - Comprehensive error management

**Start with the API service and test each endpoint, then build the UI layer on top!**