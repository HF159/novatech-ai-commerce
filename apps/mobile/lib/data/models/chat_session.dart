class ChatSession {
  final String sessionId;
  final String ownerId;
  final String sessionName;
  final String status;
  final DateTime createdAt;
  final DateTime lastActivity;
  final DateTime expiresAt;
  final int messageCount;
  final Map<String, dynamic> sessionContext;
  final String businessFocus;
  final String priorityLevel;

  ChatSession({
    required this.sessionId,
    required this.ownerId,
    required this.sessionName,
    required this.status,
    required this.createdAt,
    required this.lastActivity,
    required this.expiresAt,
    required this.messageCount,
    required this.sessionContext,
    required this.businessFocus,
    required this.priorityLevel,
  });

  factory ChatSession.fromJson(Map<String, dynamic> json) {
    return ChatSession(
      sessionId: json['session_id'] ?? '',
      ownerId: json['owner_id'] ?? '',
      sessionName: json['session_name'] ?? '',
      status: json['status'] ?? '',
      createdAt: DateTime.parse(json['created_at']),
      lastActivity: DateTime.parse(json['last_activity']),
      expiresAt: DateTime.parse(json['expires_at']),
      messageCount: json['message_count'] ?? 0,
      sessionContext: json['session_context'] ?? {},
      businessFocus: json['business_focus'] ?? '',
      priorityLevel: json['priority_level'] ?? 'normal',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'session_id': sessionId,
      'owner_id': ownerId,
      'session_name': sessionName,
      'status': status,
      'created_at': createdAt.toIso8601String(),
      'last_activity': lastActivity.toIso8601String(),
      'expires_at': expiresAt.toIso8601String(),
      'message_count': messageCount,
      'session_context': sessionContext,
      'business_focus': businessFocus,
      'priority_level': priorityLevel,
    };
  }

  bool get isActive => status == 'active';
  bool get isExpired => status == 'expired' || DateTime.now().isAfter(expiresAt);
  
  Duration get timeUntilExpiry => expiresAt.difference(DateTime.now());
  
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
  
  String get businessFocusDisplayName {
    switch (businessFocus) {
      case 'sales':
        return 'Sales Analysis';
      case 'inventory':
        return 'Inventory Management';
      case 'customers':
        return 'Customer Analytics';
      case 'analytics':
        return 'Business Analytics';
      default:
        return 'General Analytics';
    }
  }
}

class ChatSessionMessage {
  final String messageId;
  final String sessionId;
  final String ownerId;
  final String role;
  final String content;
  final DateTime timestamp;
  final double? processingTime;
  final int? tokensUsed;
  final List<Map<String, dynamic>> functionCalls;
  final bool voiceEnabled;
  final VoiceData? voiceData;
  final String businessIntent;
  final String priority;
  final bool containsActionItems;

  ChatSessionMessage({
    required this.messageId,
    required this.sessionId,
    required this.ownerId,
    required this.role,
    required this.content,
    required this.timestamp,
    this.processingTime,
    this.tokensUsed,
    required this.functionCalls,
    required this.voiceEnabled,
    this.voiceData,
    required this.businessIntent,
    required this.priority,
    required this.containsActionItems,
  });

  factory ChatSessionMessage.fromJson(Map<String, dynamic> json) {
    return ChatSessionMessage(
      messageId: json['message_id'] ?? '',
      sessionId: json['session_id'] ?? '',
      ownerId: json['owner_id'] ?? '',
      role: json['role'] ?? '',
      content: json['content'] ?? '',
      timestamp: DateTime.parse(json['timestamp']),
      processingTime: json['processing_time']?.toDouble(),
      tokensUsed: json['tokens_used'],
      functionCalls: List<Map<String, dynamic>>.from(json['function_calls'] ?? []),
      voiceEnabled: json['voice_enabled'] ?? false,
      voiceData: json['voice_data'] != null ? VoiceData.fromJson(json['voice_data']) : null,
      businessIntent: json['business_intent'] ?? '',
      priority: json['priority'] ?? 'normal',
      containsActionItems: json['contains_action_items'] ?? false,
    );
  }

  bool get isUser => role == 'user';
  bool get isAssistant => role == 'assistant';
  bool get hasVoiceResponse => voiceData != null;
}

class VoiceData {
  final String audioUrl;
  final String voiceId;
  final double durationSeconds;
  final double synthesisTime;

  VoiceData({
    required this.audioUrl,
    required this.voiceId,
    required this.durationSeconds,
    required this.synthesisTime,
  });

  factory VoiceData.fromJson(Map<String, dynamic> json) {
    return VoiceData(
      audioUrl: json['audio_url'] ?? '',
      voiceId: json['voice_id'] ?? '',
      durationSeconds: json['duration_seconds']?.toDouble() ?? 0.0,
      synthesisTime: json['synthesis_time']?.toDouble() ?? 0.0,
    );
  }
}

class ChatSessionWithMessages {
  final ChatSession session;
  final int messageCount;
  final List<ChatSessionMessage> recentMessages;

  ChatSessionWithMessages({
    required this.session,
    required this.messageCount,
    required this.recentMessages,
  });

  factory ChatSessionWithMessages.fromJson(Map<String, dynamic> json) {
    return ChatSessionWithMessages(
      session: ChatSession.fromJson(json['session']),
      messageCount: json['message_count'] ?? 0,
      recentMessages: (json['recent_messages'] as List<dynamic>?)
          ?.map((msg) => ChatSessionMessage.fromJson(msg))
          .toList() ?? [],
    );
  }
}