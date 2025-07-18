import 'package:hive/hive.dart';

part 'notification_model.g.dart';

@HiveType(typeId: 7)
class AppNotification extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String title;

  @HiveField(2)
  final String message;

  @HiveField(3)
  final NotificationCategory category;

  @HiveField(4)
  final NotificationPriority priority;

  @HiveField(5)
  final DateTime createdAt;

  @HiveField(6)
  final bool isUnread;

  @HiveField(7)
  final String? imageUrl;

  @HiveField(8)
  final String? deepLink;

  @HiveField(9)
  final Map<String, dynamic>? metadata;

  @HiveField(10)
  final List<NotificationAction> actions;

  @HiveField(11)
  final String? sourceId;

  @HiveField(12)
  final NotificationType type;

  @HiveField(13)
  final DateTime? expiresAt;

  @HiveField(14)
  final bool isSticky;

  @HiveField(15)
  final String? groupId;

  AppNotification({
    required this.id,
    required this.title,
    required this.message,
    required this.category,
    required this.priority,
    required this.createdAt,
    this.isUnread = true,
    this.imageUrl,
    this.deepLink,
    this.metadata,
    this.actions = const [],
    this.sourceId,
    this.type = NotificationType.general,
    this.expiresAt,
    this.isSticky = false,
    this.groupId,
  });

  factory AppNotification.fromJson(Map<String, dynamic> json) {
    return AppNotification(
      id: json['id'] as String,
      title: json['title'] as String,
      message: json['message'] as String,
      category: NotificationCategory.values.firstWhere(
        (e) => e.toString().split('.').last == json['category'],
        orElse: () => NotificationCategory.general,
      ),
      priority: NotificationPriority.values.firstWhere(
        (e) => e.toString().split('.').last == json['priority'],
        orElse: () => NotificationPriority.normal,
      ),
      createdAt: DateTime.parse(json['created_at'] as String),
      isUnread: json['is_unread'] as bool? ?? true,
      imageUrl: json['image_url'] as String?,
      deepLink: json['deep_link'] as String?,
      metadata: json['metadata'] as Map<String, dynamic>?,
      actions: (json['actions'] as List<dynamic>?)
              ?.map((e) => NotificationAction.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      sourceId: json['source_id'] as String?,
      type: NotificationType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => NotificationType.general,
      ),
      expiresAt: json['expires_at'] != null
          ? DateTime.parse(json['expires_at'] as String)
          : null,
      isSticky: json['is_sticky'] as bool? ?? false,
      groupId: json['group_id'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'message': message,
      'category': category.toString().split('.').last,
      'priority': priority.toString().split('.').last,
      'created_at': createdAt.toIso8601String(),
      'is_unread': isUnread,
      'image_url': imageUrl,
      'deep_link': deepLink,
      'metadata': metadata,
      'actions': actions.map((e) => e.toJson()).toList(),
      'source_id': sourceId,
      'type': type.toString().split('.').last,
      'expires_at': expiresAt?.toIso8601String(),
      'is_sticky': isSticky,
      'group_id': groupId,
    };
  }

  AppNotification copyWith({
    String? id,
    String? title,
    String? message,
    NotificationCategory? category,
    NotificationPriority? priority,
    DateTime? createdAt,
    bool? isUnread,
    String? imageUrl,
    String? deepLink,
    Map<String, dynamic>? metadata,
    List<NotificationAction>? actions,
    String? sourceId,
    NotificationType? type,
    DateTime? expiresAt,
    bool? isSticky,
    String? groupId,
  }) {
    return AppNotification(
      id: id ?? this.id,
      title: title ?? this.title,
      message: message ?? this.message,
      category: category ?? this.category,
      priority: priority ?? this.priority,
      createdAt: createdAt ?? this.createdAt,
      isUnread: isUnread ?? this.isUnread,
      imageUrl: imageUrl ?? this.imageUrl,
      deepLink: deepLink ?? this.deepLink,
      metadata: metadata ?? this.metadata,
      actions: actions ?? this.actions,
      sourceId: sourceId ?? this.sourceId,
      type: type ?? this.type,
      expiresAt: expiresAt ?? this.expiresAt,
      isSticky: isSticky ?? this.isSticky,
      groupId: groupId ?? this.groupId,
    );
  }

  // Helper methods
  bool get isExpired => expiresAt != null && DateTime.now().isAfter(expiresAt!);
  
  Duration get age => DateTime.now().difference(createdAt);
  
  bool get isRecent => age.inHours < 24;
  
  bool get requiresAction => actions.isNotEmpty;

  @override
  String toString() {
    return 'AppNotification(id: $id, title: $title, category: $category)';
  }
}

@HiveType(typeId: 8)
class NotificationAction extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String label;

  @HiveField(2)
  final String action;

  @HiveField(3)
  final Map<String, dynamic>? data;

  @HiveField(4)
  final NotificationActionType type;

  @HiveField(5)
  final bool destructive;

  NotificationAction({
    required this.id,
    required this.label,
    required this.action,
    this.data,
    this.type = NotificationActionType.button,
    this.destructive = false,
  });

  factory NotificationAction.fromJson(Map<String, dynamic> json) {
    return NotificationAction(
      id: json['id'] as String,
      label: json['label'] as String,
      action: json['action'] as String,
      data: json['data'] as Map<String, dynamic>?,
      type: NotificationActionType.values.firstWhere(
        (e) => e.toString().split('.').last == json['type'],
        orElse: () => NotificationActionType.button,
      ),
      destructive: json['destructive'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'label': label,
      'action': action,
      'data': data,
      'type': type.toString().split('.').last,
      'destructive': destructive,
    };
  }

  NotificationAction copyWith({
    String? id,
    String? label,
    String? action,
    Map<String, dynamic>? data,
    NotificationActionType? type,
    bool? destructive,
  }) {
    return NotificationAction(
      id: id ?? this.id,
      label: label ?? this.label,
      action: action ?? this.action,
      data: data ?? this.data,
      type: type ?? this.type,
      destructive: destructive ?? this.destructive,
    );
  }
}

@HiveType(typeId: 9)
enum NotificationCategory {
  @HiveField(0)
  general,
  @HiveField(1)
  businessAlerts,
  @HiveField(2)
  aiInsights,
  @HiveField(3)
  conversations,
  @HiveField(4)
  system,
  @HiveField(5)
  marketing,
  @HiveField(6)
  security,
  @HiveField(7)
  updates,
}

@HiveType(typeId: 10)
enum NotificationPriority {
  @HiveField(0)
  low,
  @HiveField(1)
  normal,
  @HiveField(2)
  high,
  @HiveField(3)
  urgent,
}

@HiveType(typeId: 11)
enum NotificationType {
  @HiveField(0)
  general,
  @HiveField(1)
  push,
  @HiveField(2)
  inApp,
  @HiveField(3)
  email,
  @HiveField(4)
  sms,
  @HiveField(5)
  webhook,
}

@HiveType(typeId: 12)
enum NotificationActionType {
  @HiveField(0)
  button,
  @HiveField(1)
  link,
  @HiveField(2)
  deepLink,
  @HiveField(3)
  dismiss,
  @HiveField(4)
  snooze,
  @HiveField(5)
  markAsRead,
}