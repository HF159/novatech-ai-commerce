import 'package:hive/hive.dart';

class Conversation {
  final String id;
  final String title;
  final String preview;
  final DateTime createdAt;
  final DateTime lastMessageAt;
  final List<ConversationMessage> messages;
  final int unreadCount;
  final ConversationType type;
  final String? userId;
  final Map<String, dynamic>? metadata;
  final bool isArchived;
  final bool isPinned;
  final List<String> tags;

  Conversation({
    required this.id,
    required this.title,
    required this.preview,
    required this.createdAt,
    required this.lastMessageAt,
    required this.messages,
    this.unreadCount = 0,
    this.type = ConversationType.voiceChat,
    this.userId,
    this.metadata,
    this.isArchived = false,
    this.isPinned = false,
    this.tags = const [],
  });

  factory Conversation.fromJson(Map<String, dynamic> json) {
    return Conversation(
      id: json['id'] as String,
      title: json['title'] as String,
      preview: json['preview'] as String,
      createdAt: DateTime.parse(json['created_at'] as String),
      lastMessageAt: DateTime.parse(json['last_message_at'] as String),
      messages: (json['messages'] as List<dynamic>?)
              ?.map((e) => ConversationMessage.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      unreadCount: json['unread_count'] as int? ?? 0,
      type: ConversationType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => ConversationType.voiceChat,
      ),
      userId: json['user_id'] as String?,
      metadata: json['metadata'] as Map<String, dynamic>?,
      isArchived: json['is_archived'] as bool? ?? false,
      isPinned: json['is_pinned'] as bool? ?? false,
      tags: (json['tags'] as List<dynamic>?)?.cast<String>() ?? [],
    );
  }

  // Factory method for Business AI API response format
  factory Conversation.fromBusinessApiJson(Map<String, dynamic> json) {
    final preview = json['preview'] as String? ?? '';
    final title = json['title'] ?? (preview.isNotEmpty ? 
      (preview.length > 30 ? '${preview.substring(0, 30)}...' : preview) : 
      'Untitled Conversation');
    
    return Conversation(
      id: json['conversation_id'] as String,
      title: title,
      preview: preview,
      createdAt: DateTime.parse(json['created_at'] as String),
      lastMessageAt: DateTime.parse(json['updated_at'] as String),
      messages: [], // Messages will be loaded separately
      unreadCount: 0,
      type: ConversationType.textChat,
      userId: json['user_email'] as String?,
      metadata: {
        'message_count': json['message_count'] as int? ?? 0,
        'last_activity': json['last_activity'] as String?,
      },
      isArchived: false,
      isPinned: false,
      tags: [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'preview': preview,
      'created_at': createdAt.toIso8601String(),
      'last_message_at': lastMessageAt.toIso8601String(),
      'messages': messages.map((e) => e.toJson()).toList(),
      'unread_count': unreadCount,
      'type': type.toString().split('.').last,
      'user_id': userId,
      'metadata': metadata,
      'is_archived': isArchived,
      'is_pinned': isPinned,
      'tags': tags,
    };
  }

  Conversation copyWith({
    String? id,
    String? title,
    String? preview,
    DateTime? createdAt,
    DateTime? lastMessageAt,
    List<ConversationMessage>? messages,
    int? unreadCount,
    ConversationType? type,
    String? userId,
    Map<String, dynamic>? metadata,
    bool? isArchived,
    bool? isPinned,
    List<String>? tags,
  }) {
    return Conversation(
      id: id ?? this.id,
      title: title ?? this.title,
      preview: preview ?? this.preview,
      createdAt: createdAt ?? this.createdAt,
      lastMessageAt: lastMessageAt ?? this.lastMessageAt,
      messages: messages ?? this.messages,
      unreadCount: unreadCount ?? this.unreadCount,
      type: type ?? this.type,
      userId: userId ?? this.userId,
      metadata: metadata ?? this.metadata,
      isArchived: isArchived ?? this.isArchived,
      isPinned: isPinned ?? this.isPinned,
      tags: tags ?? this.tags,
    );
  }

  @override
  String toString() {
    return 'Conversation(id: $id, title: $title, messageCount: ${messages.length})';
  }
}

@HiveType(typeId: 1)
class ConversationMessage extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String text;

  @HiveField(2)
  final bool isUser;

  @HiveField(3)
  final DateTime timestamp;

  @HiveField(4)
  final bool hasAudio;

  @HiveField(5)
  final String? audioPath;

  @HiveField(6)
  final List<int>? audioData;

  @HiveField(7)
  final MessageStatus status;

  @HiveField(8)
  final String? conversationId;

  @HiveField(9)
  final Map<String, dynamic>? metadata;

  @HiveField(10)
  final List<MessageAction>? actions;

  @HiveField(11)
  final String? replyToMessageId;

  @HiveField(12)
  final MessageType type;

  ConversationMessage({
    required this.id,
    required this.text,
    required this.isUser,
    required this.timestamp,
    this.hasAudio = false,
    this.audioPath,
    this.audioData,
    this.status = MessageStatus.sent,
    this.conversationId,
    this.metadata,
    this.actions,
    this.replyToMessageId,
    this.type = MessageType.text,
  });

  factory ConversationMessage.fromJson(Map<String, dynamic> json) {
    return ConversationMessage(
      id: json['id'] as String,
      text: json['text'] as String,
      isUser: json['is_user'] as bool,
      timestamp: DateTime.parse(json['timestamp'] as String),
      hasAudio: json['has_audio'] as bool? ?? false,
      audioPath: json['audio_path'] as String?,
      audioData: (json['audio_data'] as List<dynamic>?)?.cast<int>(),
      status: MessageStatus.values.firstWhere(
        (e) => e.toString().split('.').last == json['status'],
        orElse: () => MessageStatus.sent,
      ),
      conversationId: json['conversation_id'] as String?,
      metadata: json['metadata'] as Map<String, dynamic>?,
      actions: (json['actions'] as List<dynamic>?)
          ?.map((e) => MessageAction.fromJson(e as Map<String, dynamic>))
          .toList(),
      replyToMessageId: json['reply_to_message_id'] as String?,
      type: MessageType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => MessageType.text,
      ),
    );
  }

  // Factory method for Business AI API response format
  factory ConversationMessage.fromBusinessApiJson(Map<String, dynamic> json) {
    final role = json['role'] as String? ?? '';
    
    return ConversationMessage(
      id: json['message_id'] as String? ?? json['id'] as String,
      text: json['content'] as String? ?? json['text'] as String,
      isUser: role == 'user',
      timestamp: DateTime.parse(json['timestamp'] as String),
      hasAudio: false, // Business AI messages don't have audio
      audioPath: null,
      audioData: null,
      status: MessageStatus.sent,
      conversationId: json['conversation_id'] as String?,
      metadata: json['metadata'] as Map<String, dynamic>?,
      actions: [],
      replyToMessageId: null,
      type: MessageType.text,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'text': text,
      'is_user': isUser,
      'timestamp': timestamp.toIso8601String(),
      'has_audio': hasAudio,
      'audio_path': audioPath,
      'audio_data': audioData,
      'status': status.toString().split('.').last,
      'conversation_id': conversationId,
      'metadata': metadata,
      'actions': actions?.map((e) => e.toJson()).toList(),
      'reply_to_message_id': replyToMessageId,
      'type': type.toString().split('.').last,
    };
  }

  ConversationMessage copyWith({
    String? id,
    String? text,
    bool? isUser,
    DateTime? timestamp,
    bool? hasAudio,
    String? audioPath,
    List<int>? audioData,
    MessageStatus? status,
    String? conversationId,
    Map<String, dynamic>? metadata,
    List<MessageAction>? actions,
    String? replyToMessageId,
    MessageType? type,
  }) {
    return ConversationMessage(
      id: id ?? this.id,
      text: text ?? this.text,
      isUser: isUser ?? this.isUser,
      timestamp: timestamp ?? this.timestamp,
      hasAudio: hasAudio ?? this.hasAudio,
      audioPath: audioPath ?? this.audioPath,
      audioData: audioData ?? this.audioData,
      status: status ?? this.status,
      conversationId: conversationId ?? this.conversationId,
      metadata: metadata ?? this.metadata,
      actions: actions ?? this.actions,
      replyToMessageId: replyToMessageId ?? this.replyToMessageId,
      type: type ?? this.type,
    );
  }
}

@HiveType(typeId: 2)
class MessageAction extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String label;

  @HiveField(2)
  final String action;

  @HiveField(3)
  final Map<String, dynamic>? data;

  @HiveField(4)
  final ActionType type;

  MessageAction({
    required this.id,
    required this.label,
    required this.action,
    this.data,
    this.type = ActionType.button,
  });

  factory MessageAction.fromJson(Map<String, dynamic> json) {
    return MessageAction(
      id: json['id'] as String,
      label: json['label'] as String,
      action: json['action'] as String,
      data: json['data'] as Map<String, dynamic>?,
      type: ActionType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => ActionType.button,
      ),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'label': label,
      'action': action,
      'data': data,
      'type': type.toString().split('.').last,
    };
  }
}

@HiveType(typeId: 3)
enum ConversationType {
  @HiveField(0)
  voiceChat,
  @HiveField(1)
  textChat,
  @HiveField(2)
  businessAnalytics,
  @HiveField(3)
  systemMessage,
}

@HiveType(typeId: 4)
enum MessageStatus {
  @HiveField(0)
  sending,
  @HiveField(1)
  sent,
  @HiveField(2)
  delivered,
  @HiveField(3)
  failed,
  @HiveField(4)
  processing,
}

@HiveType(typeId: 5)
enum MessageType {
  @HiveField(0)
  text,
  @HiveField(1)
  voice,
  @HiveField(2)
  system,
  @HiveField(3)
  error,
  @HiveField(4)
  businessData,
}

@HiveType(typeId: 6)
enum ActionType {
  @HiveField(0)
  button,
  @HiveField(1)
  link,
  @HiveField(2)
  call,
  @HiveField(3)
  email,
  @HiveField(4)
  navigate,
}

@HiveType(typeId: 7)
enum ConversationStatus {
  @HiveField(0)
  active,
  @HiveField(1)
  completed,
  @HiveField(2)
  error,
}