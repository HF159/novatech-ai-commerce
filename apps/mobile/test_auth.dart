// Simple test script to verify authentication setup
// Run with: dart test_auth.dart

import 'dart:convert';
import 'dart:io';

void main() async {
  print('🔐 Testing Authentication Setup...\n');
  
  // Test endpoints
  final laravelBaseUrl = 'http://localhost:8000';
  final fastApiBaseUrl = 'http://localhost:8002';
  
  // Test Laravel backend
  await testLaravelEndpoints(laravelBaseUrl);
  
  // Test FastAPI service
  await testFastApiEndpoints(fastApiBaseUrl);
  
  print('\n✅ Authentication setup test complete!');
}

Future<void> testLaravelEndpoints(String baseUrl) async {
  print('🔍 Testing Laravel Backend ($baseUrl)...');
  
  try {
    final client = HttpClient();
    
    // Test health check (if available)
    try {
      final healthRequest = await client.getUrl(Uri.parse('$baseUrl/api/health'));
      final healthResponse = await healthRequest.close();
      print('  ✅ Laravel health check: ${healthResponse.statusCode}');
    } catch (e) {
      print('  ⚠️  Laravel health check not available');
    }
    
    // Test login endpoint (expect 422 for missing credentials)
    try {
      final loginRequest = await client.postUrl(Uri.parse('$baseUrl/api/auth/login'));
      loginRequest.headers.set('Content-Type', 'application/json');
      loginRequest.write(jsonEncode({'email': '', 'password': ''}));
      final loginResponse = await loginRequest.close();
      print('  ✅ Laravel login endpoint: ${loginResponse.statusCode}');
    } catch (e) {
      print('  ❌ Laravel login endpoint error: $e');
    }
    
    // Test register endpoint (expect 422 for missing data)  
    try {
      final registerRequest = await client.postUrl(Uri.parse('$baseUrl/api/auth/register'));
      registerRequest.headers.set('Content-Type', 'application/json');
      registerRequest.write(jsonEncode({'name': '', 'email': '', 'password': ''}));
      final registerResponse = await registerRequest.close();
      print('  ✅ Laravel register endpoint: ${registerResponse.statusCode}');
    } catch (e) {
      print('  ❌ Laravel register endpoint error: $e');
    }
    
    client.close();
  } catch (e) {
    print('  ❌ Laravel backend not reachable: $e');
    print('  💡 Make sure Laravel is running on port 8000');
  }
}

Future<void> testFastApiEndpoints(String baseUrl) async {
  print('\n🔍 Testing FastAPI Service ($baseUrl)...');
  
  try {
    final client = HttpClient();
    
    // Test health check
    try {
      final healthRequest = await client.getUrl(Uri.parse('$baseUrl/health'));
      final healthResponse = await healthRequest.close();
      print('  ✅ FastAPI health check: ${healthResponse.statusCode}');
    } catch (e) {
      print('  ❌ FastAPI health endpoint error: $e');
    }
    
    // Test docs endpoint
    try {
      final docsRequest = await client.getUrl(Uri.parse('$baseUrl/docs'));
      final docsResponse = await docsRequest.close();
      print('  ✅ FastAPI docs endpoint: ${docsResponse.statusCode}');
    } catch (e) {
      print('  ⚠️  FastAPI docs not available');
    }
    
    client.close();
  } catch (e) {
    print('  ❌ FastAPI service not reachable: $e');
    print('  💡 Make sure FastAPI is running on port 8002');
  }
}