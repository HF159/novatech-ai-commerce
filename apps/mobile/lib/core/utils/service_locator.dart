import 'package:get_it/get_it.dart';
import 'package:logger/logger.dart';
import '../../data/services/api_service.dart';
import '../../data/services/websocket_service.dart';
import '../../data/services/real_audio_service.dart';
import '../../data/services/storage_service.dart';
import '../../data/services/notifications_api_service.dart';

class ServiceLocator {
  static final GetIt _getIt = GetIt.instance;
  static final Logger _logger = Logger();

  static Future<void> initialize() async {
    _logger.i('Initializing Service Locator');

    try {
      // Register core services as singletons
      _getIt.registerLazySingleton<Logger>(() => Logger());
      
      // Storage Service (initialize first as other services might depend on it)
      _getIt.registerLazySingleton<StorageService>(() => StorageService.instance);
      await _getIt<StorageService>().initialize();
      
      // API Service
      _getIt.registerLazySingleton<ApiService>(() => ApiService());
      
      // Notifications API Service
      _getIt.registerLazySingleton<NotificationsApiService>(() => NotificationsApiService());
      
      // WebSocket Service
      _getIt.registerLazySingleton<WebSocketService>(() => WebSocketService());
      
      // Audio Service (Real implementation)
      _getIt.registerLazySingleton<RealAudioService>(() => RealAudioService());
      await _getIt<RealAudioService>().initialize();

      _logger.i('Service Locator initialized successfully');
    } catch (e) {
      _logger.e('Failed to initialize Service Locator: $e');
      rethrow;
    }
  }

  // Getter methods for easy access
  static T get<T extends Object>() => _getIt<T>();
  
  static Logger get logger => _getIt<Logger>();
  static StorageService get storage => _getIt<StorageService>();
  static ApiService get api => _getIt<ApiService>();
  static NotificationsApiService get notifications => _getIt<NotificationsApiService>();
  static WebSocketService get webSocket => _getIt<WebSocketService>();
  static RealAudioService get audio => _getIt<RealAudioService>();

  // Helper methods
  static bool isRegistered<T extends Object>() => _getIt.isRegistered<T>();
  
  static Future<void> reset() async {
    _logger.i('Resetting Service Locator');
    
    // Dispose services that need cleanup
    if (isRegistered<RealAudioService>()) {
      await get<RealAudioService>().dispose();
    }
    
    if (isRegistered<WebSocketService>()) {
      await get<WebSocketService>().disconnect();
    }
    
    if (isRegistered<StorageService>()) {
      await get<StorageService>().dispose();
    }
    
    await _getIt.reset();
    _logger.i('Service Locator reset complete');
  }

  static Future<void> dispose() async {
    await reset();
  }
}