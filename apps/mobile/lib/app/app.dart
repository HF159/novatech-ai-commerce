import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../presentation/providers/auth_provider.dart';
import '../presentation/providers/conversation_provider.dart';
import '../presentation/providers/notification_provider.dart';
import '../presentation/providers/audio_provider.dart';
import '../presentation/providers/voice_provider.dart';
import '../presentation/providers/chat_provider.dart';
import '../presentation/providers/theme_provider.dart';
import '../presentation/providers/settings_provider.dart';
import 'theme/nova_theme.dart';
import 'router/app_router.dart';
import 'router/route_names.dart';
import '../core/utils/service_locator.dart';

class NovaApp extends StatelessWidget {
  const NovaApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        // Authentication Provider
        ChangeNotifierProvider<AuthProvider>(
          create: (context) => AuthProvider(
            apiService: ServiceLocator.api,
            storageService: ServiceLocator.storage,
          ),
        ),
        
        // Conversation Provider
        ChangeNotifierProvider<ConversationProvider>(
          create: (context) => ConversationProvider(
            webSocketService: ServiceLocator.webSocket,
            audioService: ServiceLocator.audio,
            apiService: ServiceLocator.api,
          ),
        ),
        
        // Notification Provider
        ChangeNotifierProvider<NotificationProvider>(
          create: (context) => NotificationProvider(
            apiService: ServiceLocator.notifications,
          ),
        ),
        
        // Audio Provider
        ChangeNotifierProvider<AudioProvider>(
          create: (context) => AudioProvider(
            audioService: ServiceLocator.audio,
          ),
        ),
        
        // Voice Provider
        ChangeNotifierProvider<VoiceProvider>(
          create: (context) => VoiceProvider(
            audioService: ServiceLocator.audio,
            apiService: ServiceLocator.api,
            webSocketService: ServiceLocator.webSocket,
          ),
        ),
        
        // Chat Provider
        ChangeNotifierProvider<ChatProvider>(
          create: (context) => ChatProvider(
            ServiceLocator.api,
          ),
        ),
        
        // Settings Provider
        ChangeNotifierProvider<SettingsProvider>(
          create: (context) => SettingsProvider(
            storageService: ServiceLocator.storage,
          ),
        ),
        
        // Theme Provider
        ChangeNotifierProvider<ThemeProvider>(
          create: (context) => ThemeProvider(),
        ),
      ],
      child: Consumer<ThemeProvider>(
        builder: (context, themeProvider, child) {
          return MaterialApp(
            title: 'Nova TECH Business AI',
            debugShowCheckedModeBanner: false,
            
            // Theme configuration
            theme: NovaTheme.darkTheme,
            darkTheme: NovaTheme.darkTheme,
            themeMode: ThemeMode.dark, // Always use dark theme for Nova TECH
            
            // Navigation configuration
            initialRoute: RouteNames.splash,
            onGenerateRoute: AppRouter.generateRoute,
            
            // Global navigation key for programmatic navigation
            navigatorKey: GlobalNavigationService.navigatorKey,
            
            // Error handling
            builder: (context, child) {
              return MediaQuery(
                data: MediaQuery.of(context).copyWith(
                  // Ensure text scaling doesn't break the UI
                  textScaleFactor: MediaQuery.of(context).textScaleFactor.clamp(0.8, 1.2),
                ),
                child: child ?? const SizedBox.shrink(),
              );
            },
            
            // Localization (future expansion)
            supportedLocales: const [
              Locale('en', 'US'),
              // Add more locales as needed
            ],
            
            // Performance optimizations
            showPerformanceOverlay: false,
            checkerboardRasterCacheImages: false,
            checkerboardOffscreenLayers: false,
          );
        },
      ),
    );
  }
}

class GlobalNavigationService {
  static final GlobalKey<NavigatorState> navigatorKey = GlobalKey<NavigatorState>();
  
  static NavigatorState? get navigator => navigatorKey.currentState;
  
  static BuildContext? get context => navigatorKey.currentContext;
  
  static Future<T?> pushNamed<T>(String routeName, {Object? arguments}) {
    return navigator?.pushNamed<T>(routeName, arguments: arguments) ?? 
           Future.value(null);
  }
  
  static Future<T?> pushReplacementNamed<T>(String routeName, {Object? arguments}) {
    return navigator?.pushReplacementNamed(routeName, arguments: arguments) ?? 
           Future.value(null);
  }
  
  static Future<T?> pushNamedAndRemoveUntil<T>(
    String routeName,
    bool Function(Route<dynamic>) predicate, {
    Object? arguments,
  }) {
    return navigator?.pushNamedAndRemoveUntil<T>(routeName, predicate, arguments: arguments) ?? 
           Future.value(null);
  }
  
  static void pop<T>([T? result]) {
    navigator?.pop<T>(result);
  }
  
  static void popUntil(bool Function(Route<dynamic>) predicate) {
    navigator?.popUntil(predicate);
  }
  
  static bool canPop() {
    return navigator?.canPop() ?? false;
  }
}