import 'package:flutter/foundation.dart';
import '../../data/models/unified_notification_model.dart';
import '../../data/services/notifications_api_service.dart';

class NotificationProvider extends ChangeNotifier {
  final NotificationsApiService _apiService;
  
  NotificationProvider({
    required NotificationsApiService apiService,
  }) : _apiService = apiService;

  // State variables
  List<UnifiedNotification> _notifications = [];
  NotificationStats? _stats;
  bool _isLoading = false;
  bool _hasMore = true;
  String? _error;
  int _currentPage = 1;
  static const int _pageSize = 20;

  // Filter states
  String? _selectedType;
  String? _selectedStatus;
  String? _selectedActionStatus;

  // Getters
  List<UnifiedNotification> get notifications => _notifications;
  NotificationStats? get stats => _stats;
  bool get isLoading => _isLoading;
  bool get hasMore => _hasMore;
  String? get error => _error;
  int get currentPage => _currentPage;
  String? get selectedType => _selectedType;
  String? get selectedStatus => _selectedStatus;
  String? get selectedActionStatus => _selectedActionStatus;

  // Computed getters
  List<UnifiedNotification> get unreadNotifications => 
      _notifications.where((n) => n.isUnread).toList();
  
  List<UnifiedNotification> get actionRequiredNotifications => 
      _notifications.where((n) => n.isActionRequired && n.isPendingAction).toList();
  
  List<UnifiedNotification> get reportNotifications => 
      _notifications.where((n) => n.isReportGenerated).toList();
  
  List<UnifiedNotification> get businessAlertNotifications => 
      _notifications.where((n) => n.isBusinessAlert).toList();

  int get unreadCount => unreadNotifications.length;
  int get pendingActionsCount => actionRequiredNotifications.length;

  /// Initialize the provider
  Future<void> initialize() async {
    await loadNotifications(refresh: true);
    await loadStats();
  }

  /// Load notifications with pagination
  Future<void> loadNotifications({
    bool refresh = false,
    String? type,
    String? status,
    String? actionStatus,
  }) async {
    if (refresh) {
      _currentPage = 1;
      _notifications.clear();
      _hasMore = true;
      _error = null;
    }

    if (_isLoading || !_hasMore) return;

    _setLoading(true);

    try {
      final response = await _apiService.getNotifications(
        page: _currentPage,
        limit: _pageSize,
        notificationType: type ?? _selectedType,
        status: status ?? _selectedStatus,
        actionStatus: actionStatus ?? _selectedActionStatus,
      );

      if (refresh) {
        _notifications = response.notifications;
      } else {
        _notifications.addAll(response.notifications);
      }

      _hasMore = response.hasMore;
      _currentPage = response.page + 1;
      _error = null;
    } catch (e) {
      _error = e.toString();
      debugPrint('Error loading notifications: $e');
    } finally {
      _setLoading(false);
    }
  }

  /// Load more notifications (pagination)
  Future<void> loadMoreNotifications() async {
    if (!_hasMore || _isLoading) return;
    await loadNotifications();
  }

  /// Refresh notifications
  Future<void> refreshNotifications() async {
    await loadNotifications(refresh: true);
    await loadStats();
  }

  /// Load notification statistics
  Future<void> loadStats() async {
    try {
      _stats = await _apiService.getNotificationStats();
      notifyListeners();
    } catch (e) {
      debugPrint('Error loading notification stats: $e');
    }
  }

  /// Get notification details
  Future<UnifiedNotification?> getNotificationDetails(String notificationId) async {
    try {
      final notification = await _apiService.getNotificationDetails(notificationId);
      
      // Update the notification in the list
      final index = _notifications.indexWhere((n) => n.notificationId == notificationId);
      if (index >= 0) {
        _notifications[index] = notification;
        notifyListeners();
      }
      
      return notification;
    } catch (e) {
      debugPrint('Error getting notification details: $e');
      return null;
    }
  }

  /// Mark notification as read
  Future<bool> markAsRead(String notificationId) async {
    try {
      await _apiService.markAsRead(notificationId);
      
      // Update the notification in the list
      final index = _notifications.indexWhere((n) => n.notificationId == notificationId);
      if (index >= 0) {
        _notifications[index] = _notifications[index].copyWith(
          status: 'read',
          readAt: DateTime.now(),
        );
        notifyListeners();
      }
      
      await loadStats();
      return true;
    } catch (e) {
      debugPrint('Error marking notification as read: $e');
      return false;
    }
  }

  /// Mark all notifications as read
  Future<bool> markAllAsRead() async {
    try {
      await _apiService.markAllAsRead();
      
      // Update all notifications in the list
      _notifications = _notifications.map((n) => n.copyWith(
        status: 'read',
        readAt: DateTime.now(),
      )).toList();
      
      notifyListeners();
      await loadStats();
      return true;
    } catch (e) {
      debugPrint('Error marking all notifications as read: $e');
      return false;
    }
  }

  /// Dismiss notification
  Future<bool> dismissNotification(String notificationId) async {
    try {
      await _apiService.dismissNotification(notificationId);
      
      // Remove the notification from the list
      _notifications.removeWhere((n) => n.notificationId == notificationId);
      notifyListeners();
      
      await loadStats();
      return true;
    } catch (e) {
      debugPrint('Error dismissing notification: $e');
      return false;
    }
  }

  /// Approve or reject action
  Future<ActionExecutionResult?> approveAction(
    String notificationId, 
    bool approved, 
    {String? rejectionReason}
  ) async {
    try {
      final request = ApprovalRequest(
        approved: approved,
        rejectionReason: rejectionReason,
      );
      
      final result = await _apiService.approveAction(notificationId, request);
      
      // Update the notification in the list
      final index = _notifications.indexWhere((n) => n.notificationId == notificationId);
      if (index >= 0) {
        _notifications[index] = _notifications[index].copyWith(
          actionStatus: approved ? 'approved' : 'rejected',
          approvedAt: approved ? DateTime.now() : null,
          rejectionReason: rejectionReason,
        );
        notifyListeners();
      }
      
      await loadStats();
      return result;
    } catch (e) {
      debugPrint('Error approving action: $e');
      return null;
    }
  }

  /// Filter notifications by type
  Future<void> filterByType(String? type) async {
    if (_selectedType == type) return;
    
    _selectedType = type;
    await loadNotifications(refresh: true, type: type);
  }

  /// Filter notifications by status
  Future<void> filterByStatus(String? status) async {
    if (_selectedStatus == status) return;
    
    _selectedStatus = status;
    await loadNotifications(refresh: true, status: status);
  }

  /// Filter notifications by action status
  Future<void> filterByActionStatus(String? actionStatus) async {
    if (_selectedActionStatus == actionStatus) return;
    
    _selectedActionStatus = actionStatus;
    await loadNotifications(refresh: true, actionStatus: actionStatus);
  }

  /// Clear all filters
  Future<void> clearFilters() async {
    _selectedType = null;
    _selectedStatus = null;
    _selectedActionStatus = null;
    await loadNotifications(refresh: true);
  }

  /// Load notifications by specific type
  Future<void> loadNotificationsByType(String type) async {
    _selectedType = type;
    await loadNotifications(refresh: true, type: type);
  }

  /// Load unread notifications only
  Future<void> loadUnreadNotifications() async {
    _selectedStatus = 'unread';
    await loadNotifications(refresh: true, status: 'unread');
  }

  /// Load action required notifications
  Future<void> loadActionRequiredNotifications() async {
    _selectedType = 'action_required';
    _selectedActionStatus = 'pending';
    await loadNotifications(refresh: true, type: 'action_required', actionStatus: 'pending');
  }

  /// Get notification by ID
  UnifiedNotification? getNotificationById(String notificationId) {
    try {
      return _notifications.firstWhere((n) => n.notificationId == notificationId);
    } catch (e) {
      return null;
    }
  }

  /// Set access token for API calls
  void setAccessToken(String token) {
    _apiService.setAccessToken(token);
  }

  /// Clear access token
  void clearAccessToken() {
    _apiService.clearAccessToken();
  }

  /// Private helper methods
  void _setLoading(bool loading) {
    _isLoading = loading;
    notifyListeners();
  }

  /// Clear all data
  void clear() {
    _notifications.clear();
    _stats = null;
    _isLoading = false;
    _hasMore = true;
    _error = null;
    _currentPage = 1;
    _selectedType = null;
    _selectedStatus = null;
    _selectedActionStatus = null;
    notifyListeners();
  }

  @override
  void dispose() {
    clear();
    super.dispose();
  }
}