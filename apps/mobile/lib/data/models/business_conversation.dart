class BusinessConversation {
  final String conversationId;
  final List<BusinessConversationMessage> messages;
  final DateTime createdAt;
  final DateTime updatedAt;
  final int messageCount;

  BusinessConversation({
    required this.conversationId,
    required this.messages,
    required this.createdAt,
    required this.updatedAt,
    required this.messageCount,
  });

  factory BusinessConversation.fromJson(Map<String, dynamic> json) {
    return BusinessConversation(
      conversationId: json['conversation_id'] ?? '',
      messages: (json['messages'] as List<dynamic>?)
          ?.map((msg) => BusinessConversationMessage.fromJson(msg))
          .toList() ?? [],
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: DateTime.parse(json['updated_at']),
      messageCount: json['message_count'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'conversation_id': conversationId,
      'messages': messages.map((msg) => msg.toJson()).toList(),
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
      'message_count': messageCount,
    };
  }
}

class BusinessConversationMessage {
  final String role;
  final String content;
  final DateTime timestamp;
  final List<Map<String, dynamic>> functionCalls;

  BusinessConversationMessage({
    required this.role,
    required this.content,
    required this.timestamp,
    required this.functionCalls,
  });

  factory BusinessConversationMessage.fromJson(Map<String, dynamic> json) {
    return BusinessConversationMessage(
      role: json['role'] ?? '',
      content: json['content'] ?? '',
      timestamp: DateTime.parse(json['timestamp']),
      functionCalls: List<Map<String, dynamic>>.from(json['function_calls'] ?? []),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'role': role,
      'content': content,
      'timestamp': timestamp.toIso8601String(),
      'function_calls': functionCalls,
    };
  }

  bool get isUser => role == 'user';
  bool get isAssistant => role == 'assistant';
  bool get hasFunctionCalls => functionCalls.isNotEmpty;
}

class BusinessAIResponse {
  final String response;
  final String? conversationId;
  final List<Map<String, dynamic>>? functionCalls;
  final Map<String, dynamic>? metadata;
  final Map<String, dynamic>? message;
  final Map<String, dynamic>? conversation;

  BusinessAIResponse({
    required this.response,
    this.conversationId,
    this.functionCalls,
    this.metadata,
    this.message,
    this.conversation,
  });

  factory BusinessAIResponse.fromJson(Map<String, dynamic> json) {
    // Handle both old and new API response formats
    String responseText = '';
    String? convId;
    
    if (json['response'] != null) {
      // Old format
      responseText = json['response'];
      convId = json['conversation_id'];
    } else if (json['conversation'] != null) {
      // New format from create/continue APIs
      final conversation = json['conversation'] as Map<String, dynamic>;
      convId = conversation['conversation_id'];
      
      // Get the latest message if available
      if (json['message'] != null) {
        final message = json['message'] as Map<String, dynamic>;
        responseText = message['content'] ?? '';
      }
    }
    
    return BusinessAIResponse(
      response: responseText,
      conversationId: convId,
      functionCalls: json['function_calls'] != null 
        ? List<Map<String, dynamic>>.from(json['function_calls'])
        : null,
      metadata: json['metadata'],
      message: json['message'],
      conversation: json['conversation'],
    );
  }
}

class ConversationSummary {
  final String conversationId;
  final DateTime createdAt;
  final DateTime lastActivity;
  final int messageCount;
  final String? lastMessage;
  final String? userEmail;

  ConversationSummary({
    required this.conversationId,
    required this.createdAt,
    required this.lastActivity,
    required this.messageCount,
    this.lastMessage,
    this.userEmail,
  });

  factory ConversationSummary.fromJson(Map<String, dynamic> json) {
    return ConversationSummary(
      conversationId: json['conversation_id'] ?? '',
      createdAt: DateTime.parse(json['created_at']),
      lastActivity: DateTime.parse(json['last_activity'] ?? json['created_at']),
      messageCount: json['message_count'] ?? 0,
      lastMessage: json['last_message'],
      userEmail: json['user_email'],
    );
  }

  String get formattedLastActivity {
    final now = DateTime.now();
    final difference = now.difference(lastActivity);
    
    if (difference.inMinutes < 1) {
      return 'Just now';
    } else if (difference.inMinutes < 60) {
      return '${difference.inMinutes}m ago';
    } else if (difference.inHours < 24) {
      return '${difference.inHours}h ago';
    } else {
      return '${difference.inDays}d ago';
    }
  }
}