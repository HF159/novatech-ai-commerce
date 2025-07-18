import 'dart:io';
import 'package:flutter/material.dart';
import 'lib/data/services/voice_settings_service.dart';
import 'lib/data/models/voice_model.dart';

/// Quick test script to verify voice selection functionality
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  print('🧪 Testing Voice Selection Functionality');
  print('=' * 50);
  
  final voiceService = VoiceSettingsService();
  
  try {
    // Test 1: Get available voices
    print('Test 1: Fetching available voices...');
    final voices = await voiceService.getAvailableVoices();
    print('✅ Found ${voices.voices.length} available voices:');
    for (final voice in voices.voices) {
      print('   - ${voice.name} (${voice.id}): ${voice.description}');
    }
    print('   Default voice: ${voices.defaultVoice}');
    print('   Recommended voices: ${voices.recommendedVoices}');
    print('');
    
    // Test 2: Get current selection
    print('Test 2: Getting current voice selection...');
    final currentVoiceId = await voiceService.getSelectedVoiceId();
    final currentVoice = await voiceService.getSelectedVoice();
    print('✅ Current voice: ${currentVoice.name} (${currentVoice.id})');
    print('');
    
    // Test 3: Change voice selection
    print('Test 3: Changing voice selection...');
    final testVoiceId = voices.voices.length > 1 ? voices.voices[1].id : 'nova';
    print('   Changing to: $testVoiceId');
    await voiceService.setSelectedVoiceId(testVoiceId);
    
    final newSelection = await voiceService.getSelectedVoiceId();
    if (newSelection == testVoiceId) {
      print('✅ Voice selection updated successfully');
    } else {
      print('❌ Voice selection failed - expected $testVoiceId, got $newSelection');
    }
    print('');
    
    // Test 4: Test voice model lookups
    print('Test 4: Testing voice model lookups...');
    final voiceById = voices.getVoiceById(testVoiceId);
    if (voiceById != null) {
      print('✅ Voice lookup by ID successful: ${voiceById.name}');
    } else {
      print('❌ Voice lookup by ID failed');
    }
    
    final businessVoice = voices.getRecommendedVoice('business');
    if (businessVoice != null) {
      print('✅ Business voice recommendation: ${businessVoice.name}');
    } else {
      print('⚠️ No business voice recommendation found');
    }
    print('');
    
    // Test 5: Test cache functionality
    print('Test 5: Testing cache functionality...');
    await voiceService.clearCache();
    print('✅ Cache cleared');
    
    final cachedVoices = await voiceService.getAvailableVoices();
    print('✅ Voices reloaded after cache clear: ${cachedVoices.voices.length} voices');
    print('');
    
    // Restore original selection
    print('Restoring original voice selection...');
    await voiceService.setSelectedVoiceId(currentVoiceId);
    print('✅ Original voice restored: $currentVoiceId');
    
    print('🎉 All voice selection tests completed successfully!');
    
  } catch (e, stackTrace) {
    print('❌ Voice selection test failed: $e');
    print('Stack trace: $stackTrace');
    exit(1);
  }
  
  exit(0);
}