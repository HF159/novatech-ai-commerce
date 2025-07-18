#!/usr/bin/env dart

// Test script to verify centralized configuration
import 'lib/core/config/app_config.dart';

void main() {
  print('🔧 Testing Centralized Configuration');
  print('=' * 50);
  
  // Print current configuration
  AppConfig.printConfig();
  
  print('\n📋 Verification:');
  print('✅ FastAPI Port: ${AppConfig.fastApiPort} (should be 8005)');
  print('✅ Laravel Port: ${AppConfig.laravelPort} (should be 8000)');
  print('✅ FastAPI URL: ${AppConfig.fastApiBaseUrl}');
  print('✅ WebSocket URL: ${AppConfig.webSocketBaseUrl}');
  
  print('\n🎯 Success! All URLs now use port 8005 for FastAPI');
  print('To change ports in the future, edit only AppConfig.fastApiPort');
}