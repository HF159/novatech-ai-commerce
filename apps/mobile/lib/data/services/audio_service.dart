import 'dart:async';
import 'dart:math' as dart_math;
import 'dart:typed_data';
import 'dart:io';
import 'package:logger/logger.dart';
// import 'package:record/record.dart';  // Temporarily disabled
import 'package:audioplayers/audioplayers.dart';
// import 'package:permission_handler/permission_handler.dart';  // Temporarily disabled
import 'package:path_provider/path_provider.dart';
import '../../core/constants/app_constants.dart';

/// AudioService implementation with audioplayers (record temporarily disabled)
class AudioService {
  final Logger _logger = Logger();
  
  // Audio recording (mock implementation)
  // late final AudioRecorder _audioRecorder;  // Temporarily disabled
  late final AudioPlayer _audioPlayer;
  
  StreamController<List<double>>? _audioLevelsController;
  StreamController<Duration>? _recordingDurationController;
  Timer? _recordingTimer;
  Timer? _audioLevelTimer;
  
  bool _isRecording = false;
  bool _isPlaying = false;
  Duration _recordingDuration = Duration.zero;
  String? _currentRecordingPath;

  // Streams
  Stream<List<double>>? get audioLevelsStream => _audioLevelsController?.stream;
  Stream<Duration>? get recordingDurationStream => _recordingDurationController?.stream;
  
  // Getters
  bool get isRecording => _isRecording;
  bool get isPlaying => _isPlaying;
  Duration get recordingDuration => _recordingDuration;

  Future<void> initialize() async {
    _logger.i('Initializing Audio Service');
    
    try {
      // Initialize audio components (recording disabled temporarily)
      // _audioRecorder = AudioRecorder();
      _audioPlayer = AudioPlayer();
      
      // Initialize stream controllers
      _audioLevelsController = StreamController<List<double>>.broadcast();
      _recordingDurationController = StreamController<Duration>.broadcast();
      
      // Check and request permissions (skip on Linux for now)
      if (!Platform.isLinux) {
        await _requestPermissions();
      } else {
        _logger.w('Audio recording not fully supported on Linux platform');
      }
      
      _logger.i('Audio Service initialized successfully');
    } catch (e) {
      _logger.e('Failed to initialize Audio Service: $e');
      // Don't rethrow on Linux - allow app to continue without audio
      if (!Platform.isLinux) {
        rethrow;
      }
    }
  }

  Future<void> _requestPermissions() async {
    // Mock permission request (permission_handler temporarily disabled)
    _logger.i('Mock: Permission requests - microphone and storage permissions granted');
    // Since recording is disabled, we don't need actual permissions
  }

  Future<void> startRecording() async {
    if (_isRecording) {
      _logger.w('Recording already in progress');
      return;
    }

    try {
      // Mock recording implementation (record package temporarily disabled)
      _logger.w('Audio recording is temporarily disabled due to platform compatibility issues');
      
      // Get temporary directory for mock recording
      final tempDir = await getTemporaryDirectory();
      _currentRecordingPath = '${tempDir.path}/recording_${DateTime.now().millisecondsSinceEpoch}.wav';
      
      _isRecording = true;
      _recordingDuration = Duration.zero;
      
      // Start timers
      _startRecordingTimer();
      _startAudioLevelMonitoring();
      
      _logger.i('Recording started: $_currentRecordingPath');
    } catch (e) {
      _isRecording = false;
      _logger.e('Failed to start recording: $e');
      throw AudioException('Failed to start recording: $e');
    }
  }

  Future<Uint8List> stopRecording() async {
    if (!_isRecording) {
      throw AudioException('No recording in progress');
    }

    try {
      _isRecording = false;
      
      // Stop timers
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();
      
      // Mock stop recording (record package temporarily disabled)
      _logger.i('Mock: Stopping recording and creating mock audio file');
      
      if (_currentRecordingPath == null) {
        throw AudioException('Recording failed - no recording path');
      }
      
      // Create a mock audio file for testing
      final audioFile = File(_currentRecordingPath!);
      await audioFile.writeAsBytes([]);  // Empty file as placeholder
      
      if (!await audioFile.exists()) {
        throw AudioException('Recording file not found');
      }
      
      final audioData = await audioFile.readAsBytes();
      
      _logger.i('Recording stopped. Duration: $_recordingDuration, Size: ${audioData.length} bytes');
      
      // Clean up temporary file
      try {
        await audioFile.delete();
      } catch (e) {
        _logger.w('Failed to delete temporary recording file: $e');
      }
      
      return audioData;
    } catch (e) {
      _isRecording = false;
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();
      _logger.e('Failed to stop recording: $e');
      rethrow;
    }
  }

  Future<void> cancelRecording() async {
    if (!_isRecording) return;

    try {
      _isRecording = false;
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();
      
      // Mock stop recording (record package temporarily disabled)
      _logger.i('Mock: Stopping audio recording');
      
      // Clean up temporary file if it exists
      if (_currentRecordingPath != null) {
        try {
          final audioFile = File(_currentRecordingPath!);
          if (await audioFile.exists()) {
            await audioFile.delete();
          }
        } catch (e) {
          _logger.w('Failed to delete cancelled recording file: $e');
        }
        _currentRecordingPath = null;
      }
      
      _logger.i('Recording cancelled');
    } catch (e) {
      _logger.e('Failed to cancel recording: $e');
    }
  }

  Future<void> playAudio(Uint8List audioData) async {
    if (_isPlaying) {
      await stopPlayback();
    }

    try {
      _isPlaying = true;
      
      // Create temporary file for playback
      final tempDir = await getTemporaryDirectory();
      final tempPath = '${tempDir.path}/playback_${DateTime.now().millisecondsSinceEpoch}.wav';
      final tempFile = File(tempPath);
      
      // Write audio data to temporary file
      await tempFile.writeAsBytes(audioData);
      
      _logger.i('Playing audio: ${audioData.length} bytes');
      
      // Play the audio file
      await _audioPlayer.play(DeviceFileSource(tempPath));
      
      // Wait for playback to complete
      await _audioPlayer.onPlayerComplete.first;
      
      _isPlaying = false;
      _logger.d('Audio playback completed');
      
      // Clean up temporary file
      try {
        await tempFile.delete();
      } catch (e) {
        _logger.w('Failed to delete temporary playback file: $e');
      }
      
    } catch (e) {
      _isPlaying = false;
      _logger.e('Failed to play audio: $e');
      throw AudioException('Failed to play audio: $e');
    }
  }

  Future<void> pausePlayback() async {
    try {
      await _audioPlayer.pause();
      _logger.d('Audio playback paused');
    } catch (e) {
      _logger.e('Failed to pause playback: $e');
    }
  }

  Future<void> resumePlayback() async {
    try {
      await _audioPlayer.resume();
      _logger.d('Audio playback resumed');
    } catch (e) {
      _logger.e('Failed to resume playback: $e');
    }
  }

  Future<void> stopPlayback() async {
    try {
      await _audioPlayer.stop();
      _isPlaying = false;
      _logger.d('Audio playback stopped');
    } catch (e) {
      _logger.e('Failed to stop playback: $e');
    }
  }

  void _startRecordingTimer() {
    _recordingTimer = Timer.periodic(
      const Duration(milliseconds: 100),
      (timer) {
        if (!_isRecording) {
          timer.cancel();
          return;
        }
        
        _recordingDuration = _recordingDuration + const Duration(milliseconds: 100);
        _recordingDurationController?.add(_recordingDuration);
        
        // Auto-stop if max duration reached
        if (_recordingDuration.inSeconds >= AppConstants.maxRecordingDurationSeconds) {
          _logger.w('Max recording duration reached, auto-stopping');
          stopRecording();
        }
      },
    );
  }

  void _startAudioLevelMonitoring() {
    _audioLevelTimer = Timer.periodic(
      AppConstants.voiceStatusUpdateInterval,
      (timer) async {
        if (!_isRecording) {
          timer.cancel();
          return;
        }
        
        // Generate fake audio levels for visualization
        final levels = _generateFakeAudioLevels();
        _audioLevelsController?.add(levels);
      },
    );
  }

  List<double> _generateFakeAudioLevels() {
    // Generate fake audio levels for visualization
    const barCount = 20;
    final levels = <double>[];
    final now = DateTime.now().millisecondsSinceEpoch;
    
    for (int i = 0; i < barCount; i++) {
      final offset = i * 0.2;
      final wave = (now / 200.0 + offset) % (2 * 3.14159);
      final level = (0.3 + 0.4 * (1 + dart_math.sin(wave)) / 2).clamp(0.0, 1.0);
      levels.add(level);
    }
    
    return levels;
  }

  List<double> getCurrentAudioLevels() {
    // Return current audio levels for external use
    if (!_isRecording) return List.filled(20, 0.0);
    
    // For real audio levels, we would need to implement amplitude monitoring
    // For now, return simulated levels as the record package doesn't provide real-time amplitude
    return _generateFakeAudioLevels();
  }

  Future<void> dispose() async {
    _logger.i('Disposing Audio Service');
    
    // Cancel recording if in progress
    if (_isRecording) {
      await cancelRecording();
    }
    
    // Stop playback if in progress
    if (_isPlaying) {
      await stopPlayback();
    }
    
    // Cancel timers
    _recordingTimer?.cancel();
    _audioLevelTimer?.cancel();
    
    // Dispose audio player
    await _audioPlayer.dispose();
    
    // Close stream controllers
    await _audioLevelsController?.close();
    await _recordingDurationController?.close();
    
    _logger.i('Audio Service disposed');
  }
}

class AudioException implements Exception {
  final String message;
  AudioException(this.message);

  @override
  String toString() => 'AudioException: $message';
}