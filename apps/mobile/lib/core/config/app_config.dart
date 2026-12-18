/// Central configuration file for all app settings
/// This is the single source of truth for all configurable values
class AppConfig {
  // ======================
  // SERVER CONFIGURATION
  // ======================
  
  /// FastAPI Server Port - CHANGE ONLY HERE
  static const int fastApiPort = 3001;
  
  /// Laravel Server Port
  static const int laravelPort = 8000;
  
  /// Auto-detect development environment host IP
  static String get _hostIP {
    // Try to detect if running on mobile device/emulator
    const envHost = String.fromEnvironment('API_HOST');
    if (envHost.isNotEmpty) return envHost;
    
    // Default to computer's IP for mobile development
    // Change this to your computer's actual IP address if needed
    return '192.168.83.124';
  }
  
  // ======================
  // BASE URLS - AUTO GENERATED FROM PORT CONFIG
  // ======================
  
  /// FastAPI Base URL - automatically uses the configured port
  static String get fastApiBaseUrl => String.fromEnvironment(
    'FASTAPI_API_URL',
    defaultValue: 'http://$_hostIP:$fastApiPort',
  );
  
  /// Laravel Base URL - automatically uses the configured port  
  static String get laravelBaseUrl => String.fromEnvironment(
    'LARAVEL_API_URL',
    defaultValue: 'http://$_hostIP:$laravelPort',
  );
  
  /// WebSocket Base URL - automatically uses the FastAPI port
  static String get webSocketBaseUrl => String.fromEnvironment(
    'WEBSOCKET_URL',
    defaultValue: 'ws://$_hostIP:$fastApiPort',
  );
  
  // ======================
  // LEGACY COMPATIBILITY
  // ======================
  
  /// Legacy support - now points to the centralized config
  static String get defaultApiBaseUrl => fastApiBaseUrl;
  static String get defaultWebSocketUrl => webSocketBaseUrl;
  
  // ======================
  // DEVELOPMENT HELPERS
  // ======================
  
  /// Get all configured URLs for debugging
  static Map<String, dynamic> get debugUrls => {
    'fastApiPort': fastApiPort,
    'laravelPort': laravelPort,
    'hostIP': _hostIP,
    'fastApiBaseUrl': fastApiBaseUrl,
    'laravelBaseUrl': laravelBaseUrl,
    'webSocketBaseUrl': webSocketBaseUrl,
  };
  
  /// Print current configuration to debug console
  static void printConfig() {
    print('🔧 App Configuration:');
    print('  FastAPI Port: $fastApiPort');
    print('  Laravel Port: $laravelPort');
    print('  Host IP: $_hostIP');
    print('  FastAPI URL: $fastApiBaseUrl');
    print('  Laravel URL: $laravelBaseUrl');
    print('  WebSocket URL: $webSocketBaseUrl');
  }
  
  // ======================
  // ENVIRONMENT DETECTION
  // ======================
  
  static bool get isProduction => const bool.fromEnvironment('dart.vm.product');
  static bool get isDevelopment => !isProduction;
  
  /// Get appropriate URLs based on environment
  static String get productionFastApiUrl => 'https://your-production-api.com';
  static String get productionLaravelUrl => 'https://your-production-backend.com';
  
  /// Get the appropriate URL for current environment
  static String get effectiveFastApiUrl => isProduction ? productionFastApiUrl : fastApiBaseUrl;
  static String get effectiveLaravelUrl => isProduction ? productionLaravelUrl : laravelBaseUrl;
}