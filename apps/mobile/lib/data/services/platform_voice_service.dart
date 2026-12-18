import 'dart:io';
import 'dart:typed_data';
import 'simple_voice_service.dart';
import 'real_voice_service.dart';

/// Platform-aware voice service that uses real recording on mobile
/// and simple service on desktop/web
class PlatformVoiceService {
  static PlatformVoiceService? _instance;
  late final dynamic _voiceService;

  PlatformVoiceService._internal() {
    // Use real voice service on mobile platforms, simple service on desktop
    if (Platform.isAndroid || Platform.isIOS) {
      _voiceService = RealVoiceService();
      print('📱 Mobile platform detected - using real voice recording with flutter_sound');
    } else {
      _voiceService = SimpleVoiceService();
      print('🖥️ Desktop platform detected - using simple voice service');
    }
  }

  factory PlatformVoiceService() {
    _instance ??= PlatformVoiceService._internal();
    return _instance!;
  }

  // Getters
  bool get isRecording => _voiceService.isRecording;
  bool get isPlaying => _voiceService.isPlaying;
  Map<String, dynamic>? get voiceSettings => _voiceService.voiceSettings;

  /// Initialize voice service
  Future<void> initialize() async {
    try {
      await _voiceService.initialize();
      print('✅ PlatformVoiceService initialized successfully');
    } catch (e) {
      print('❌ Failed to initialize PlatformVoiceService: $e');
      rethrow;
    }
  }

  /// Start voice recording (if supported)
  Future<void> startRecording() async {
    try {
      await _voiceService.startRecording();
    } catch (e) {
      print('❌ Voice recording failed: $e');
      rethrow;
    }
  }

  /// Stop voice recording and return audio data
  Future<Uint8List?> stopRecording() async {
    try {
      return await _voiceService.stopRecording();
    } catch (e) {
      print('❌ Stop recording failed: $e');
      rethrow;
    }
  }

  /// Cancel current recording
  Future<void> cancelRecording() async {
    try {
      await _voiceService.cancelRecording();
    } catch (e) {
      print('❌ Cancel recording failed: $e');
    }
  }

  /// Play audio from bytes
  Future<void> playAudioFromBytes(Uint8List audioData) async {
    try {
      await _voiceService.playAudioFromBytes(audioData);
    } catch (e) {
      print('❌ Play audio failed: $e');
      rethrow;
    }
  }

  /// Play audio from URL
  Future<void> playAudioFromUrl(String url) async {
    try {
      await _voiceService.playAudioFromUrl(url);
    } catch (e) {
      print('❌ Play audio from URL failed: $e');
      rethrow;
    }
  }

  /// Stop current audio playback
  Future<void> stopPlayback() async {
    try {
      await _voiceService.stopPlayback();
    } catch (e) {
      print('❌ Stop playback failed: $e');
    }
  }

  /// Test voice synthesis
  Future<Uint8List> testVoiceSynthesis({
    required String text,
    String? voice,
  }) async {
    try {
      return await _voiceService.testVoiceSynthesis(text: text, voice: voice);
    } catch (e) {
      print('❌ Voice synthesis failed: $e');
      rethrow;
    }
  }

  /// Update voice settings
  Future<void> updateVoiceSettings({
    String? preferredVoice,
    double? speechSpeed,
    bool? autoPlayResponses,
    int? voiceInputTimeout,
    bool? backgroundNoiseReduction,
    String? responseLanguage,
    bool? voiceActivationEnabled,
  }) async {
    try {
      await _voiceService.updateVoiceSettings(
        preferredVoice: preferredVoice,
        speechSpeed: speechSpeed,
        autoPlayResponses: autoPlayResponses,
        voiceInputTimeout: voiceInputTimeout,
        backgroundNoiseReduction: backgroundNoiseReduction,
        responseLanguage: responseLanguage,
        voiceActivationEnabled: voiceActivationEnabled,
      );
    } catch (e) {
      print('❌ Update voice settings failed: $e');
      rethrow;
    }
  }

  /// Get available voices
  Future<Map<String, dynamic>> getAvailableVoices() async {
    try {
      return await _voiceService.getAvailableVoices();
    } catch (e) {
      print('❌ Get available voices failed: $e');
      rethrow;
    }
  }

  /// Check voice service health
  Future<bool> checkHealth() async {
    try {
      return await _voiceService.checkHealth();
    } catch (e) {
      print('❌ Voice health check failed: $e');
      return false;
    }
  }

  /// Voice-to-voice conversation flow
  Future<Map<String, dynamic>> voiceToVoiceConversation({
    required dynamic audioData,
    String queryType = 'analytics',
    bool autoPlayResponse = true,
  }) async {
    try {
      return await _voiceService.voiceToVoiceConversation(
        audioData: audioData,
        queryType: queryType,
        autoPlayResponse: autoPlayResponse,
      );
    } catch (e) {
      print('❌ Voice-to-voice conversation failed: $e');
      rethrow;
    }
  }

  /// Audio-to-text chat conversation (for chat mode)
  Future<Map<String, dynamic>> audioToTextConversation({
    required dynamic audioData,
    String queryType = 'analytics',
  }) async {
    try {
      return await _voiceService.audioToTextConversation(
        audioData: audioData,
        queryType: queryType,
      );
    } catch (e) {
      print('❌ Audio-to-text conversation failed: $e');
      rethrow;
    }
  }

  /// Dispose of resources
  Future<void> dispose() async {
    try {
      await _voiceService.dispose();
      print('✅ PlatformVoiceService disposed');
    } catch (e) {
      print('❌ Dispose failed: $e');
    }
  }

  /// Check if platform supports real voice recording
  bool get supportsRealRecording {
    final isMobile = Platform.isAndroid || Platform.isIOS;
    print('🔍 Platform check: isMobile=$isMobile, real recording=${isMobile ? 'enabled' : 'disabled'}');
    return isMobile; // True for mobile platforms with flutter_sound
  }

  /// Get platform-specific information
  String get platformInfo {
    if (Platform.isAndroid) return 'Android (Real Voice Recording)';
    if (Platform.isIOS) return 'iOS (Real Voice Recording)';
    if (Platform.isWindows) return 'Windows (Simple Voice Service)';
    if (Platform.isLinux) return 'Linux (Simple Voice Service)';
    if (Platform.isMacOS) return 'macOS (Simple Voice Service)';
    return 'Unknown Platform (Simple Voice Service)';
  }
}