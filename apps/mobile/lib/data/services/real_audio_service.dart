import 'dart:async';
import 'dart:io';
import 'dart:math' as math;
import 'dart:typed_data';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:path_provider/path_provider.dart';
import 'package:logger/logger.dart';

class RealAudioService {
  static final RealAudioService _instance = RealAudioService._internal();
  factory RealAudioService() => _instance;
  RealAudioService._internal();

  final Logger _logger = Logger();
  FlutterSoundRecorder? _recorder;
  FlutterSoundPlayer? _player;
  
  bool _isInitialized = false;
  bool _isRecording = false;
  bool _isPlaying = false;
  String? _currentRecordingPath;
  
  // Stream controllers for real-time feedback
  StreamController<Duration>? _recordingDurationController;
  StreamController<List<double>>? _audioLevelsController;
  Timer? _recordingTimer;
  Timer? _audioLevelTimer;
  Duration _recordingDuration = Duration.zero;

  // Getters
  bool get isInitialized => _isInitialized;
  bool get isRecording => _isRecording;
  bool get isPlaying => _isPlaying;
  Duration get recordingDuration => _recordingDuration;
  Stream<Duration>? get recordingDurationStream => _recordingDurationController?.stream;
  Stream<List<double>>? get audioLevelsStream => _audioLevelsController?.stream;

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      _logger.i('🔧 Initializing Real Audio Service');

      // Check and request permissions first
      await _requestPermissions();

      // Initialize recorder and player
      _recorder = FlutterSoundRecorder();
      _player = FlutterSoundPlayer();

      _logger.i('📱 Opening audio recorder...');
      await _recorder!.openRecorder();
      
      _logger.i('🔊 Opening audio player...');
      await _player!.openPlayer();

      // Verify recorder is ready - just check if recorder is not null since openRecorder() succeeded
      // Note: FlutterSoundRecorder doesn't have isOk property in this version

      // Initialize stream controllers
      _recordingDurationController = StreamController<Duration>.broadcast();
      _audioLevelsController = StreamController<List<double>>.broadcast();

      _isInitialized = true;
      _logger.i('✅ Real Audio Service initialized successfully');
      
      // Run a quick audio system test
      await _testAudioSystem();
    } catch (e) {
      _logger.e('❌ Failed to initialize Real Audio Service: $e');
      throw AudioException('Failed to initialize audio service: $e');
    }
  }

  /// Test basic audio system functionality
  Future<void> _testAudioSystem() async {
    try {
      _logger.i('🧪 Testing audio system...');
      
      // Check if microphone permission is actually working
      final micStatus = await Permission.microphone.status;
      _logger.i('🎤 Microphone permission status: $micStatus');
      
      // Check if we can access recording capabilities
      if (_recorder != null) {
        _logger.i('✅ Audio recorder is initialized');
      } else {
        _logger.e('❌ Audio recorder is not initialized');
      }
      
    } catch (e) {
      _logger.w('⚠️ Audio system test encountered issues: $e');
    }
  }

  Future<void> _requestPermissions() async {
    try {
      // Check current microphone permission status
      final currentMicStatus = await Permission.microphone.status;
      _logger.i('Current microphone permission status: $currentMicStatus');
      
      // Request microphone permission
      final micStatus = await Permission.microphone.request();
      _logger.i('Microphone permission request result: $micStatus');
      
      if (micStatus != PermissionStatus.granted) {
        // Try to open app settings if permission is permanently denied
        if (micStatus == PermissionStatus.permanentlyDenied) {
          _logger.e('Microphone permission permanently denied. User needs to enable it in app settings.');
          await openAppSettings();
        }
        throw AudioException('Microphone permission denied: $micStatus');
      }

      // Request storage permission for older Android versions
      if (Platform.isAndroid) {
        final storageStatus = await Permission.storage.request();
        if (storageStatus != PermissionStatus.granted) {
          _logger.w('Storage permission denied, but continuing...');
        }
      }

      _logger.i('Audio permissions granted successfully');
    } catch (e) {
      _logger.e('Failed to get audio permissions: $e');
      throw AudioException('Failed to get audio permissions: $e');
    }
  }

  Future<void> startRecording() async {
    if (!_isInitialized) {
      _logger.e('Audio service not initialized, attempting to initialize...');
      await initialize();
    }

    if (_isRecording) {
      _logger.w('Recording already in progress');
      return;
    }

    try {
      // Double-check permissions before recording
      final micStatus = await Permission.microphone.status;
      if (micStatus != PermissionStatus.granted) {
        _logger.e('Microphone permission not granted: $micStatus');
        await _requestPermissions();
      }

      // Ensure recorder is ready
      if (_recorder == null) {
        _logger.e('Recorder is null, reinitializing...');
        await initialize();
      }

      // Get temporary directory for recording
      final tempDir = await getTemporaryDirectory();
      _currentRecordingPath = '${tempDir.path}/recording_${DateTime.now().millisecondsSinceEpoch}.wav';

      _logger.i('🎤 Starting recording to: $_currentRecordingPath');

      // Start recording with WAV format for better quality
      await _recorder!.startRecorder(
        toFile: _currentRecordingPath,
        codec: Codec.pcm16WAV,
        sampleRate: 16000, // Good quality for speech recognition
        numChannels: 1,    // Mono recording
      );

      // Wait a moment to ensure recording actually started
      await Future.delayed(const Duration(milliseconds: 200));
      
      // Note: flutter_sound doesn't provide reliable isRecording() method in all versions
      // We'll verify recording by checking if the startRecorder call succeeded
      // and rely on our internal state tracking
      _logger.i('✅ Recording start command completed successfully');

      _isRecording = true;
      _recordingDuration = Duration.zero;
      _startRecordingTimer();
      _startAudioLevelMonitoring();

      _logger.i('✅ Recording started successfully: $_currentRecordingPath');
    } catch (e) {
      _isRecording = false;
      _logger.e('❌ Failed to start recording: $e');
      throw AudioException('Failed to start recording: $e');
    }
  }

  Future<Uint8List> stopRecording() async {
    if (!_isRecording) {
      throw AudioException('No recording in progress');
    }

    try {
      _logger.i('🛑 Stopping recording...');
      
      // Stop recording
      await _recorder!.stopRecorder();
      _isRecording = false;
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();

      if (_currentRecordingPath == null) {
        throw AudioException('Recording path is null');
      }

      // Wait longer for file to be written completely and ensure flush
      await Future.delayed(const Duration(milliseconds: 500));
      
      // Force file system sync
      try {
        await Process.run('sync', []);
      } catch (e) {
        // Ignore sync errors on non-Unix systems
      }

      // Check if file exists and has content
      final recordingFile = File(_currentRecordingPath!);
      if (!await recordingFile.exists()) {
        throw AudioException('Recording file not found');
      }

      final fileSize = await recordingFile.length();
      _logger.i('📁 Recording file size: $fileSize bytes');
      
      if (fileSize == 0) {
        throw AudioException('Recording file is empty');
      }

      // Read the audio data
      final audioData = await recordingFile.readAsBytes();
      
      _logger.i('🎵 Recording stopped. Duration: $_recordingDuration, Size: ${audioData.length} bytes');

      // Debug: Validate WAV file structure and content
      if (audioData.length >= 44) {
        final header = audioData.take(44).toList();
        _logger.d('WAV Header (first 44 bytes): ${header.map((b) => b.toRadixString(16).padLeft(2, '0')).join(' ')}');
        
        // Check WAV header magic
        final riffMagic = String.fromCharCodes(header.take(4));
        final waveMagic = String.fromCharCodes(header.skip(8).take(4));
        if (riffMagic != 'RIFF' || waveMagic != 'WAVE') {
          _logger.e('Invalid WAV file format detected: RIFF=$riffMagic, WAVE=$waveMagic');
          throw AudioException('Invalid audio file format generated');
        }
        
        if (audioData.length > 44) {
          final audioDataSample = audioData.skip(44).take(20).toList();
          _logger.d('Audio data sample (bytes 44-64): ${audioDataSample.map((b) => b.toRadixString(16).padLeft(2, '0')).join(' ')}');
          
          // Check if audio content is not all zeros/silence
          final hasRealAudio = audioData.skip(44).any((byte) => byte != 0 && byte != 128); // 128 is silence in 8-bit PCM
          if (!hasRealAudio) {
            _logger.w('Audio data appears to be silence - this might indicate recording issues');
          } else {
            _logger.i('✅ Audio data contains non-silence content');
          }
        }
      }

      // Clean up the temporary file
      try {
        await recordingFile.delete();
      } catch (e) {
        _logger.w('Failed to delete temporary recording file: $e');
      }

      // Validate minimum recording duration
      if (_recordingDuration.inMilliseconds < 1000) {
        throw AudioException('Recording too short (${_recordingDuration.inMilliseconds}ms). Please record for at least 1 second.');
      }
      
      // More lenient file size check - WAV header is 44 bytes, so anything bigger should have some audio
      if (audioData.length <= 44) {
        throw AudioException('Recording file too small (${audioData.length} bytes). This appears to be just a WAV header with no audio data. Please ensure microphone permissions are granted and try recording again.');
      }

      // Additional validation for audio file size and content
      if (audioData.length < 2000) {
        _logger.w('⚠️ Warning: Very small audio file (${audioData.length} bytes). This might cause issues with speech recognition.');
      }
      
      // Calculate expected minimum size based on recording duration and format
      // 16kHz, 16-bit, mono = 32,000 bytes per second + 44 byte header
      final expectedMinSize = ((_recordingDuration.inMilliseconds / 1000.0) * 32000).round() + 44;
      if (audioData.length < expectedMinSize * 0.5) { // Allow 50% tolerance
        _logger.w('⚠️ Audio file smaller than expected. Got ${audioData.length} bytes, expected ~$expectedMinSize bytes');
      }

      return audioData;
    } catch (e) {
      _isRecording = false;
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();
      _logger.e('❌ Failed to stop recording: $e');
      rethrow;
    }
  }

  Future<void> cancelRecording() async {
    if (!_isRecording) return;

    try {
      await _recorder!.stopRecorder();
      _isRecording = false;
      _recordingTimer?.cancel();
      _audioLevelTimer?.cancel();

      // Clean up temporary file
      if (_currentRecordingPath != null) {
        try {
          final recordingFile = File(_currentRecordingPath!);
          if (await recordingFile.exists()) {
            await recordingFile.delete();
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
    if (!_isInitialized) {
      throw AudioException('Audio service not initialized');
    }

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
      await _player!.startPlayer(
        fromURI: tempPath,
        codec: Codec.pcm16WAV,
      );

      // Wait for playback to complete
      _player!.onProgress?.listen((progress) {
        if (progress.position >= progress.duration) {
          _isPlaying = false;
        }
      });

      _logger.d('Audio playback started');

      // Clean up temporary file after a delay
      Timer(const Duration(seconds: 30), () async {
        try {
          if (await tempFile.exists()) {
            await tempFile.delete();
          }
        } catch (e) {
          _logger.w('Failed to delete temporary playback file: $e');
        }
      });

    } catch (e) {
      _isPlaying = false;
      _logger.e('Failed to play audio: $e');
      throw AudioException('Failed to play audio: $e');
    }
  }

  Future<void> stopPlayback() async {
    try {
      if (_isPlaying) {
        await _player!.stopPlayer();
        _isPlaying = false;
        _logger.d('Audio playback stopped');
      }
    } catch (e) {
      _logger.e('Failed to stop playback: $e');
    }
  }

  Future<void> pausePlayback() async {
    try {
      if (_isPlaying) {
        await _player!.pausePlayer();
        _logger.d('Audio playback paused');
      }
    } catch (e) {
      _logger.e('Failed to pause playback: $e');
    }
  }

  Future<void> resumePlayback() async {
    try {
      if (_player!.isPaused) {
        await _player!.resumePlayer();
        _logger.d('Audio playback resumed');
      }
    } catch (e) {
      _logger.e('Failed to resume playback: $e');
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

        // Auto-stop if max duration reached (e.g., 5 minutes)
        if (_recordingDuration.inMinutes >= 5) {
          _logger.w('Max recording duration reached, auto-stopping');
          stopRecording();
        }
      },
    );
  }

  void _startAudioLevelMonitoring() {
    _audioLevelTimer = Timer.periodic(
      const Duration(milliseconds: 100),
      (timer) {
        if (!_isRecording) {
          timer.cancel();
          return;
        }

        // Generate simulated audio levels for visualization
        // In a real implementation, you would get actual audio levels from the recorder
        final levels = _generateSimulatedAudioLevels();
        _audioLevelsController?.add(levels);
      },
    );
  }

  List<double> _generateSimulatedAudioLevels() {
    // Generate fake audio levels for visualization since flutter_sound doesn't provide real-time levels
    const barCount = 20;
    final levels = <double>[];
    final now = DateTime.now().millisecondsSinceEpoch;
    
    for (int i = 0; i < barCount; i++) {
      final offset = i * 0.2;
      final wave = (now / 200.0 + offset) % (2 * 3.14159);
      final level = (0.3 + 0.4 * (1 + math.sin(wave)) / 2).clamp(0.0, 1.0);
      levels.add(level);
    }
    
    return levels;
  }

  Future<void> dispose() async {
    _logger.i('Disposing Real Audio Service');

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

    // Close recorder and player
    try {
      await _recorder?.closeRecorder();
      await _player?.closePlayer();
    } catch (e) {
      _logger.w('Error closing audio devices: $e');
    }

    // Close stream controllers
    await _recordingDurationController?.close();
    await _audioLevelsController?.close();

    _isInitialized = false;
    _logger.i('Real Audio Service disposed');
  }
}

class AudioException implements Exception {
  final String message;
  AudioException(this.message);

  @override
  String toString() => 'AudioException: $message';
}