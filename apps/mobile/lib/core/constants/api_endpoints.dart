import '../config/app_config.dart';

class ApiEndpoints {
  // CENTRALIZED CONFIGURATION - All URLs now come from AppConfig
  // To change FastAPI port, update only AppConfig.fastApiPort
  
  // Base URLs from centralized config
  static String get _laravelBaseUrl => AppConfig.laravelBaseUrl;
  static String get _fastApiBaseUrl => AppConfig.fastApiBaseUrl;
  static String get _webSocketBaseUrl => AppConfig.webSocketBaseUrl;
  
  // Base URLs
  static String get laravelBaseUrl => _laravelBaseUrl;
  static String get fastApiBaseUrl => _fastApiBaseUrl;
  static String get webSocketBase => _webSocketBaseUrl;
  
  // ========================
  // REAL FASTAPI ENDPOINTS
  // ========================
  
  // Voice API Endpoints (FastAPI)
  static String get availableVoices => '$_fastApiBaseUrl/api/v1/voice/voices';
  static String get voiceStats => '$_fastApiBaseUrl/api/v1/voice/stats';
  static String get voiceSettings => '$_fastApiBaseUrl/api/v1/voice/settings';
  static String get voiceHistory => '$_fastApiBaseUrl/api/v1/voice/history';
  static String get testVoice => '$_fastApiBaseUrl/api/v1/voice/test-voice';
  static String get voiceHealth => '$_fastApiBaseUrl/api/v1/voice/health';
  static String get audioToText => '$_fastApiBaseUrl/api/v1/voice/audio-to-text';
  
  // Business AI Endpoints (FastAPI)
  static String get textQuery => '$_fastApiBaseUrl/api/v1/business-ai/text-query';
  static String get voiceQuery => '$_fastApiBaseUrl/api/v1/voice/query';
  static String get aiCapabilities => '$_fastApiBaseUrl/api/v1/business-ai/capabilities';
  static String get salesForecast => '$_fastApiBaseUrl/api/v1/business-ai/sales-forecast';
  static String get customerChurn => '$_fastApiBaseUrl/api/v1/business-ai/customer-churn';
  static String get inventoryPrediction => '$_fastApiBaseUrl/api/v1/business-ai/inventory-prediction';
  
  // Flutter API Endpoints (FastAPI)
  static String get flutterChatSessions => '$_fastApiBaseUrl/api/v1/flutter/chat-sessions';
  static String get flutterBusinessSettings => '$_fastApiBaseUrl/api/v1/flutter/business-settings';
  static String get flutterNotifications => '$_fastApiBaseUrl/api/v1/flutter/notifications';
  static String get flutterEmailCampaigns => '$_fastApiBaseUrl/api/v1/flutter/email-campaigns';
  
  // Flutter Business Chat Session Endpoints (FastAPI) - Based on new API specification
  static String get chatSessions => '$_fastApiBaseUrl/api/v1/flutter-business/chat/sessions';
  static String chatSession(String sessionId) => '$_fastApiBaseUrl/api/v1/flutter-business/chat/sessions/$sessionId';
  static String chatSessionMessages(String sessionId) => '$_fastApiBaseUrl/api/v1/flutter-business/chat/sessions/$sessionId/messages';
  static String get voiceCapabilities => '$_fastApiBaseUrl/api/v1/voice/capabilities';
  
  // Business AI Conversation Management - Updated to match new API implementation
  static String get createBusinessConversation => '$_fastApiBaseUrl/api/v1/business-ai/conversations/create';
  static String get continueBusinessConversation => '$_fastApiBaseUrl/api/v1/business-ai/conversations/continue';
  static String conversationHistory(String conversationId) => '$_fastApiBaseUrl/api/v1/business-ai/conversations/$conversationId/history';
  static String deleteConversation(String conversationId) => '$_fastApiBaseUrl/api/v1/business-ai/conversations/$conversationId';
  static String get allBusinessConversations => '$_fastApiBaseUrl/api/v1/business-ai/conversations';
  static String conversationsByUser(String email) => '$_fastApiBaseUrl/api/v1/business-ai/conversations/user/$email';
  static String updateConversationTitle(String conversationId) => '$_fastApiBaseUrl/api/v1/business-ai/conversations/$conversationId/title';
  
  // Legacy endpoint (keeping for backward compatibility)
  static String get businessAITextQuery => '$_fastApiBaseUrl/api/v1/business-ai/text-query';
  
  // WebSocket Endpoints (Real FastAPI)
  static String chatWebSocket(String userId) => '$_webSocketBaseUrl/ws/chat?user_id=$userId';
  static String realtimeVoiceWebSocket(String userId) => '$_webSocketBaseUrl/ws/realtime-voice?user_id=$userId';
  
  // System Endpoints  
  static String get health => '$_fastApiBaseUrl/health';
  static String get version => '$_fastApiBaseUrl/version';
  static String get status => '$_fastApiBaseUrl/status';
  
  // ========================
  // HELPER METHODS
  // ========================
  
  static String voiceHistoryWithParams({int limit = 10, int offset = 0}) {
    return '$voiceHistory?limit=$limit&offset=$offset';
  }
  
  static String salesForecastWithDays({int days = 30}) {
    return '$salesForecast?days=$days';
  }
  
  static String flutterChatSessionsWithParams({int limit = 20, int offset = 0}) {
    return '$flutterChatSessions?limit=$limit&offset=$offset';
  }
  
  static String flutterNotificationsWithParams({int limit = 20, int offset = 0}) {
    return '$flutterNotifications?limit=$limit&offset=$offset';
  }
  
  // ========================
  // AUTHENTICATION ENDPOINTS (Laravel Backend)
  // ========================
  
  static String get login => '$_laravelBaseUrl/api/auth/login';
  static String get register => '$_laravelBaseUrl/api/auth/register';
  static String get logout => '$_laravelBaseUrl/api/auth/logout';
  static String get userProfile => '$_laravelBaseUrl/api/auth/user';
  
  // ========================
  // AI SERVICE ENDPOINTS (FastAPI)
  // ========================
  
  static String get voiceMessage => '$_fastApiBaseUrl/conversation/voice';
  static String get textMessage => '$_fastApiBaseUrl/conversation/text';
  static String get conversations => '$_fastApiBaseUrl/conversation/list';
  static String conversation(String id) => '$_fastApiBaseUrl/conversation/$id';
  static String get notifications => '$_fastApiBaseUrl/notifications';
  static String markAsRead(String notificationId) => '$_fastApiBaseUrl/notifications/$notificationId/read';
  static String get markAllRead => '$_fastApiBaseUrl/notifications/mark-all-read';
  static String get businessAnalytics => '$_fastApiBaseUrl/analytics/business';
  static String get salesMetrics => '$_fastApiBaseUrl/analytics/sales';
  static String get revenueAnalysis => '$_fastApiBaseUrl/analytics/revenue';
  static String get audioTranscribe => '$_fastApiBaseUrl/audio/transcribe';
  static String get audioSynthesize => '$_fastApiBaseUrl/audio/synthesize';
  
  // ========================
  // VALIDATION HELPERS
  // ========================
  
  static bool isValidEndpoint(String endpoint) {
    try {
      final uri = Uri.parse(endpoint);
      return uri.isAbsolute && (uri.scheme == 'http' || uri.scheme == 'https');
    } catch (e) {
      return false;
    }
  }
  
  static String withQuery(String endpoint, Map<String, String> params) {
    final uri = Uri.parse(endpoint);
    final newUri = uri.replace(queryParameters: {
      ...uri.queryParameters,
      ...params,
    });
    return newUri.toString();
  }
}