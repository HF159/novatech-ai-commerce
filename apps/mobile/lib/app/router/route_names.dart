class RouteNames {
  // Base routes
  static const String splash = '/';
  static const String onboarding = '/onboarding';
  static const String login = '/login';
  static const String register = '/register';
  static const String main = '/main';

  // Main navigation routes
  static const String voiceChat = '/voice-chat';
  static const String conversations = '/conversations';
  static const String notifications = '/notifications';
  static const String settings = '/settings';

  // Voice chat routes
  static const String voiceChatDetail = '/voice-chat/detail';
  static const String voiceSettings = '/voice-chat/settings';

  // Conversation routes
  static const String conversationDetail = '/conversations/detail';
  static const String conversationSearch = '/conversations/search';

  // Notification routes
  static const String notificationDetail = '/notifications/detail';
  static const String notificationSettings = '/notifications/settings';

  // Settings routes
  static const String profile = '/settings/profile';
  static const String preferences = '/settings/preferences';
  static const String about = '/settings/about';
  static const String help = '/settings/help';

  // Auth routes
  static const String forgotPassword = '/auth/forgot-password';
  static const String resetPassword = '/auth/reset-password';

  // Utility methods
  static bool isAuthRoute(String route) {
    return [login, register, forgotPassword, resetPassword].contains(route);
  }

  static bool isMainRoute(String route) {
    return [voiceChat, conversations, notifications, settings].contains(route);
  }

  static bool requiresAuth(String route) {
    // For now, disable auth requirement for main routes to fix navigation
    return ![splash, onboarding, login, register, forgotPassword, resetPassword, main, voiceChat, conversations, notifications, settings]
        .contains(route);
  }

  static String getMainRouteFromIndex(int index) {
    switch (index) {
      case 0:
        return voiceChat;
      case 1:
        return conversations;
      case 2:
        return notifications;
      case 3:
        return settings;
      default:
        return voiceChat;
    }
  }

  static int getIndexFromMainRoute(String route) {
    switch (route) {
      case voiceChat:
        return 0;
      case conversations:
        return 1;
      case notifications:
        return 2;
      case settings:
        return 3;
      default:
        return 0;
    }
  }
}