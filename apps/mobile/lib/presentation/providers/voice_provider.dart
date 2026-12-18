import 'dart:typed_data';
import 'package:flutter/foundation.dart';
// import 'package:permission_handler/permission_handler.dart';  // Temporarily disabled
import '../../data/services/real_audio_service.dart';
import '../../data/services/api_service.dart';
import '../../data/services/websocket_service.dart';
import '../../data/models/conversation_model_simple.dart';

class VoiceProvider extends ChangeNotifier {
  final RealAudioService _audioService;
  final ApiService _apiService;
  final WebSocketService _webSocketService;

  VoiceProvider({
    required RealAudioService audioService,
    required ApiService apiService,
    required WebSocketService webSocketService,
  })  : _audioService = audioService,
        _apiService = apiService,
        _webSocketService = webSocketService {
    _initializeVoiceService();
  }

  VoiceState _state = VoiceState.idle;
  String? _currentConversationId;
  String? _lastTranscription;
  String? _lastResponse;
  String? _errorMessage;
  bool _isContinuousMode = false;
  double _volumeLevel = 0.0;
  Duration _recordingDuration = Duration.zero;

  // Getters
  VoiceState get state => _state;
  String? get currentConversationId => _currentConversationId;
  String? get lastTranscription => _lastTranscription;
  String? get lastResponse => _lastResponse;
  String? get errorMessage => _errorMessage;
  bool get isContinuousMode => _isContinuousMode;
  double get volumeLevel => _volumeLevel;
  Duration get recordingDuration => _recordingDuration;
  bool get isListening => _state == VoiceState.listening;
  bool get isProcessing => _state == VoiceState.processing;
  bool get isSpeaking => _state == VoiceState.speaking;
  bool get hasError => _state == VoiceState.error;
  bool get canRecord => _state == VoiceState.idle || _state == VoiceState.error;
  bool get isRecording => _state == VoiceState.listening;
  bool get isPlaying => _state == VoiceState.speaking;

  Future<void> _initializeVoiceService() async {
    try {
      // Audio service is already initialized in service locator
      // Just set up recording duration monitoring
      _audioService.recordingDurationStream?.listen((duration) {
        _recordingDuration = duration;
        notifyListeners();
      });

    } catch (e) {
      _setError('Failed to initialize voice service: $e');
    }
  }

  Future<void> startListening() async {
    if (!canRecord) return;

    try {
      _setState(VoiceState.listening);
      _clearError();
      _isContinuousMode = false;

      await _audioService.startRecording();
      
      debugPrint('Voice recording started');
    } catch (e) {
      _setError('Failed to start recording: $e');
    }
  }

  Future<void> startContinuousListening() async {
    if (!canRecord) return;

    try {
      _setState(VoiceState.listening);
      _clearError();
      _isContinuousMode = true;

      await _audioService.startRecording();
      
      debugPrint('Continuous voice recording started');
    } catch (e) {
      _setError('Failed to start continuous recording: $e');
    }
  }

  Future<void> stopListening() async {
    if (_state != VoiceState.listening) return;

    try {
      _setState(VoiceState.processing);

      final audioData = await _audioService.stopRecording();
      if (audioData.isEmpty) {
        _setError('No audio recorded');
        return;
      }

      // Log recording details for debugging
      debugPrint('Audio recorded: ${audioData.length} bytes, Duration: $_recordingDuration');

      // Process the audio
      await _processAudioData(audioData);
      
    } catch (e) {
      _setError('Failed to stop recording: $e');
    }
  }

  Future<void> _processAudioData(Uint8List audioData) async {
    try {
      // Convert to transcription
      _lastTranscription = await _apiService.transcribeAudio(audioData);
      
      if (_lastTranscription == null || _lastTranscription!.trim().isEmpty) {
        _setError('Could not understand audio. Please try again.');
        return;
      }

      debugPrint('Transcription: $_lastTranscription');

      // Send to AI service for processing
      await _sendVoiceMessage(_lastTranscription!);
      
    } catch (e) {
      _setError('Failed to process audio: $e');
    }
  }

  Future<void> _sendVoiceMessage(String message) async {
    try {
      // Create or get conversation ID
      if (_currentConversationId == null) {
        _currentConversationId = _generateConversationId();
      }

      // Send message to AI service
      final response = await _apiService.sendTextMessage(
        conversationId: _currentConversationId!,
        message: message,
      );

      _lastResponse = response['response'] as String?;
      
      if (_lastResponse != null && _lastResponse!.isNotEmpty) {
        // Convert response to speech and play
        await _speakResponse(_lastResponse!);
      } else {
        _setState(VoiceState.idle);
      }

    } catch (e) {
      _setError('Failed to send voice message: $e');
    }
  }

  Future<void> _speakResponse(String text) async {
    try {
      _setState(VoiceState.speaking);

      // Synthesize speech
      final audioData = await _apiService.synthesizeAudio(text);
      
      // Play the audio
      await _audioService.playAudio(audioData);
      
      // Return to idle or continue listening if in continuous mode
      if (_isContinuousMode) {
        await startListening();
      } else {
        _setState(VoiceState.idle);
      }

    } catch (e) {
      _setError('Failed to speak response: $e');
    }
  }

  Future<void> stopSpeaking() async {
    if (_state != VoiceState.speaking) return;

    try {
      await _audioService.stopPlayback();
      
      if (_isContinuousMode) {
        await startListening();
      } else {
        _setState(VoiceState.idle);
      }
    } catch (e) {
      _setError('Failed to stop speaking: $e');
    }
  }

  Future<void> cancelVoiceInteraction() async {
    try {
      if (_state == VoiceState.listening) {
        await _audioService.stopRecording();
      } else if (_state == VoiceState.speaking) {
        await _audioService.stopPlayback();
      }

      _isContinuousMode = false;
      _setState(VoiceState.idle);
      
    } catch (e) {
      _setError('Failed to cancel voice interaction: $e');
    }
  }

  void setConversationId(String conversationId) {
    _currentConversationId = conversationId;
    notifyListeners();
  }

  void clearConversation() {
    _currentConversationId = null;
    _lastTranscription = null;
    _lastResponse = null;
    notifyListeners();
  }

  void toggleContinuousMode() {
    _isContinuousMode = !_isContinuousMode;
    notifyListeners();
  }

  Future<void> retryLastAction() async {
    if (_state == VoiceState.error) {
      _setState(VoiceState.idle);
      _clearError();
    }
  }

  void _setState(VoiceState newState) {
    _state = newState;
    notifyListeners();
    debugPrint('Voice state changed to: $newState');
  }

  void _setError(String error) {
    _errorMessage = error;
    _state = VoiceState.error;
    _isContinuousMode = false;
    notifyListeners();
    debugPrint('Voice error: $error');
  }

  void _clearError() {
    _errorMessage = null;
  }

  String _generateConversationId() {
    return 'voice_${DateTime.now().millisecondsSinceEpoch}';
  }

  // Voice settings
  Future<void> updateVoiceSettings({
    String? voice,
    double? speed,
    double? pitch,
  }) async {
    // TODO: Implement voice settings when API supports it
    notifyListeners();
  }

  // Permission handling - Mock implementation
  Future<bool> checkMicrophonePermission() async {
    try {
      // Mock permission check - always return true for testing
      return true;
    } catch (e) {
      return false;
    }
  }

  Future<bool> requestMicrophonePermission() async {
    try {
      // Mock permission request - always return true for testing
      return true;
    } catch (e) {
      return false;
    }
  }

  // Additional methods for chat session integration
  Future<void> startRecording() async {
    await startListening();
  }

  Future<Uint8List?> stopRecording() async {
    if (_state != VoiceState.listening) return null;

    try {
      _setState(VoiceState.processing);
      final audioData = await _audioService.stopRecording();
      _setState(VoiceState.idle);
      return audioData;
    } catch (e) {
      _setError('Failed to stop recording: $e');
      return null;
    }
  }

  Future<void> playAudioFromUrl(String audioUrl) async {
    try {
      _setState(VoiceState.speaking);
      // TODO: Implement URL audio playing when API service supports it
      // For now, just simulate the speaking state
      await Future.delayed(const Duration(seconds: 2));
      _setState(VoiceState.idle);
    } catch (e) {
      _setError('Failed to play audio from URL: $e');
    }
  }

  @override
  void dispose() {
    _audioService.dispose();
    super.dispose();
  }
}

enum VoiceState {
  idle,
  listening,
  processing,
  speaking,
  error,
}

/// Voice interaction session data
class VoiceSession {
  final String id;
  final DateTime startTime;
  final DateTime? endTime;
  final List<VoiceInteraction> interactions;
  final Duration totalDuration;

  VoiceSession({
    required this.id,
    required this.startTime,
    this.endTime,
    this.interactions = const [],
    this.totalDuration = Duration.zero,
  });

  bool get isActive => endTime == null;
  int get interactionCount => interactions.length;
}

/// Individual voice interaction within a session
class VoiceInteraction {
  final String id;
  final DateTime timestamp;
  final String? transcription;
  final String? response;
  final Duration recordingDuration;
  final bool hasError;
  final String? errorMessage;

  VoiceInteraction({
    required this.id,
    required this.timestamp,
    this.transcription,
    this.response,
    this.recordingDuration = Duration.zero,
    this.hasError = false,
    this.errorMessage,
  });

  bool get isSuccessful => !hasError && transcription != null && response != null;
}