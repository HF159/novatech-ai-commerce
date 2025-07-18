import 'dart:io';
import 'package:dio/dio.dart';

void main() async {
  print('🌐 Network Connectivity Test');
  print('=' * 50);
  
  // Test different IP addresses to find the correct one
  final testIPs = [
    'localhost',
    '127.0.0.1',
    '192.168.111.252',  // Detected from WSL
    '192.168.1.1',      // Common router IP
    '10.0.0.1',         // Alternative router IP
    '172.16.0.1',       // Docker/VM range
  ];
  
  print('🔍 Testing FastAPI connectivity on port 8002...\n');
  
  for (final ip in testIPs) {
    await testFastAPIConnection(ip);
  }
  
  print('\n🔍 Testing Laravel connectivity on port 8000...\n');
  
  for (final ip in testIPs) {
    await testLaravelConnection(ip);
  }
  
  print('\n📋 Next Steps:');
  print('1. Find the IP that works and update api_endpoints.dart');
  print('2. Make sure your servers are running:');
  print('   - Laravel: php artisan serve --host=0.0.0.0 --port=8000');
  print('   - FastAPI: uvicorn app.main:app --host 0.0.0.0 --port 8002');
  print('3. Check firewall settings allow connections on these ports');
}

Future<void> testFastAPIConnection(String ip) async {
  final testURL = 'http://$ip:8002/health';
  
  try {
    final dio = Dio();
    dio.options.connectTimeout = const Duration(seconds: 3);
    dio.options.receiveTimeout = const Duration(seconds: 3);
    
    print('Testing $testURL...');
    
    final stopwatch = Stopwatch()..start();
    final response = await dio.get(testURL);
    stopwatch.stop();
    
    if (response.statusCode == 200) {
      print('✅ FastAPI at $ip:8002 - SUCCESS (${stopwatch.elapsedMilliseconds}ms)');
      print('   Response: ${response.data}');
    } else {
      print('⚠️ FastAPI at $ip:8002 - Status: ${response.statusCode}');
    }
    
  } catch (e) {
    if (e is DioException) {
      switch (e.type) {
        case DioExceptionType.connectionTimeout:
        case DioExceptionType.connectionError:
          print('❌ FastAPI at $ip:8002 - Connection failed');
          break;
        case DioExceptionType.receiveTimeout:
          print('⏱️ FastAPI at $ip:8002 - Server timeout');
          break;
        default:
          print('❌ FastAPI at $ip:8002 - ${e.type}');
      }
    } else {
      print('❌ FastAPI at $ip:8002 - $e');
    }
  }
}

Future<void> testLaravelConnection(String ip) async {
  final testURL = 'http://$ip:8000';
  
  try {
    final dio = Dio();
    dio.options.connectTimeout = const Duration(seconds: 3);
    dio.options.receiveTimeout = const Duration(seconds: 3);
    
    print('Testing $testURL...');
    
    final stopwatch = Stopwatch()..start();
    final response = await dio.get(testURL);
    stopwatch.stop();
    
    if (response.statusCode == 200) {
      print('✅ Laravel at $ip:8000 - SUCCESS (${stopwatch.elapsedMilliseconds}ms)');
    } else {
      print('⚠️ Laravel at $ip:8000 - Status: ${response.statusCode}');
    }
    
  } catch (e) {
    if (e is DioException) {
      switch (e.type) {
        case DioExceptionType.connectionTimeout:
        case DioExceptionType.connectionError:
          print('❌ Laravel at $ip:8000 - Connection failed');
          break;
        case DioExceptionType.receiveTimeout:
          print('⏱️ Laravel at $ip:8000 - Server timeout');
          break;
        default:
          print('❌ Laravel at $ip:8000 - ${e.type}');
      }
    } else {
      print('❌ Laravel at $ip:8000 - $e');
    }
  }
}