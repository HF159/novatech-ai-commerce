// Import full conversation model
import 'conversation_model.dart';

// Simplified conversation model for provider use
class ConversationSimple {
  final String id;
  final String title;
  final String preview;
  final DateTime timestamp;
  final Duration duration;
  final ConversationStatus status;
  final int messageCount;
  final bool hasUnread;
  final ConversationType type;
  final List<String> topics;

  ConversationSimple({
    required this.id,
    required this.title,
    required this.preview,
    required this.timestamp,
    required this.duration,
    required this.status,
    this.messageCount = 0,
    this.hasUnread = false,
    this.type = ConversationType.voiceChat,
    this.topics = const [],
  });

  factory ConversationSimple.fromJson(Map<String, dynamic> json) {
    return ConversationSimple(
      id: json['id'] as String,
      title: json['title'] as String,
      preview: json['preview'] as String,
      timestamp: DateTime.parse(json['timestamp'] as String),
      duration: Duration(seconds: json['duration'] as int? ?? 0),
      status: ConversationStatus.values.firstWhere(
        (e) => e.toString().split('.').last == json['status'],
        orElse: () => ConversationStatus.completed,
      ),
      messageCount: json['message_count'] as int? ?? 0,
      hasUnread: json['has_unread'] as bool? ?? false,
      type: ConversationType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => ConversationType.voiceChat,
      ),
      topics: (json['topics'] as List<dynamic>?)?.cast<String>() ?? [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'preview': preview,
      'timestamp': timestamp.toIso8601String(),
      'duration': duration.inSeconds,
      'status': status.toString().split('.').last,
      'message_count': messageCount,
      'has_unread': hasUnread,
      'type': type.toString().split('.').last,
      'topics': topics,
    };
  }

  // CopyWith method for updates
  ConversationSimple copyWith({
    String? id,
    String? title,
    String? preview,
    DateTime? timestamp,
    Duration? duration,
    ConversationStatus? status,
    int? messageCount,
    bool? hasUnread,
    ConversationType? type,
    List<String>? topics,
  }) {
    return ConversationSimple(
      id: id ?? this.id,
      title: title ?? this.title,
      preview: preview ?? this.preview,
      timestamp: timestamp ?? this.timestamp,
      duration: duration ?? this.duration,
      status: status ?? this.status,
      messageCount: messageCount ?? this.messageCount,
      hasUnread: hasUnread ?? this.hasUnread,
      type: type ?? this.type,
      topics: topics ?? this.topics,
    );
  }

  // Convert from full Conversation model
  factory ConversationSimple.fromConversation(Conversation conversation) {
    // Use metadata message_count if available, otherwise use messages.length
    final messageCount = conversation.metadata?['message_count'] as int? ?? conversation.messages.length;
    
    return ConversationSimple(
      id: conversation.id,
      title: conversation.title,
      preview: conversation.preview,
      timestamp: conversation.lastMessageAt,
      duration: Duration(minutes: messageCount * 2), // Estimate based on message count
      status: ConversationStatus.completed, // Default
      messageCount: messageCount,
      hasUnread: conversation.unreadCount > 0,
      type: conversation.type,
      topics: conversation.tags, // Use tags as topics
    );
  }
}