class UnifiedNotification {
  final String notificationId;
  final String title;
  final String message;
  final String? detailedContent;
  final String notificationType;
  final String status;
  final String priority;
  final String? actionType;
  final String? actionStatus;
  final Map<String, dynamic>? actionData;
  final bool requiresApproval;
  final String? reportId;
  final String? reportType;
  final Map<String, dynamic>? reportData;
  final DateTime? expiresAt;
  final DateTime createdAt;
  final DateTime? readAt;
  final DateTime? approvedAt;
  final String? approvedBy;
  final String? rejectionReason;

  UnifiedNotification({
    required this.notificationId,
    required this.title,
    required this.message,
    this.detailedContent,
    required this.notificationType,
    required this.status,
    required this.priority,
    this.actionType,
    this.actionStatus,
    this.actionData,
    this.requiresApproval = false,
    this.reportId,
    this.reportType,
    this.reportData,
    this.expiresAt,
    required this.createdAt,
    this.readAt,
    this.approvedAt,
    this.approvedBy,
    this.rejectionReason,
  });

  factory UnifiedNotification.fromJson(Map<String, dynamic> json) {
    return UnifiedNotification(
      notificationId: json['notification_id'] as String,
      title: json['title'] as String,
      message: json['message'] as String,
      detailedContent: json['detailed_content'] as String?,
      notificationType: json['notification_type'] as String,
      status: json['status'] as String,
      priority: json['priority'] as String,
      actionType: json['action_type'] as String?,
      actionStatus: json['action_status'] as String?,
      actionData: json['action_data'] as Map<String, dynamic>?,
      requiresApproval: json['requires_approval'] as bool? ?? false,
      reportId: json['report_id'] as String?,
      reportType: json['report_type'] as String?,
      reportData: json['report_data'] as Map<String, dynamic>?,
      expiresAt: json['expires_at'] != null 
          ? DateTime.parse(json['expires_at'] as String) 
          : null,
      createdAt: DateTime.parse(json['created_at'] as String),
      readAt: json['read_at'] != null 
          ? DateTime.parse(json['read_at'] as String) 
          : null,
      approvedAt: json['approved_at'] != null 
          ? DateTime.parse(json['approved_at'] as String) 
          : null,
      approvedBy: json['approved_by'] as String?,
      rejectionReason: json['rejection_reason'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'notification_id': notificationId,
      'title': title,
      'message': message,
      'detailed_content': detailedContent,
      'notification_type': notificationType,
      'status': status,
      'priority': priority,
      'action_type': actionType,
      'action_status': actionStatus,
      'action_data': actionData,
      'requires_approval': requiresApproval,
      'report_id': reportId,
      'report_type': reportType,
      'report_data': reportData,
      'expires_at': expiresAt?.toIso8601String(),
      'created_at': createdAt.toIso8601String(),
      'read_at': readAt?.toIso8601String(),
      'approved_at': approvedAt?.toIso8601String(),
      'approved_by': approvedBy,
      'rejection_reason': rejectionReason,
    };
  }

  bool get isUnread => status == 'unread';
  bool get isExpired => expiresAt != null && DateTime.now().isAfter(expiresAt!);
  bool get isPendingAction => actionStatus == 'pending';
  bool get isApproved => actionStatus == 'approved';
  bool get isRejected => actionStatus == 'rejected';
  bool get isActionRequired => notificationType == 'action_required';
  bool get isReportGenerated => notificationType == 'report_generated';
  bool get isBusinessAlert => notificationType == 'business_alert';
  
  Duration get age => DateTime.now().difference(createdAt);
  bool get isRecent => age.inHours < 24;

  UnifiedNotification copyWith({
    String? notificationId,
    String? title,
    String? message,
    String? detailedContent,
    String? notificationType,
    String? status,
    String? priority,
    String? actionType,
    String? actionStatus,
    Map<String, dynamic>? actionData,
    bool? requiresApproval,
    String? reportId,
    String? reportType,
    Map<String, dynamic>? reportData,
    DateTime? expiresAt,
    DateTime? createdAt,
    DateTime? readAt,
    DateTime? approvedAt,
    String? approvedBy,
    String? rejectionReason,
  }) {
    return UnifiedNotification(
      notificationId: notificationId ?? this.notificationId,
      title: title ?? this.title,
      message: message ?? this.message,
      detailedContent: detailedContent ?? this.detailedContent,
      notificationType: notificationType ?? this.notificationType,
      status: status ?? this.status,
      priority: priority ?? this.priority,
      actionType: actionType ?? this.actionType,
      actionStatus: actionStatus ?? this.actionStatus,
      actionData: actionData ?? this.actionData,
      requiresApproval: requiresApproval ?? this.requiresApproval,
      reportId: reportId ?? this.reportId,
      reportType: reportType ?? this.reportType,
      reportData: reportData ?? this.reportData,
      expiresAt: expiresAt ?? this.expiresAt,
      createdAt: createdAt ?? this.createdAt,
      readAt: readAt ?? this.readAt,
      approvedAt: approvedAt ?? this.approvedAt,
      approvedBy: approvedBy ?? this.approvedBy,
      rejectionReason: rejectionReason ?? this.rejectionReason,
    );
  }
}

class NotificationListResponse {
  final List<UnifiedNotification> notifications;
  final int totalCount;
  final int unreadCount;
  final int pendingActionsCount;
  final bool hasMore;
  final int page;
  final int limit;

  NotificationListResponse({
    required this.notifications,
    required this.totalCount,
    required this.unreadCount,
    required this.pendingActionsCount,
    required this.hasMore,
    required this.page,
    required this.limit,
  });

  factory NotificationListResponse.fromJson(Map<String, dynamic> json) {
    return NotificationListResponse(
      notifications: (json['notifications'] as List<dynamic>)
          .map((e) => UnifiedNotification.fromJson(e as Map<String, dynamic>))
          .toList(),
      totalCount: json['total_count'] as int,
      unreadCount: json['unread_count'] as int,
      pendingActionsCount: json['pending_actions_count'] as int,
      hasMore: json['has_more'] as bool,
      page: json['page'] as int,
      limit: json['limit'] as int,
    );
  }
}

class NotificationStats {
  final int totalNotifications;
  final int unreadCount;
  final int pendingActionsCount;
  final int completedActionsCount;
  final int rejectedActionsCount;
  final int reportsCount;
  final int todayCount;
  final int thisWeekCount;
  final Map<String, int> typeDistribution;
  final Map<String, int> priorityDistribution;

  NotificationStats({
    required this.totalNotifications,
    required this.unreadCount,
    required this.pendingActionsCount,
    required this.completedActionsCount,
    required this.rejectedActionsCount,
    required this.reportsCount,
    required this.todayCount,
    required this.thisWeekCount,
    required this.typeDistribution,
    required this.priorityDistribution,
  });

  factory NotificationStats.fromJson(Map<String, dynamic> json) {
    return NotificationStats(
      totalNotifications: json['total_notifications'] as int,
      unreadCount: json['unread_count'] as int,
      pendingActionsCount: json['pending_actions_count'] as int,
      completedActionsCount: json['completed_actions_count'] as int,
      rejectedActionsCount: json['rejected_actions_count'] as int,
      reportsCount: json['reports_count'] as int,
      todayCount: json['today_count'] as int,
      thisWeekCount: json['this_week_count'] as int,
      typeDistribution: Map<String, int>.from(json['type_distribution'] as Map),
      priorityDistribution: Map<String, int>.from(json['priority_distribution'] as Map),
    );
  }
}

class ApprovalRequest {
  final bool approved;
  final String? rejectionReason;

  ApprovalRequest({
    required this.approved,
    this.rejectionReason,
  });

  Map<String, dynamic> toJson() {
    return {
      'approved': approved,
      if (rejectionReason != null) 'rejection_reason': rejectionReason,
    };
  }
}

class ActionExecutionResult {
  final bool success;
  final String message;
  final Map<String, dynamic>? executionResult;

  ActionExecutionResult({
    required this.success,
    required this.message,
    this.executionResult,
  });

  factory ActionExecutionResult.fromJson(Map<String, dynamic> json) {
    return ActionExecutionResult(
      success: json['success'] as bool? ?? false,
      message: json['message'] as String,
      executionResult: json['execution_result'] as Map<String, dynamic>?,
    );
  }
}
