import 'dart:typed_data';
import 'package:audioplayers/audioplayers.dart';
import 'package:logger/logger.dart';
import 'real_api_service.dart';

class SimpleVoiceService {
  static final SimpleVoiceService _instance = SimpleVoiceService._internal();
  factory SimpleVoiceService() => _instance;
  SimpleVoiceService._internal();

  final AudioPlayer _player = AudioPlayer();
  final RealApiService _apiService = RealApiService();
  final Logger _logger = Logger();

  bool _isPlaying = false;
  Map<String, dynamic>? _voiceSettings;

  // Getters
  bool get isPlaying => _isPlaying;
  bool get isRecording => false; // Always false since we don't have recording yet
  Map<String, dynamic>? get voiceSettings => _voiceSettings;

  /// Initialize voice service and load settings
  Future<void> initialize() async {
    try {
      // Load voice settings from API
      await loadVoiceSettings();
      
      _logger.i('Simple voice service initialized successfully');
    } catch (e) {
      _logger.e('Failed to initialize simple voice service: $e');
      rethrow;
    }
  }

  /// Load voice settings from the API
  Future<void> loadVoiceSettings() async {
    try {
      _voiceSettings = await _apiService.getVoiceSettings();
      _logger.i('Loaded voice settings: ${_voiceSettings?['preferred_voice']}');
    } catch (e) {
      _logger.w('Failed to load voice settings: $e');
      // Use default settings
      _voiceSettings = {
        'preferred_voice': 'alloy',
        'speech_speed': 1.0,
        'auto_play_responses': true,
        'voice_input_timeout': 5,
        'background_noise_reduction': true,
        'response_language': 'en',
      };
    }
  }

  /// Start voice recording (simulated)
  Future<void> startRecording() async {
    _logger.i('Starting voice recording simulation...');
    // Don't throw exception, just simulate starting
  }

  /// Stop voice recording (simulated)
  Future<Uint8List?> stopRecording() async {
    _logger.i('Stopping voice recording simulation...');
    // Return empty data to indicate recording completed
    return Uint8List(0);
  }

  /// Cancel current recording (simulated)
  Future<void> cancelRecording() async {
    _logger.i('Cancelling voice recording simulation...');
    // Don't throw exception, just simulate cancelling
  }

  /// Play audio from bytes (AI response)
  Future<void> playAudioFromBytes(Uint8List audioData) async {
    if (_isPlaying) {
      await stopPlayback();
    }

    try {
      _isPlaying = true;
      
      // For now, just log that we would play audio
      // In a real implementation, we'd save to temp file and play
      _logger.i('Would play audio response (${audioData.length} bytes)');
      
      // Simulate playback time
      await Future.delayed(const Duration(seconds: 3));
      
      _isPlaying = false;
      _logger.i('Audio playback completed (simulated)');
    } catch (e) {
      _isPlaying = false;
      _logger.e('Failed to play audio: $e');
      rethrow;
    }
  }

  /// Play audio from URL
  Future<void> playAudioFromUrl(String url) async {
    if (_isPlaying) {
      await stopPlayback();
    }

    try {
      _isPlaying = true;
      
      await _player.play(UrlSource(url));
      
      // Listen for completion
      _player.onPlayerComplete.listen((_) {
        _isPlaying = false;
      });
      
      _logger.i('Started playing audio from URL: $url');
    } catch (e) {
      _isPlaying = false;
      _logger.e('Failed to play audio from URL: $e');
      rethrow;
    }
  }

  /// Stop current audio playback
  Future<void> stopPlayback() async {
    if (!_isPlaying) return;

    try {
      await _player.stop();
      _isPlaying = false;
      _logger.i('Stopped audio playback');
    } catch (e) {
      _logger.e('Failed to stop playback: $e');
    }
  }

  /// Test voice synthesis
  Future<Uint8List> testVoiceSynthesis({
    required String text,
    String? voice,
  }) async {
    try {
      final voiceToUse = voice ?? _voiceSettings?['preferred_voice'] ?? 'alloy';
      
      final audioData = await _apiService.testVoiceSynthesis(
        text: text,
        voice: voiceToUse,
      );
      
      _logger.i('Generated voice synthesis for: ${text.substring(0, text.length > 50 ? 50 : text.length)}...');
      return audioData;
    } catch (e) {
      _logger.e('Failed to generate voice synthesis: $e');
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
      final updatedSettings = await _apiService.updateVoiceSettings(
        preferredVoice: preferredVoice ?? _voiceSettings?['preferred_voice'] ?? 'alloy',
        speechSpeed: speechSpeed ?? _voiceSettings?['speech_speed'] ?? 1.0,
        autoPlayResponses: autoPlayResponses ?? _voiceSettings?['auto_play_responses'] ?? true,
        voiceInputTimeout: voiceInputTimeout ?? _voiceSettings?['voice_input_timeout'] ?? 5,
        backgroundNoiseReduction: backgroundNoiseReduction ?? _voiceSettings?['background_noise_reduction'] ?? true,
        responseLanguage: responseLanguage ?? _voiceSettings?['response_language'] ?? 'en',
        voiceActivationEnabled: voiceActivationEnabled ?? _voiceSettings?['voice_activation_enabled'] ?? false,
      );
      
      _voiceSettings = updatedSettings;
      _logger.i('Updated voice settings');
    } catch (e) {
      _logger.e('Failed to update voice settings: $e');
      rethrow;
    }
  }

  /// Get available voices
  Future<Map<String, dynamic>> getAvailableVoices() async {
    try {
      return await _apiService.getAvailableVoices();
    } catch (e) {
      _logger.e('Failed to get available voices: $e');
      rethrow;
    }
  }

  /// Check voice service health
  Future<bool> checkHealth() async {
    try {
      return await _apiService.checkVoiceHealth();
    } catch (e) {
      _logger.e('Voice health check failed: $e');
      return false;
    }
  }

  /// Simple voice-to-voice conversation flow (text only for now)
  Future<Map<String, dynamic>> voiceToVoiceConversation({
    required dynamic audioData,
    String queryType = 'analytics',
    bool autoPlayResponse = true,
  }) async {
    try {
      _logger.i('Processing voice input (simulated) with real FastAPI...');
      
      // Send a voice message indication to the real FastAPI
      final response = await _apiService.sendTextQuery(
        query: "I just spoke a voice message asking about my business analytics. Please respond as if you heard my voice asking about sales, inventory, or business performance.",
        queryType: queryType,
      );
      
      // Add voice indicators to the response
      final enhancedResponse = Map<String, dynamic>.from(response);
      enhancedResponse['transcription'] = 'Voice message received (simulated)';
      enhancedResponse['has_audio_response'] = false;
      enhancedResponse['voice_enabled'] = true;
      enhancedResponse['is_voice_simulation'] = true;
      
      _logger.i('Voice conversation completed (using text API with voice simulation)');
      return enhancedResponse;
    } catch (e) {
      _logger.e('Voice conversation simulation failed: $e');
      rethrow;
    }
  }

  /// Audio-to-text chat conversation (for chat mode - returns text only)
  Future<Map<String, dynamic>> audioToTextConversation({
    required dynamic audioData,
    String queryType = 'analytics',
  }) async {
    try {
      _logger.i('Processing audio-to-text (simulated) with real FastAPI...');
      
      // Send an audio message indication to the real FastAPI for text response
      final response = await _apiService.sendTextQuery(
        query: "I just sent an audio message asking about my business. Please respond with text only.",
        queryType: queryType,
      );
      
      // Format response to match audio-to-text structure
      final enhancedResponse = Map<String, dynamic>.from(response);
      enhancedResponse['transcribed_text'] = 'Audio message received (simulated)';
      enhancedResponse['response_text'] = response['response'] ?? 'I received your audio message and here\'s my response.';
      enhancedResponse['is_simulation'] = true;
      enhancedResponse['query_analysis'] = {
        'query_type': 'AnalyticsQueryType.GENERAL',
        'confidence': 0.8,
        'parameters': {
          'time_frame': null,
          'metrics': [],
          'date_range': {'start': null, 'end': null},
          'confidence': 0.8
        }
      };
      enhancedResponse['transcription_details'] = {
        'confidence': 0.8,
        'language': 'english',
        'duration': 2.0
      };
      
      _logger.i('Audio-to-text conversation completed (simulated)');
      return enhancedResponse;
    } catch (e) {
      _logger.e('Audio-to-text conversation simulation failed: $e');
      rethrow;
    }
  }

  /// Dispose of resources
  Future<void> dispose() async {
    await stopPlayback();
    await _player.dispose();
    _logger.i('Simple voice service disposed');
  }
}