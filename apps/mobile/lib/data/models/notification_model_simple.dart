class AppNotification {
  final String id;
  final String title;
  final String message;
  final NotificationCategory category;
  final NotificationPriority priority;
  final DateTime createdAt;
  final bool isUnread;
  final String? imageUrl;
  final String? deepLink;
  final Map<String, dynamic>? metadata;
  final List<NotificationAction> actions;
  final String? sourceId;
  final NotificationType type;
  final DateTime? expiresAt;
  final bool isSticky;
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

  bool get isExpired => expiresAt != null && DateTime.now().isAfter(expiresAt!);
  Duration get age => DateTime.now().difference(createdAt);
  bool get isRecent => age.inHours < 24;
  bool get requiresAction => actions.isNotEmpty;
}

class NotificationAction {
  final String id;
  final String label;
  final String action;
  final Map<String, dynamic>? data;
  final NotificationActionType type;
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
}

enum NotificationCategory {
  general,
  businessAlerts,
  aiInsights,
  conversations,
  system,
  marketing,
  security,
  updates,
}

enum NotificationPriority {
  low,
  normal,
  high,
  urgent,
}

enum NotificationType {
  general,
  push,
  inApp,
  email,
  sms,
  webhook,
}

enum NotificationActionType {
  button,
  link,
  deepLink,
  dismiss,
  snooze,
  markAsRead,
}