class AppConstants {
  // App Information
  static const String appName = 'Nova TECH Business AI';
  static const String appVersion = '1.0.0';
  static const String appDescription = 'ChatGPT-style voice business intelligence assistant';
  
  // API Configuration - Now centralized in AppConfig
  // Import '../config/app_config.dart' to use AppConfig.fastApiBaseUrl
  static const String defaultApiBaseUrl = 'http://localhost:8005';  // Updated to 8005
  static const String defaultWebSocketUrl = 'ws://localhost:8005';  // Updated to 8005
  
  // Audio Configuration
  static const int audioSampleRate = 44100;
  static const int audioBitRate = 128000;
  static const int maxRecordingDurationSeconds = 120; // 2 minutes
  static const int minRecordingDurationMs = 1000; // 1 second
  
  // Voice Interface Configuration
  static const Duration voiceButtonAnimationDuration = Duration(milliseconds: 300);
  static const Duration voiceStatusUpdateInterval = Duration(milliseconds: 100);
  static const Duration aiThinkingUpdateInterval = Duration(milliseconds: 500);
  static const Duration webSocketReconnectDelay = Duration(seconds: 5);
  
  // UI Configuration
  static const double defaultPadding = 16.0;
  static const double defaultMargin = 8.0;
  static const double defaultBorderRadius = 12.0;
  static const double voiceButtonSize = 120.0;
  static const double voiceButtonMaxSize = 140.0;
  static const double voiceButtonMinSize = 100.0;
  
  // Chat Configuration
  static const int maxMessagesInMemory = 100;
  static const int conversationPreviewLength = 100;
  static const Duration typingIndicatorDelay = Duration(milliseconds: 800);
  
  // Notification Configuration
  static const int maxNotificationsDisplayed = 50;
  static const Duration notificationAutoHideDuration = Duration(seconds: 5);
  
  // Storage Keys
  static const String hiveBoxName = 'nova_tech_storage';
  static const String conversationsBoxName = 'conversations';
  static const String notificationsBoxName = 'notifications';
  static const String settingsBoxName = 'settings';
  static const String userProfileBoxName = 'user_profile';
  
  // Animation Durations
  static const Duration fastAnimation = Duration(milliseconds: 200);
  static const Duration normalAnimation = Duration(milliseconds: 300);
  static const Duration slowAnimation = Duration(milliseconds: 500);
  static const Duration extraSlowAnimation = Duration(milliseconds: 800);
  
  // Debounce Durations
  static const Duration searchDebounce = Duration(milliseconds: 300);
  static const Duration inputDebounce = Duration(milliseconds: 500);
  
  // File Paths
  static const String assetsImagesPath = 'assets/images/';
  static const String assetsIconsPath = 'assets/icons/';
  static const String assetsAnimationsPath = 'assets/animations/';
  static const String assetsFontsPath = 'assets/fonts/';
  
  // Error Messages
  static const String networkErrorMessage = 'Network connection error. Please check your internet connection.';
  static const String audioPermissionErrorMessage = 'Microphone permission is required for voice features.';
  static const String audioRecordingErrorMessage = 'Failed to record audio. Please try again.';
  static const String aiServiceErrorMessage = 'AI service is temporarily unavailable. Please try again later.';
  static const String conversationLoadErrorMessage = 'Failed to load conversation history.';
  static const String genericErrorMessage = 'Something went wrong. Please try again.';
  
  // Success Messages
  static const String audioRecordedSuccessMessage = 'Audio recorded successfully';
  static const String conversationSavedMessage = 'Conversation saved';
  static const String settingsSavedMessage = 'Settings saved successfully';
  
  // Voice States
  static const String voiceStateIdle = 'Ready to listen';
  static const String voiceStateListening = 'Listening...';
  static const String voiceStateThinking = 'AI is thinking...';
  static const String voiceStateReady = 'Tap to hear response';
  static const String voiceStateError = 'Error occurred';
  
  // AI Thinking Phases
  static const List<String> aiThinkingPhases = [
    'Processing your question...',
    'Analyzing business data...',
    'Generating insights...',
    'Preparing response...',
    'Almost ready...',
  ];
  
  // Business Intelligence Categories
  static const List<String> businessCategories = [
    'Sales Analytics',
    'Revenue Tracking',
    'Customer Insights',
    'Market Analysis',
    'Performance Metrics',
    'Financial Reports',
    'Growth Predictions',
    'Competitive Analysis',
  ];
  
  // Conversation Topics
  static const List<String> conversationTopics = [
    'General Business Inquiry',
    'Sales Performance',
    'Revenue Analysis',
    'Customer Analytics',
    'Market Research',
    'Financial Planning',
    'Growth Strategy',
    'Operational Efficiency',
  ];
  
  // Time Formats
  static const String timeFormat12Hour = 'h:mm a';
  static const String timeFormat24Hour = 'HH:mm';
  static const String dateFormat = 'MMM dd, yyyy';
  static const String dateTimeFormat = 'MMM dd, yyyy at h:mm a';
  static const String relativeDateFormat = 'relative';
  
  // Validation Rules
  static const int minUsernameLength = 3;
  static const int maxUsernameLength = 30;
  static const int minPasswordLength = 8;
  static const int maxPasswordLength = 128;
  static const int maxMessageLength = 2000;
  static const int maxConversationTitleLength = 100;
  
  // Performance Thresholds
  static const int maxImageCacheSize = 100; // MB
  static const int maxAudioCacheSize = 200; // MB
  static const Duration cacheExpiration = Duration(days: 7);
  static const int maxConcurrentApiCalls = 5;
  
  // Feature Flags
  static const bool enableCrashlytics = true;
  static const bool enableAnalytics = true;
  static const bool enablePushNotifications = true;
  static const bool enableVoiceFeatures = true;
  static const bool enableOfflineMode = true;
  static const bool enableDebugMode = false; // Set to false for production
}