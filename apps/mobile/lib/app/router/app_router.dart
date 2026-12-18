import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../presentation/providers/auth_provider.dart';
import '../../presentation/screens/splash/splash_screen.dart';
import '../../presentation/screens/auth/login_screen.dart';
import '../../presentation/screens/auth/onboarding_screen.dart';
import '../../presentation/screens/main/main_screen.dart';
import '../../presentation/screens/voice/voice_chat_screen.dart';
import '../../presentation/screens/voice/voice_settings_screen.dart';
import '../../presentation/screens/conversations/conversations_screen.dart';
import '../../presentation/screens/conversations/conversation_detail_screen.dart';
import '../../presentation/screens/conversations/conversation_search_screen.dart';
import '../../presentation/screens/notifications/notifications_screen.dart';
import '../../presentation/screens/notifications/notification_detail_screen.dart';
import '../../presentation/screens/notifications/notification_settings_screen.dart';
import '../../presentation/screens/settings/settings_screen.dart';
import '../../presentation/screens/settings/profile_screen.dart';
import '../../presentation/screens/settings/preferences_screen.dart';
import '../../presentation/screens/settings/about_screen.dart';
import 'route_names.dart';

class AppRouter {
  static Route<dynamic> generateRoute(RouteSettings settings) {
    switch (settings.name) {
      case RouteNames.splash:
        return _buildRoute(const SplashScreen(), settings);

      case RouteNames.onboarding:
        return _buildRoute(const OnboardingScreen(), settings);

      case RouteNames.login:
        return _buildRoute(const LoginScreen(), settings);

      case RouteNames.main:
        return _buildRoute(const MainScreen(), settings);

      case RouteNames.voiceChat:
        return _buildRoute(const VoiceChatScreen(), settings);

      case RouteNames.voiceSettings:
        return _buildRoute(const VoiceSettingsScreen(), settings);

      case RouteNames.conversations:
        return _buildRoute(const ConversationsScreen(), settings);

      case RouteNames.conversationDetail:
        final args = settings.arguments as Map<String, dynamic>?;
        final conversationId = args?['conversationId'] as String?;
        if (conversationId == null) {
          return _buildErrorRoute('Conversation ID is required');
        }
        return _buildRoute(
          ConversationDetailScreen(conversationId: conversationId),
          settings,
        );

      case RouteNames.conversationSearch:
        return _buildRoute(const ConversationSearchScreen(), settings);

      case RouteNames.notifications:
        return _buildRoute(const NotificationsScreen(), settings);

      case RouteNames.notificationDetail:
        final args = settings.arguments as Map<String, dynamic>?;
        final notificationId = args?['notificationId'] as String?;
        if (notificationId == null) {
          return _buildErrorRoute('Notification ID is required');
        }
        return _buildRoute(
          NotificationDetailScreen(notificationId: notificationId),
          settings,
        );

      case RouteNames.notificationSettings:
        return _buildRoute(const NotificationSettingsScreen(), settings);

      case RouteNames.settings:
        return _buildRoute(const SettingsScreen(), settings);

      case RouteNames.profile:
        return _buildRoute(const ProfileScreen(), settings);

      case RouteNames.preferences:
        return _buildRoute(const PreferencesScreen(), settings);

      case RouteNames.about:
        return _buildRoute(const AboutScreen(), settings);

      default:
        return _buildErrorRoute('Route not found: ${settings.name}');
    }
  }

  static Route<dynamic> _buildRoute(Widget page, RouteSettings settings) {
    return PageRouteBuilder<dynamic>(
      settings: settings,
      pageBuilder: (context, animation, secondaryAnimation) {
        return _buildAuthWrapper(page, settings);
      },
      transitionsBuilder: (context, animation, secondaryAnimation, child) {
        return _buildTransition(animation, child, settings);
      },
      transitionDuration: const Duration(milliseconds: 300),
      reverseTransitionDuration: const Duration(milliseconds: 300),
    );
  }

  static Widget _buildAuthWrapper(Widget page, RouteSettings settings) {
    // Routes that don't require authentication
    if (!RouteNames.requiresAuth(settings.name ?? '')) {
      return page;
    }

    // Wrap with authentication check
    return Consumer<AuthProvider>(
      builder: (context, authProvider, child) {
        if (!authProvider.isAuthenticated) {
          // Redirect to login if not authenticated
          WidgetsBinding.instance.addPostFrameCallback((_) {
            Navigator.of(context).pushNamedAndRemoveUntil(
              RouteNames.login,
              (route) => false,
            );
          });
          return const SizedBox.shrink();
        }
        return page;
      },
    );
  }

  static Widget _buildTransition(
    Animation<double> animation,
    Widget child,
    RouteSettings settings,
  ) {
    // Different transitions for different route types
    if (RouteNames.isMainRoute(settings.name ?? '')) {
      // Fade transition for main navigation
      return FadeTransition(
        opacity: animation,
        child: child,
      );
    }

    if (RouteNames.isAuthRoute(settings.name ?? '')) {
      // Slide transition for auth routes
      return SlideTransition(
        position: Tween<Offset>(
          begin: const Offset(1.0, 0.0),
          end: Offset.zero,
        ).animate(CurvedAnimation(
          parent: animation,
          curve: Curves.easeInOut,
        )),
        child: child,
      );
    }

    // Default slide transition for detail routes
    return SlideTransition(
      position: Tween<Offset>(
        begin: const Offset(1.0, 0.0),
        end: Offset.zero,
      ).animate(CurvedAnimation(
        parent: animation,
        curve: Curves.easeInOut,
      )),
      child: child,
    );
  }

  static Route<dynamic> _buildErrorRoute(String message) {
    return MaterialPageRoute<dynamic>(
      builder: (context) => Scaffold(
        appBar: AppBar(
          title: const Text('Error'),
        ),
        body: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(
                Icons.error_outline,
                size: 64,
                color: Colors.red,
              ),
              const SizedBox(height: 16),
              Text(
                'Navigation Error',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 8),
              Text(
                message,
                style: Theme.of(context).textTheme.bodyMedium,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 24),
              ElevatedButton(
                onPressed: () {
                  Navigator.of(context).pushNamedAndRemoveUntil(
                    RouteNames.main,
                    (route) => false,
                  );
                },
                child: const Text('Go Home'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  // Helper methods for navigation
  static Future<void> pushAndClearStack(
    BuildContext context,
    String routeName, {
    Object? arguments,
  }) async {
    await Navigator.of(context).pushNamedAndRemoveUntil(
      routeName,
      (route) => false,
      arguments: arguments,
    );
  }

  static Future<void> pushReplacement(
    BuildContext context,
    String routeName, {
    Object? arguments,
  }) async {
    await Navigator.of(context).pushReplacementNamed(
      routeName,
      arguments: arguments,
    );
  }

  static Future<T?> pushNamed<T>(
    BuildContext context,
    String routeName, {
    Object? arguments,
  }) async {
    return await Navigator.of(context).pushNamed<T>(
      routeName,
      arguments: arguments,
    );
  }

  static void pop<T>(BuildContext context, [T? result]) {
    Navigator.of(context).pop<T>(result);
  }

  static void popUntil(BuildContext context, String routeName) {
    Navigator.of(context).popUntil(ModalRoute.withName(routeName));
  }

  static bool canPop(BuildContext context) {
    return Navigator.of(context).canPop();
  }

  // Route helpers for specific navigation patterns
  static Future<void> navigateToConversation(
    BuildContext context,
    String conversationId,
  ) async {
    await pushNamed(
      context,
      RouteNames.conversationDetail,
      arguments: {'conversationId': conversationId},
    );
  }

  static Future<void> navigateToNotification(
    BuildContext context,
    String notificationId,
  ) async {
    await pushNamed(
      context,
      RouteNames.notificationDetail,
      arguments: {'notificationId': notificationId},
    );
  }

  static Future<void> navigateToMainTab(
    BuildContext context,
    int tabIndex,
  ) async {
    final routeName = RouteNames.getMainRouteFromIndex(tabIndex);
    await pushReplacement(context, routeName);
  }

  static Future<void> logout(BuildContext context) async {
    await pushAndClearStack(context, RouteNames.login);
  }
}