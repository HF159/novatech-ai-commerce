● 📱 FLUTTER MOBILE APP - API INTEGRATION DOCUMENTATION

  🎯 FUNCTIONALITY OVERVIEW

  This documentation covers the new AI Actions functionality to be added to your existing Flutter app, keeping all current chat and call features
  unchanged.

  🔗 FASTAPI INTEGRATION

  Base Configuration

  class ApiConfig {
    static const String baseUrl = 'http://your-fastapi-url:8001';
    static const String wsUrl = 'ws://your-fastapi-url:8001';
  }

  📡 API ENDPOINTS TO INTEGRATE

  1. AI Actions Management

  Get Pending Actions

  // Endpoint: GET /api/v1/ai-actions/pending
  Future<List<PendingAction>> getPendingActions() async {
    final response = await http.get(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/ai-actions/pending'),
      headers: {'Authorization': 'Bearer $userToken'}
    );
    return PendingAction.fromJsonList(response.data);
  }

  Get Action Preview

  // Endpoint: GET /api/v1/ai-actions/{action_id}/preview
  Future<ActionPreview> getActionPreview(String actionId) async {
    final response = await http.get(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/ai-actions/$actionId/preview'),
      headers: {'Authorization': 'Bearer $userToken'}
    );
    return ActionPreview.fromJson(response.data);
  }

  Approve/Reject Action

  // Endpoint: POST /api/v1/ai-actions/{action_id}/approve
  Future<ActionResult> approveAction(String actionId, bool approved, [String? reason]) async {
    final response = await http.post(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/ai-actions/$actionId/approve'),
      headers: {'Authorization': 'Bearer $userToken'},
      body: json.encode({
        'action_id': actionId,
        'approved': approved,
        'rejection_reason': reason
      })
    );
    return ActionResult.fromJson(response.data);
  }

  2. Owner Chat with AI Actions

  Send Message to AI

  // Endpoint: POST /api/v1/owner/chat/message
  Future<AIResponse> sendOwnerMessage(String message, [String? conversationId]) async {
    final response = await http.post(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/owner/chat/message'),
      headers: {'Authorization': 'Bearer $userToken'},
      body: json.encode({
        'message': message,
        'conversation_id': conversationId
      })
    );
    return AIResponse.fromJson(response.data);
  }

  Get Owner Dashboard

  // Endpoint: GET /api/v1/owner/chat/dashboard
  Future<OwnerDashboard> getOwnerDashboard() async {
    final response = await http.get(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/owner/chat/dashboard'),
      headers: {'Authorization': 'Bearer $userToken'}
    );
    return OwnerDashboard.fromJson(response.data);
  }

  3. Reports Management

  Get Saved Reports

  // Endpoint: GET /api/v1/ai-actions/reports
  Future<List<SavedReport>> getSavedReports() async {
    final response = await http.get(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/ai-actions/reports'),
      headers: {'Authorization': 'Bearer $userToken'}
    );
    return SavedReport.fromJsonList(response.data);
  }

  Get Report Details

  // Endpoint: GET /api/v1/ai-actions/reports/{report_id}
  Future<ReportDetails> getReportDetails(String reportId) async {
    final response = await http.get(
      Uri.parse('${ApiConfig.baseUrl}/api/v1/ai-actions/reports/$reportId'),
      headers: {'Authorization': 'Bearer $userToken'}
    );
    return ReportDetails.fromJson(response.data);
  }

  📱 PUSH NOTIFICATIONS INTEGRATION

  Firebase Setup

  class NotificationService {
    static Future<void> initialize() async {
      FirebaseMessaging messaging = FirebaseMessaging.instance;

      // Request permission
      await messaging.requestPermission();

      // Get FCM token
      String? token = await messaging.getToken();
      // Send token to FastAPI for registration

      // Handle foreground messages
      FirebaseMessaging.onMessage.listen((RemoteMessage message) {
        _handleNotification(message);
      });

      // Handle background messages
      FirebaseMessaging.onMessageOpenedApp.listen((RemoteMessage message) {
        _handleNotificationTap(message);
      });
    }

    static void _handleNotification(RemoteMessage message) {
      if (message.data['type'] == 'action_approval') {
        // Show in-app notification for action approval
        _showActionApprovalNotification(message.data);
      }
    }

    static void _handleNotificationTap(RemoteMessage message) {
      if (message.data['type'] == 'action_approval') {
        // Navigate to actions screen
        navigatorKey.currentState?.pushNamed('/actions');
      }
    }
  }

  🔄 WEBSOCKET INTEGRATION

  Real-time Updates

  class WebSocketService {
    IOWebSocketChannel? _channel;

    void connect(String userId, String token) {
      _channel = IOWebSocketChannel.connect(
        '${ApiConfig.wsUrl}/ws/owner/chat?token=$token'
      );

      _channel!.stream.listen((message) {
        final data = json.decode(message);
        _handleWebSocketMessage(data);
      });
    }

    void _handleWebSocketMessage(Map<String, dynamic> data) {
      switch (data['type']) {
        case 'ai_response':
          // Handle AI chat response
          _handleAIResponse(data);
          break;
        case 'action_created':
          // Handle new action created
          _handleActionCreated(data);
          break;
        case 'notification':
          // Handle real-time notification
          _handleRealtimeNotification(data);
          break;
      }
    }

    void sendMessage(String message) {
      _channel?.sink.add(json.encode({
        'type': 'chat_message',
        'content': message
      }));
    }
  }

  📋 DATA MODELS

  Action Models

  class PendingAction {
    final String actionId;
    final String actionType;
    final DateTime createdAt;
    final DateTime expiresAt;
    final String priority;
    final String? ownerRequest;
    final String? aiSuggestion;

    PendingAction({
      required this.actionId,
      required this.actionType,
      required this.createdAt,
      required this.expiresAt,
      required this.priority,
      this.ownerRequest,
      this.aiSuggestion,
    });

    factory PendingAction.fromJson(Map<String, dynamic> json) {
      return PendingAction(
        actionId: json['action_id'],
        actionType: json['action_type'],
        createdAt: DateTime.parse(json['created_at']),
        expiresAt: DateTime.parse(json['expires_at']),
        priority: json['priority'],
        ownerRequest: json['owner_request'],
        aiSuggestion: json['ai_suggestion'],
      );
    }
  }

  class ActionPreview {
    final String actionId;
    final String previewType;
    final Map<String, dynamic> previewData;
    final String aiReasoning;
    final String? estimatedImpact;

    ActionPreview({
      required this.actionId,
      required this.previewType,
      required this.previewData,
      required this.aiReasoning,
      this.estimatedImpact,
    });

    factory ActionPreview.fromJson(Map<String, dynamic> json) {
      return ActionPreview(
        actionId: json['action_id'],
        previewType: json['preview_type'],
        previewData: json['preview_data'],
        aiReasoning: json['ai_reasoning'],
        estimatedImpact: json['estimated_impact'],
      );
    }
  }

  Report Models

  class SavedReport {
    final String reportId;
    final String title;
    final String reportType;
    final DateTime createdAt;
    final String? conversationContext;
    final bool read;

    SavedReport({
      required this.reportId,
      required this.title,
      required this.reportType,
      required this.createdAt,
      this.conversationContext,
      required this.read,
    });

    factory SavedReport.fromJson(Map<String, dynamic> json) {
      return SavedReport(
        reportId: json['report_id'],
        title: json['title'],
        reportType: json['report_type'],
        createdAt: DateTime.parse(json['created_at']),
        conversationContext: json['conversation_context'],
        read: json['read_at'] != null,
      );
    }
  }

  🎛️ STATE MANAGEMENT

  Provider Setup

  class AIActionsProvider extends ChangeNotifier {
    List<PendingAction> _pendingActions = [];
    List<SavedReport> _reports = [];
    bool _loading = false;

    List<PendingAction> get pendingActions => _pendingActions;
    List<SavedReport> get reports => _reports;
    bool get loading => _loading;

    Future<void> loadPendingActions() async {
      _loading = true;
      notifyListeners();

      try {
        _pendingActions = await ApiService.getPendingActions();
      } catch (e) {
        // Handle error
      } finally {
        _loading = false;
        notifyListeners();
      }
    }

    Future<void> approveAction(String actionId, bool approved) async {
      try {
        await ApiService.approveAction(actionId, approved);
        // Remove from pending list
        _pendingActions.removeWhere((action) => action.actionId == actionId);
        notifyListeners();
      } catch (e) {
        // Handle error
      }
    }
  }

  🔧 IMPLEMENTATION FUNCTIONS

  1. Action Approval Functionality

  class ActionApprovalService {
    static Future<void> approveAction(String actionId) async {
      try {
        final result = await ApiService.approveAction(actionId, true);

        // Show success message
        showSnackBar('Action approved successfully');

        // Refresh pending actions
        Provider.of<AIActionsProvider>(context, listen: false).loadPendingActions();

      } catch (e) {
        showSnackBar('Failed to approve action: $e');
      }
    }

    static Future<void> rejectAction(String actionId, String reason) async {
      try {
        final result = await ApiService.approveAction(actionId, false, reason);

        showSnackBar('Action rejected');
        Provider.of<AIActionsProvider>(context, listen: false).loadPendingActions();

      } catch (e) {
        showSnackBar('Failed to reject action: $e');
      }
    }
  }

  2. Chat Integration with Actions

  class OwnerChatService {
    static Future<void> sendMessageWithActions(String message) async {
      try {
        final response = await ApiService.sendOwnerMessage(message);

        // Handle AI response
        _addMessageToChat(response.content, isAI: true);

        // Check if actions were created
        if (response.actionsCreated.isNotEmpty) {
          _showActionCreatedAlert(response.actionsCreated.length);
        }

      } catch (e) {
        showSnackBar('Failed to send message: $e');
      }
    }

    static void _showActionCreatedAlert(int actionCount) {
      showDialog(
        context: context,
        builder: (context) => AlertDialog(
          title: Text('AI Action Created'),
          content: Text('$actionCount action(s) created and awaiting your approval.'),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: Text('OK'),
            ),
            TextButton(
              onPressed: () {
                Navigator.pop(context);
                Navigator.pushNamed(context, '/actions');
              },
              child: Text('View Actions'),
            ),
          ],
        ),
      );
    }
  }

  3. Report Viewing Functionality

  class ReportViewingService {
    static Future<void> viewReport(String reportId) async {
      try {
        final reportDetails = await ApiService.getReportDetails(reportId);

        // Navigate to report view screen
        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ReportViewScreen(report: reportDetails),
          ),
        );

      } catch (e) {
        showSnackBar('Failed to load report: $e');
      }
    }
  }

  🔔 NOTIFICATION HANDLING

  Local Notification Setup

  class LocalNotificationService {
    static Future<void> showActionApprovalNotification(Map<String, dynamic> data) async {
      const AndroidNotificationDetails androidPlatformChannelSpecifics =
          AndroidNotificationDetails(
        'action_approval_channel',
        'Action Approvals',
        channelDescription: 'Notifications for AI action approvals',
        importance: Importance.high,
        priority: Priority.high,
      );

      const NotificationDetails platformChannelSpecifics =
          NotificationDetails(android: androidPlatformChannelSpecifics);

      await flutterLocalNotificationsPlugin.show(
        0,
        data['title'],
        data['message'],
        platformChannelSpecifics,
        payload: json.encode(data),
      );
    }
  }

  ⚙️ CONFIGURATION SETUP

  API Service Configuration

  class ApiService {
    static final Dio _dio = Dio();

    static void configure() {
      _dio.options.baseUrl = ApiConfig.baseUrl;
      _dio.options.connectTimeout = 10000;
      _dio.options.receiveTimeout = 10000;

      // Add interceptor for authentication
      _dio.interceptors.add(
        InterceptorsWrapper(
          onRequest: (options, handler) {
            options.headers['Authorization'] = 'Bearer ${AuthService.getToken()}';
            handler.next(options);
          },
        ),
      );
    }
  }

  📱 INTEGRATION CHECKLIST

  Step 1: Setup

  - Add HTTP client dependency (dio)
  - Add WebSocket dependency (web_socket_channel)
  - Add Firebase messaging
  - Configure API endpoints

  Step 2: Data Models

  - Create PendingAction model
  - Create ActionPreview model
  - Create SavedReport model
  - Create AIResponse model

  Step 3: Services

  - Implement API service
  - Setup WebSocket service
  - Configure notification service
  - Create state management

  Step 4: UI Integration

  - Add new navigation tabs/screens
  - Implement action approval UI
  - Create report viewing UI
  - Add notification handling

  Step 5: Testing

  - Test API connections
  - Test push notifications
  - Test WebSocket connection
  - Test action approval flow

  🔗 REQUIRED DEPENDENCIES

  dependencies:
    dio: ^5.0.0
    web_socket_channel: ^2.4.0
    firebase_messaging: ^14.0.0
    flutter_local_notifications: ^17.0.0
    provider: ^6.0.0

  ---
  This documentation provides all the functionality implementation details needed to integrate AI Actions into your existing Flutter app while keeping     
   current features unchanged.