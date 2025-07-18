import 'dart:io';
import 'dart:typed_data';
import 'modern_voice_service.dart';
import 'simple_voice_service.dart';

/// Modern platform-aware voice service with press-to-record functionality
class ModernPlatformVoiceService {
  static ModernPlatformVoiceService? _instance;
  late final dynamic _voiceService;

  ModernPlatformVoiceService._internal() {
    // Use modern voice service on mobile platforms, simple service on desktop
    if (Platform.isAndroid || Platform.isIOS) {
      _voiceService = ModernVoiceService();
      print('📱 Mobile platform detected - using MODERN voice recording with record package');
    } else {
      _voiceService = SimpleVoiceService();
      print('🖥️ Desktop platform detected - using simple voice service');
    }
  }

  factory ModernPlatformVoiceService() {
    _instance ??= ModernPlatformVoiceService._internal();
    return _instance!;
  }

  // Getters
  bool get isRecording => _voiceService.isRecording;
  Duration? get recordingDuration => _voiceService.recordingDuration ?? Duration.zero;
  bool get supportsRealRecording => Platform.isAndroid || Platform.isIOS;

  /// Initialize voice service
  Future<void> initialize() async {
    try {
      await _voiceService.initialize();
      print('✅ Modern PlatformVoiceService initialized successfully');
    } catch (e) {
      print('❌ Failed to initialize Modern PlatformVoiceService: $e');
      rethrow;
    }
  }

  /// Start recording (press to start)
  Future<void> startRecording() async {
    try {
      await _voiceService.startRecording();
      print('🎤 Modern recording started - press again to stop');
    } catch (e) {
      print('❌ Modern recording start failed: $e');
      rethrow;
    }
  }

  /// Stop recording and return audio data (press to stop)
  Future<Uint8List?> stopRecording() async {
    try {
      if (supportsRealRecording) {
        return await _voiceService.stopRecording();
      } else {
        // For desktop, return null (simulation mode)
        return null;
      }
    } catch (e) {
      print('❌ Modern recording stop failed: $e');
      rethrow;
    }
  }

  /// Cancel current recording
  Future<void> cancelRecording() async {
    try {
      await _voiceService.cancelRecording();
      print('❌ Modern recording cancelled');
    } catch (e) {
      print('❌ Modern recording cancel failed: $e');
    }
  }

  /// Voice-to-voice conversation with modern validation
  Future<Map<String, dynamic>> voiceToVoiceConversation({
    required dynamic audioData,
    String queryType = 'analytics',
    bool autoPlayResponse = true,
  }) async {
    try {
      if (supportsRealRecording && audioData is Uint8List && audioData.isNotEmpty) {
        return await _voiceService.voiceToVoiceConversation(
          audioData: audioData,
          queryType: queryType,
          autoPlayResponse: autoPlayResponse,
        );
      } else {
        // Fallback for desktop or invalid audio
        return _simulateVoiceResponse();
      }
    } catch (e) {
      print('❌ Modern voice-to-voice conversation failed: $e');
      rethrow;
    }
  }

  /// Audio-to-text conversation with modern validation
  Future<Map<String, dynamic>> audioToTextConversation({
    required dynamic audioData,
    String queryType = 'analytics',
  }) async {
    try {
      if (supportsRealRecording && audioData is Uint8List && audioData.isNotEmpty) {
        return await _voiceService.audioToTextConversation(
          audioData: audioData,
          queryType: queryType,
        );
      } else {
        // Fallback for desktop or invalid audio
        return _simulateTextResponse();
      }
    } catch (e) {
      print('❌ Modern audio-to-text conversation failed: $e');
      rethrow;
    }
  }

  /// Check if recording is supported
  Future<bool> isRecordingSupported() async {
    try {
      if (supportsRealRecording) {
        return await _voiceService.isRecordingSupported();
      }
      return false;
    } catch (e) {
      print('❌ Failed to check recording support: $e');
      return false;
    }
  }

  /// Simulate voice response for desktop/fallback
  Map<String, dynamic> _simulateVoiceResponse() {
    return {
      'success': true,
      'transcribed_text': 'Voice message received (desktop simulation)',
      'response': 'I received your voice message. Voice processing is available on mobile devices.',
      'has_audio_response': false,
      'voice_enabled': false,
      'is_simulation': true,
    };
  }

  /// Simulate text response for desktop/fallback
  Map<String, dynamic> _simulateTextResponse() {
    return {
      'success': true,
      'transcribed_text': 'Audio message received (desktop simulation)',
      'response_text': 'I received your audio message. Voice processing is available on mobile devices.',
      'is_simulation': true,
    };
  }

  /// Dispose of resources
  Future<void> dispose() async {
    try {
      await _voiceService.dispose();
      print('✅ Modern PlatformVoiceService disposed');
    } catch (e) {
      print('❌ Failed to dispose Modern PlatformVoiceService: $e');
    }
  }
}