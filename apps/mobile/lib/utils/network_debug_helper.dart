import 'dart:io';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import '../core/constants/api_endpoints.dart';

/// Helper for debugging network connectivity issues
class NetworkDebugHelper {
  static final Logger _logger = Logger();

  /// Test all API endpoints connectivity
  static Future<void> testAllEndpoints() async {
    _logger.i('🌐 Starting Network Connectivity Test');
    _logger.i('=' * 50);
    
    // Test Laravel backend
    await _testEndpoint('Laravel Backend', ApiEndpoints.laravelBaseUrl);
    
    // Test FastAPI AI service
    await _testEndpoint('FastAPI AI Service', ApiEndpoints.fastApiBaseUrl);
    
    // Test specific health endpoints
    await _testEndpoint('FastAPI Health', ApiEndpoints.health);
    await _testEndpoint('Available Voices', ApiEndpoints.availableVoices);
    
    _logger.i('=' * 50);
    _logger.i('🏁 Network Connectivity Test Complete');
  }

  /// Test a specific endpoint
  static Future<bool> testEndpoint(String name, String url) async {
    return await _testEndpoint(name, url);
  }

  static Future<bool> _testEndpoint(String name, String url) async {
    try {
      _logger.i('🔍 Testing $name...');
      _logger.i('   URL: $url');
      
      final dio = Dio();
      dio.options.connectTimeout = const Duration(seconds: 5);
      dio.options.receiveTimeout = const Duration(seconds: 5);
      
      final stopwatch = Stopwatch()..start();
      final response = await dio.get(url);
      stopwatch.stop();
      
      final statusCode = response.statusCode ?? 0;
      final responseTime = stopwatch.elapsedMilliseconds;
      
      if (statusCode >= 200 && statusCode < 300) {
        _logger.i('✅ $name: SUCCESS ($statusCode) - ${responseTime}ms');
        _logger.d('   Response headers: ${response.headers.map}');
        return true;
      } else {
        _logger.w('⚠️ $name: Unexpected status ($statusCode)');
        return false;
      }
      
    } catch (e) {
      _logger.e('❌ $name: FAILED');
      
      if (e is DioException) {
        switch (e.type) {
          case DioExceptionType.connectionTimeout:
            _logger.e('   Error: Connection timeout - Server not reachable');
            break;
          case DioExceptionType.receiveTimeout:
            _logger.e('   Error: Receive timeout - Server too slow');
            break;
          case DioExceptionType.connectionError:
            _logger.e('   Error: Connection failed - Check IP address and port');
            _logger.e('   Details: ${e.message}');
            break;
          case DioExceptionType.badResponse:
            _logger.e('   Error: Bad response (${e.response?.statusCode})');
            break;
          default:
            _logger.e('   Error: ${e.type} - ${e.message}');
        }
      } else {
        _logger.e('   Error: $e');
      }
      
      return false;
    }
  }

  /// Test network connectivity with detailed diagnostics
  static Future<void> runDiagnostics() async {
    _logger.i('🔧 Running Network Diagnostics');
    _logger.i('=' * 50);
    
    // 1. Check basic connectivity
    await _checkBasicConnectivity();
    
    // 2. Check DNS resolution
    await _checkDNSResolution();
    
    // 3. Test specific ports
    await _testPortConnectivity();
    
    // 4. Test API endpoints
    await testAllEndpoints();
    
    _logger.i('=' * 50);
    _logger.i('📋 Diagnostic Summary:');
    _logger.i('   - If all tests fail: Check if servers are running');
    _logger.i('   - If connection errors: Verify IP address and firewall');
    _logger.i('   - If timeout errors: Server may be slow or overloaded');
    _logger.i('   - For mobile: Ensure using computer IP, not localhost');
  }

  static Future<void> _checkBasicConnectivity() async {
    _logger.i('🔍 Checking basic internet connectivity...');
    
    try {
      final result = await InternetAddress.lookup('google.com');
      if (result.isNotEmpty && result[0].rawAddress.isNotEmpty) {
        _logger.i('✅ Internet connectivity: OK');
      } else {
        _logger.w('⚠️ Internet connectivity: Limited');
      }
    } catch (e) {
      _logger.e('❌ Internet connectivity: FAILED - $e');
    }
  }

  static Future<void> _checkDNSResolution() async {
    _logger.i('🔍 Checking DNS resolution...');
    
    final testHosts = [
      'localhost',
      '127.0.0.1',
      '192.168.111.252', // Your computer's IP
    ];
    
    for (final host in testHosts) {
      try {
        final result = await InternetAddress.lookup(host);
        if (result.isNotEmpty) {
          _logger.i('✅ DNS $host: ${result[0].address}');
        } else {
          _logger.w('⚠️ DNS $host: No address found');
        }
      } catch (e) {
        _logger.e('❌ DNS $host: FAILED - $e');
      }
    }
  }

  static Future<void> _testPortConnectivity() async {
    _logger.i('🔍 Testing port connectivity...');
    
    final testPorts = [
      {'host': '192.168.111.252', 'port': 8000, 'service': 'Laravel'},
      {'host': '192.168.111.252', 'port': 8005, 'service': 'FastAPI'},
    ];
    
    for (final test in testPorts) {
      final host = test['host'] as String;
      final port = test['port'] as int;
      final service = test['service'] as String;
      
      try {
        final socket = await Socket.connect(host, port, timeout: const Duration(seconds: 3));
        await socket.close();
        _logger.i('✅ Port $host:$port ($service): OPEN');
      } catch (e) {
        _logger.e('❌ Port $host:$port ($service): CLOSED - $e');
      }
    }
  }

  /// Get current network configuration info
  static Future<Map<String, dynamic>> getNetworkInfo() async {
    final info = <String, dynamic>{};
    
    try {
      // Get current endpoints
      info['laravel_url'] = ApiEndpoints.laravelBaseUrl;
      info['fastapi_url'] = ApiEndpoints.fastApiBaseUrl;
      info['websocket_url'] = ApiEndpoints.webSocketBase;
      
      // Get network interfaces
      final interfaces = await NetworkInterface.list();
      info['network_interfaces'] = interfaces.map((interface) => {
        'name': interface.name,
        'addresses': interface.addresses.map((addr) => addr.address).toList(),
      }).toList();
      
      // Test basic connectivity
      try {
        await InternetAddress.lookup('google.com');
        info['internet_connectivity'] = true;
      } catch (e) {
        info['internet_connectivity'] = false;
      }
      
    } catch (e) {
      info['error'] = e.toString();
    }
    
    return info;
  }

  /// Quick connectivity test for a single endpoint
  static Future<bool> quickTest(String url) async {
    try {
      final dio = Dio();
      dio.options.connectTimeout = const Duration(seconds: 3);
      dio.options.receiveTimeout = const Duration(seconds: 3);
      
      final response = await dio.get(url);
      return (response.statusCode ?? 0) >= 200 && (response.statusCode ?? 0) < 300;
    } catch (e) {
      return false;
    }
  }

  /// Log current network configuration
  static void logNetworkConfig() {
    _logger.i('🌐 Current Network Configuration:');
    _logger.i('   Laravel Backend: ${ApiEndpoints.laravelBaseUrl}');
    _logger.i('   FastAPI Service: ${ApiEndpoints.fastApiBaseUrl}');
    _logger.i('   WebSocket Base:  ${ApiEndpoints.webSocketBase}');
    _logger.i('   Health Check:    ${ApiEndpoints.health}');
    _logger.i('   Voice Endpoint:  ${ApiEndpoints.availableVoices}');
  }
}