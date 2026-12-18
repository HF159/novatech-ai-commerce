import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import '../../core/constants/api_endpoints.dart';
import '../models/unified_notification_model.dart';

class NotificationsApiService {
  static final NotificationsApiService _instance = NotificationsApiService._internal();
  factory NotificationsApiService() => _instance;
  NotificationsApiService._internal() {
    _dio = Dio();
    _setupInterceptors();
  }

  late final Dio _dio;
  final Logger _logger = Logger();
  String? _accessToken;
  static String get _baseUrl => '${ApiEndpoints.fastApiBaseUrl}/api/v1/unified-notifications';

  void _setupInterceptors() {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          if (_accessToken != null) {
            options.headers['Authorization'] = 'Bearer $_accessToken';
          }
          options.headers['Content-Type'] = 'application/json';
          options.headers['Accept'] = 'application/json';
          
          _logger.d('Notifications API Request: ${options.method} ${options.path}');
          handler.next(options);
        },
        onResponse: (response, handler) {
          _logger.d('Notifications API Response: ${response.statusCode} ${response.requestOptions.path}');
          handler.next(response);
        },
        onError: (error, handler) {
          _logger.e('Notifications API Error: ${error.requestOptions.path} - ${error.message}');
          handler.next(error);
        },
      ),
    );
    
    _dio.options.connectTimeout = const Duration(seconds: 15);
    _dio.options.receiveTimeout = const Duration(seconds: 30);
    _dio.options.sendTimeout = const Duration(seconds: 15);
  }

  void setAccessToken(String token) {
    _accessToken = token;
  }

  void clearAccessToken() {
    _accessToken = null;
  }

  /// Get notifications list with filtering options
  Future<NotificationListResponse> getNotifications({
    int page = 1,
    int limit = 20,
    String? notificationType,
    String? status,
    String? actionStatus,
    bool includeRead = true,
  }) async {
    try {
      final queryParams = <String, dynamic>{
        'page': page,
        'limit': limit,
        'include_read': includeRead,
      };
      
      if (notificationType != null) {
        queryParams['notification_type'] = notificationType;
      }
      if (status != null) {
        queryParams['status'] = status;
      }
      if (actionStatus != null) {
        queryParams['action_status'] = actionStatus;
      }

      final response = await _dio.get(
        _baseUrl,
        queryParameters: queryParams,
      );

      if ((response.statusCode ?? 0) == 200) {
        return NotificationListResponse.fromJson(response.data as Map<String, dynamic>);
      }

      throw NotificationApiException('Failed to fetch notifications', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get notification details
  Future<UnifiedNotification> getNotificationDetails(String notificationId) async {
    try {
      final response = await _dio.get('$_baseUrl/$notificationId');

      if ((response.statusCode ?? 0) == 200) {
        return UnifiedNotification.fromJson(response.data as Map<String, dynamic>);
      }

      throw NotificationApiException('Failed to fetch notification details', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Approve or reject an action notification
  Future<ActionExecutionResult> approveAction(
    String notificationId, 
    ApprovalRequest request,
  ) async {
    try {
      final response = await _dio.post(
        '$_baseUrl/$notificationId/approve',
        data: request.toJson(),
      );

      if ((response.statusCode ?? 0) == 200) {
        return ActionExecutionResult.fromJson(response.data as Map<String, dynamic>);
      }

      throw NotificationApiException('Failed to process action approval', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Dismiss a notification
  Future<void> dismissNotification(String notificationId) async {
    try {
      final response = await _dio.post('$_baseUrl/$notificationId/dismiss');

      if ((response.statusCode ?? 0) != 200) {
        throw NotificationApiException('Failed to dismiss notification', response.statusCode ?? 0);
      }
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Mark notification as read
  Future<void> markAsRead(String notificationId) async {
    try {
      final response = await _dio.post('$_baseUrl/$notificationId/mark-read');

      if ((response.statusCode ?? 0) != 200) {
        throw NotificationApiException('Failed to mark notification as read', response.statusCode ?? 0);
      }
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Mark all notifications as read
  Future<void> markAllAsRead() async {
    try {
      final response = await _dio.post('$_baseUrl/mark-all-read');

      if ((response.statusCode ?? 0) != 200) {
        throw NotificationApiException('Failed to mark all notifications as read', response.statusCode ?? 0);
      }
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Get notification statistics for dashboard
  Future<NotificationStats> getNotificationStats() async {
    try {
      final response = await _dio.get('$_baseUrl/stats/dashboard');

      if ((response.statusCode ?? 0) == 200) {
        return NotificationStats.fromJson(response.data as Map<String, dynamic>);
      }

      throw NotificationApiException('Failed to fetch notification stats', response.statusCode ?? 0);
    } on DioException catch (e) {
      throw _handleDioException(e);
    }
  }

  /// Filter notifications by type
  Future<NotificationListResponse> getNotificationsByType(String type, {int page = 1, int limit = 20}) async {
    return getNotifications(
      page: page,
      limit: limit,
      notificationType: type,
    );
  }

  /// Get unread notifications only
  Future<NotificationListResponse> getUnreadNotifications({int page = 1, int limit = 20}) async {
    return getNotifications(
      page: page,
      limit: limit,
      status: 'unread',
    );
  }

  /// Get notifications requiring action
  Future<NotificationListResponse> getActionRequiredNotifications({int page = 1, int limit = 20}) async {
    return getNotifications(
      page: page,
      limit: limit,
      notificationType: 'action_required',
      actionStatus: 'pending',
    );
  }

  /// Get report notifications
  Future<NotificationListResponse> getReportNotifications({int page = 1, int limit = 20}) async {
    return getNotifications(
      page: page,
      limit: limit,
      notificationType: 'report_generated',
    );
  }

  /// Get business alert notifications
  Future<NotificationListResponse> getBusinessAlertNotifications({int page = 1, int limit = 20}) async {
    return getNotifications(
      page: page,
      limit: limit,
      notificationType: 'business_alert',
    );
  }

  // Error Handling
  NotificationApiException _handleDioException(DioException e) {
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
        return NotificationApiException('Connection timeout. Please check your internet connection.', 408);
      
      case DioExceptionType.badResponse:
        final statusCode = e.response?.statusCode ?? 0;
        final message = _getErrorMessage(e.response?.data, statusCode);
        return NotificationApiException(message, statusCode);
      
      case DioExceptionType.cancel:
        return NotificationApiException('Request was cancelled.', 0);
      
      case DioExceptionType.connectionError:
        return NotificationApiException('No internet connection.', 0);
      
      default:
        return NotificationApiException('An unexpected error occurred.', 0);
    }
  }

  String _getErrorMessage(dynamic responseData, int statusCode) {
    if (responseData is Map<String, dynamic>) {
      if (responseData.containsKey('detail')) {
        return responseData['detail'] as String;
      }
      if (responseData.containsKey('message')) {
        return responseData['message'] as String;
      }
    }

    switch (statusCode) {
      case 400:
        return 'Bad request. Please check your input.';
      case 401:
        return 'Authentication failed. Please login again.';
      case 403:
        return 'Access denied. You don\'t have permission to perform this action.';
      case 404:
        return 'Notification not found.';
      case 422:
        return 'Invalid data provided. Please check your input.';
      case 429:
        return 'Too many requests. Please try again later.';
      case 500:
        return 'Server error. Please try again later.';
      case 503:
        return 'Service temporarily unavailable. Please try again later.';
      default:
        return 'An error occurred. Please try again.';
    }
  }
}

class NotificationApiException implements Exception {
  final String message;
  final int statusCode;

  NotificationApiException(this.message, this.statusCode);

  @override
  String toString() => 'NotificationApiException: $message (Status: $statusCode)';
}
