import 'package:flutter/foundation.dart';
import 'package:logger/logger.dart';
import '../../data/services/real_voice_service.dart';
import '../../utils/audio_validation_exception.dart';

/// Provider for managing audio playback across the app
class AudioPlayerProvider with ChangeNotifier {
  static final AudioPlayerProvider _instance = AudioPlayerProvider._internal();
  factory AudioPlayerProvider() => _instance;
  AudioPlayerProvider._internal();

  final Logger _logger = Logger();
  final RealVoiceService _voiceService = RealVoiceService();

  bool _isInitialized = false;
  bool _isPlaying = false;
  bool _isPaused = false;
  double _volume = 1.0;
  String? _currentAudioSource;
  String? _errorMessage;
  Duration? _currentPosition;
  Duration? _totalDuration;

  // Getters
  bool get isInitialized => _isInitialized;
  bool get isPlaying => _isPlaying;
  bool get isPaused => _isPaused;
  double get volume => _volume;
  String? get currentAudioSource => _currentAudioSource;
  String? get errorMessage => _errorMessage;
  Duration? get currentPosition => _currentPosition;
  Duration? get totalDuration => _totalDuration;

  /// Initialize the audio player
  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      _logger.i('🔧 Initializing Audio Player Provider...');
      await _voiceService.initialize();
      _isInitialized = true;
      _errorMessage = null;
      _logger.i('✅ Audio Player Provider initialized successfully');
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Failed to initialize audio player: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
      rethrow;
    }
  }

  /// Play audio from bytes (AI response)
  Future<void> playAudioFromBytes(
    Uint8List audioData, {
    String? source,
  }) async {
    try {
      _logger.i('🎵 Playing audio from bytes...');
      
      if (!_isInitialized) {
        await initialize();
      }

      _isPlaying = true;
      _isPaused = false;
      _currentAudioSource = source ?? 'AI Response';
      _errorMessage = null;
      notifyListeners();

      await _voiceService.playAudioFromBytes(audioData);
      
      _logger.i('✅ Audio playback started successfully');
    } catch (e) {
      _isPlaying = false;
      _isPaused = false;
      _errorMessage = 'Failed to play audio: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
      rethrow;
    }
  }

  /// Play audio from URL
  Future<void> playAudioFromUrl(String url) async {
    try {
      _logger.i('🌐 Playing audio from URL: $url');
      
      if (!_isInitialized) {
        await initialize();
      }

      _isPlaying = true;
      _isPaused = false;
      _currentAudioSource = url;
      _errorMessage = null;
      notifyListeners();

      await _voiceService.playAudioFromUrl(url);
      
      _logger.i('✅ URL audio playback started successfully');
    } catch (e) {
      _isPlaying = false;
      _isPaused = false;
      _errorMessage = 'Failed to play audio from URL: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
      rethrow;
    }
  }

  /// Stop audio playback
  Future<void> stopPlayback() async {
    try {
      _logger.i('🛑 Stopping audio playback...');
      
      await _voiceService.stopPlayback();
      
      _isPlaying = false;
      _isPaused = false;
      _currentAudioSource = null;
      _currentPosition = null;
      _totalDuration = null;
      _errorMessage = null;
      
      _logger.i('✅ Audio playback stopped successfully');
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Failed to stop playback: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
    }
  }

  /// Pause audio playback
  Future<void> pausePlayback() async {
    try {
      _logger.i('⏸️ Pausing audio playback...');
      
      await _voiceService.pausePlayback();
      
      _isPaused = true;
      _errorMessage = null;
      
      _logger.i('✅ Audio playback paused successfully');
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Failed to pause playback: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
    }
  }

  /// Resume audio playback
  Future<void> resumePlayback() async {
    try {
      _logger.i('▶️ Resuming audio playback...');
      
      await _voiceService.resumePlayback();
      
      _isPaused = false;
      _errorMessage = null;
      
      _logger.i('✅ Audio playback resumed successfully');
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Failed to resume playback: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
    }
  }

  /// Set playback volume (0.0 to 1.0)
  Future<void> setVolume(double volume) async {
    try {
      final clampedVolume = volume.clamp(0.0, 1.0);
      await _voiceService.setPlaybackVolume(clampedVolume);
      
      _volume = clampedVolume;
      _errorMessage = null;
      
      _logger.i('🔊 Volume set to: $clampedVolume');
      notifyListeners();
    } catch (e) {
      _errorMessage = 'Failed to set volume: $e';
      _logger.e('❌ $_errorMessage');
      notifyListeners();
    }
  }

  /// Get current playback position
  Future<void> updatePlaybackPosition() async {
    try {
      final position = await _voiceService.getPlaybackPosition();
      _currentPosition = position;
      notifyListeners();
    } catch (e) {
      _logger.w('⚠️ Failed to get playback position: $e');
    }
  }

  /// Clear error message
  void clearError() {
    _errorMessage = null;
    notifyListeners();
  }

  /// Handle audio validation errors with user-friendly messages
  void handleAudioValidationError(AudioValidationException error) {
    _errorMessage = error.userMessage;
    _isPlaying = false;
    _isPaused = false;
    
    _logger.e('🚨 Audio Validation Error: ${error.userMessage}');
    _logger.e('🔧 Technical Details: ${error.technicalDetails}');
    _logger.e('💡 Suggestions: ${error.suggestions.join(', ')}');
    
    notifyListeners();
  }

  /// Dispose of resources
  Future<void> dispose() async {
    await stopPlayback();
    await _voiceService.dispose();
    _isInitialized = false;
    super.dispose();
  }
}