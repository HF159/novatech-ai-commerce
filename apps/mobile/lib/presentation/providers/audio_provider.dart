import 'dart:typed_data';
import 'package:flutter/foundation.dart';
// import 'package:permission_handler/permission_handler.dart';  // Temporarily disabled
import '../../data/services/real_audio_service.dart';

class AudioProvider extends ChangeNotifier {
  final RealAudioService _audioService;

  AudioProvider({
    required RealAudioService audioService,
  }) : _audioService = audioService {
    _initializeAudio();
  }

  AudioState _state = AudioState.idle;
  double _volumeLevel = 0.0;
  Duration _recordingDuration = Duration.zero;
  Duration _playbackPosition = Duration.zero;
  Duration _totalDuration = Duration.zero;
  String? _errorMessage;
  bool _isRecording = false;
  bool _isPlaying = false;
  List<double> _waveformData = [];

  // Getters
  AudioState get state => _state;
  double get volumeLevel => _volumeLevel;
  Duration get recordingDuration => _recordingDuration;
  Duration get playbackPosition => _playbackPosition;
  Duration get totalDuration => _totalDuration;
  String? get errorMessage => _errorMessage;
  bool get isRecording => _isRecording;
  bool get isPlaying => _isPlaying;
  List<double> get waveformData => List.unmodifiable(_waveformData);
  bool get hasError => _state == AudioState.error;

  Future<void> _initializeAudio() async {
    try {
      await _audioService.initialize();
      
      // Set up audio levels monitoring
      _audioService.audioLevelsStream?.listen((levels) {
        if (levels.isNotEmpty) {
          _volumeLevel = levels.first;
          _waveformData = levels;
          notifyListeners();
        }
      });

      // Set up recording duration monitoring
      _audioService.recordingDurationStream?.listen((duration) {
        _recordingDuration = duration;
        notifyListeners();
      });

      _setState(AudioState.ready);
    } catch (e) {
      _setError('Failed to initialize audio: $e');
    }
  }

  Future<void> startRecording() async {
    if (_isRecording) return;

    try {
      _setState(AudioState.recording);
      _isRecording = true;
      _clearError();
      
      await _audioService.startRecording();
      
      debugPrint('Audio recording started');
    } catch (e) {
      _isRecording = false;
      _setError('Failed to start recording: $e');
    }
  }

  Future<List<int>?> stopRecording() async {
    if (!_isRecording) return null;

    try {
      _isRecording = false;
      final audioData = await _audioService.stopRecording();
      
      _setState(AudioState.ready);
      
      debugPrint('Audio recording stopped');
      return audioData.toList();
    } catch (e) {
      _setError('Failed to stop recording: $e');
      return null;
    }
  }

  Future<void> playAudio(Uint8List audioData) async {
    if (_isPlaying) return;

    try {
      _setState(AudioState.playing);
      _isPlaying = true;
      _clearError();
      
      await _audioService.playAudio(audioData);
      
      _isPlaying = false;
      _setState(AudioState.ready);
      
      debugPrint('Audio playback completed');
    } catch (e) {
      _isPlaying = false;
      _setError('Failed to play audio: $e');
    }
  }

  Future<void> stopPlayback() async {
    if (!_isPlaying) return;

    try {
      await _audioService.stopPlayback();
      _isPlaying = false;
      _setState(AudioState.ready);
      
      debugPrint('Audio playback stopped');
    } catch (e) {
      _setError('Failed to stop playback: $e');
    }
  }

  Future<void> pausePlayback() async {
    if (!_isPlaying) return;

    try {
      await _audioService.pausePlayback();
      _setState(AudioState.paused);
      
      debugPrint('Audio playback paused');
    } catch (e) {
      _setError('Failed to pause playback: $e');
    }
  }

  Future<void> resumePlayback() async {
    if (_state != AudioState.paused) return;

    try {
      await _audioService.resumePlayback();
      _setState(AudioState.playing);
      
      debugPrint('Audio playback resumed');
    } catch (e) {
      _setError('Failed to resume playback: $e');
    }
  }

  Future<void> seekTo(Duration position) async {
    try {
      // AudioService doesn't have seekTo, this is a placeholder
      _playbackPosition = position;
      notifyListeners();
      
      debugPrint('Audio seeked to: ${position.inSeconds}s');
    } catch (e) {
      _setError('Failed to seek audio: $e');
    }
  }

  void setVolume(double volume) {
    // AudioService doesn't have setVolume, this is a placeholder
    notifyListeners();
  }

  Future<bool> checkMicrophonePermission() async {
    try {
      // Mock permission check (permission_handler temporarily disabled)
      debugPrint('Mock: Microphone permission check - returning granted');
      return true;  // Always return granted for now
    } catch (e) {
      _setError('Failed to check microphone permission: $e');
      return false;
    }
  }

  Future<bool> requestMicrophonePermission() async {
    try {
      // Mock permission request (permission_handler temporarily disabled)
      debugPrint('Mock: Microphone permission request - returning granted');
      return true;  // Always return granted for now
    } catch (e) {
      _setError('Failed to request microphone permission: $e');
      return false;
    }
  }

  void _updateWaveform(double volume) {
    _waveformData.add(volume);
    
    // Keep only the last 100 data points for waveform visualization
    if (_waveformData.length > 100) {
      _waveformData.removeAt(0);
    }
  }

  void clearWaveform() {
    _waveformData.clear();
    notifyListeners();
  }

  void _setState(AudioState newState) {
    _state = newState;
    notifyListeners();
    debugPrint('Audio state changed to: $newState');
  }

  void _setError(String error) {
    _errorMessage = error;
    _state = AudioState.error;
    _isRecording = false;
    _isPlaying = false;
    notifyListeners();
    debugPrint('Audio error: $error');
  }

  void _clearError() {
    _errorMessage = null;
  }

  void clearError() {
    if (_state == AudioState.error) {
      _clearError();
      _setState(AudioState.ready);
    }
  }

  @override
  void dispose() {
    _audioService.dispose();
    super.dispose();
  }
}

enum AudioState {
  idle,
  ready,
  recording,
  playing,
  paused,
  error,
}