class StorageKeys {
  // Authentication
  static const String accessToken = 'access_token';
  static const String refreshToken = 'refresh_token';
  static const String userProfile = 'user_profile';
  static const String isLoggedIn = 'is_logged_in';
  static const String lastLoginTime = 'last_login_time';
  
  // User Preferences
  static const String userPreferences = 'user_preferences';
  static const String themeMode = 'theme_mode';
  static const String languageCode = 'language_code';
  static const String countryCode = 'country_code';
  
  // Voice Settings
  static const String voiceEnabled = 'voice_enabled';
  static const String voiceLanguage = 'voice_language';
  static const String voiceSpeed = 'voice_speed';
  static const String voicePitch = 'voice_pitch';
  static const String voiceGender = 'voice_gender';
  static const String highQualityAudio = 'high_quality_audio';
  static const String autoPlayResponses = 'auto_play_responses';
  static const String noiseReduction = 'noise_reduction';
  
  // Notification Settings
  static const String pushNotificationsEnabled = 'push_notifications_enabled';
  static const String businessAlertsEnabled = 'business_alerts_enabled';
  static const String aiInsightsEnabled = 'ai_insights_enabled';
  static const String conversationNotifications = 'conversation_notifications';
  static const String systemNotifications = 'system_notifications';
  static const String notificationSound = 'notification_sound';
  static const String notificationVibration = 'notification_vibration';
  static const String quietHours = 'quiet_hours';
  static const String quietHoursStart = 'quiet_hours_start';
  static const String quietHoursEnd = 'quiet_hours_end';
  
  // App Settings
  static const String firstLaunch = 'first_launch';
  static const String onboardingCompleted = 'onboarding_completed';
  static const String appVersion = 'app_version';
  static const String lastUpdateCheck = 'last_update_check';
  static const String analyticsEnabled = 'analytics_enabled';
  static const String crashReportingEnabled = 'crash_reporting_enabled';
  
  // Conversation Settings
  static const String conversationHistory = 'conversation_history';
  static const String maxConversationsStored = 'max_conversations_stored';
  static const String autoSaveConversations = 'auto_save_conversations';
  static const String conversationBackup = 'conversation_backup';
  static const String lastConversationId = 'last_conversation_id';
  
  // Hive Box Names
  static const String conversationsBox = 'conversations_box';
  static const String messagesBox = 'messages_box';
  static const String conversationCacheBox = 'conversation_cache_box';
  
  // Cache Settings
  static const String imageCacheEnabled = 'image_cache_enabled';
  static const String audioCacheEnabled = 'audio_cache_enabled';
  static const String maxCacheSize = 'max_cache_size';
  static const String cacheExpirationDays = 'cache_expiration_days';
  static const String lastCacheCleanup = 'last_cache_cleanup';
  
  // Performance Settings
  static const String animationsEnabled = 'animations_enabled';
  static const String hapticFeedback = 'haptic_feedback';
  static const String debugMode = 'debug_mode';
  static const String performanceMode = 'performance_mode';
  
  // Business Settings
  static const String businessProfile = 'business_profile';
  static const String businessCategory = 'business_category';
  static const String businessMetrics = 'business_metrics';
  static const String defaultCurrency = 'default_currency';
  static const String timeZone = 'time_zone';
  static const String dateFormat = 'date_format';
  static const String timeFormat = 'time_format';
  
  // AI Settings
  static const String aiPersonality = 'ai_personality';
  static const String aiVerbosity = 'ai_verbosity';
  static const String aiResponseStyle = 'ai_response_style';
  static const String contextAwareness = 'context_awareness';
  static const String businessContext = 'business_context';
  
  // Security Settings
  static const String biometricAuthEnabled = 'biometric_auth_enabled';
  static const String pinEnabled = 'pin_enabled';
  static const String autoLockEnabled = 'auto_lock_enabled';
  static const String autoLockTimeout = 'auto_lock_timeout';
  static const String screenRecordingBlocked = 'screen_recording_blocked';
  
  // Data Usage Settings
  static const String dataUsageTracking = 'data_usage_tracking';
  static const String wifiOnlyUploads = 'wifi_only_uploads';
  static const String compressAudio = 'compress_audio';
  static const String offlineMode = 'offline_mode';
  static const String syncOnWifiOnly = 'sync_on_wifi_only';
  
  // Backup & Sync Settings
  static const String backupEnabled = 'backup_enabled';
  static const String autoBackup = 'auto_backup';
  static const String backupFrequency = 'backup_frequency';
  static const String lastBackupTime = 'last_backup_time';
  static const String cloudSyncEnabled = 'cloud_sync_enabled';
  
  // Tutorial & Help Settings
  static const String tutorialCompleted = 'tutorial_completed';
  static const String hintsEnabled = 'hints_enabled';
  static const String tooltipsEnabled = 'tooltips_enabled';
  static const String helpOverlayShown = 'help_overlay_shown';
  
  // Statistics
  static const String totalConversations = 'total_conversations';
  static const String totalVoiceMessages = 'total_voice_messages';
  static const String totalTextMessages = 'total_text_messages';
  static const String totalSessionTime = 'total_session_time';
  static const String averageSessionLength = 'average_session_length';
  static const String lastSessionDate = 'last_session_date';
  
  // Feature Usage
  static const String voiceFeatureUsage = 'voice_feature_usage';
  static const String businessAnalyticsUsage = 'business_analytics_usage';
  static const String notificationUsage = 'notification_usage';
  static const String searchUsage = 'search_usage';
  
  // Device Information
  static const String deviceId = 'device_id';
  static const String deviceModel = 'device_model';
  static const String osVersion = 'os_version';
  static const String appInstallDate = 'app_install_date';
  
  // Error Tracking
  static const String lastErrorTime = 'last_error_time';
  static const String errorCount = 'error_count';
  static const String lastCrashTime = 'last_crash_time';
  
  // A/B Testing
  static const String abTestVariant = 'ab_test_variant';
  static const String experimentFlags = 'experiment_flags';
  
  // Helper methods for generating dynamic keys
  static String conversationKey(String conversationId) {
    return 'conversation_$conversationId';
  }
  
  static String notificationKey(String notificationId) {
    return 'notification_$notificationId';
  }
  
  static String userSettingKey(String userId, String setting) {
    return 'user_${userId}_$setting';
  }
  
  static String cacheKey(String type, String id) {
    return 'cache_${type}_$id';
  }
  
  static String timestampKey(String action) {
    return 'timestamp_$action';
  }
  
  // Key validation
  static bool isValidKey(String key) {
    return key.isNotEmpty && 
           key.length <= 255 && 
           !key.contains(' ') && 
           RegExp(r'^[a-zA-Z0-9_]+$').hasMatch(key);
  }
  
  // Get all preference keys
  static List<String> get allPreferenceKeys => [
    userPreferences,
    themeMode,
    languageCode,
    countryCode,
    voiceEnabled,
    voiceLanguage,
    voiceSpeed,
    voicePitch,
    voiceGender,
    highQualityAudio,
    autoPlayResponses,
    noiseReduction,
    pushNotificationsEnabled,
    businessAlertsEnabled,
    aiInsightsEnabled,
    conversationNotifications,
    systemNotifications,
    notificationSound,
    notificationVibration,
    animationsEnabled,
    hapticFeedback,
  ];
  
  // Get all security-related keys
  static List<String> get securityKeys => [
    accessToken,
    refreshToken,
    biometricAuthEnabled,
    pinEnabled,
    autoLockEnabled,
    autoLockTimeout,
    screenRecordingBlocked,
  ];
}