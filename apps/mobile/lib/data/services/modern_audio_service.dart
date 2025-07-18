import 'dart:io';
import 'dart:typed_data';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:path_provider/path_provider.dart';
import 'package:logger/logger.dart';
import '../../utils/audio_debug_helper.dart';
import '../../utils/audio_validation_exception.dart';

/// Modern audio service using flutter_sound for reliable recording
class ModernAudioService {
  static final ModernAudioService _instance = ModernAudioService._internal();
  factory ModernAudioService() => _instance;
  ModernAudioService._internal();

  final Logger _logger = Logger();
  late FlutterSoundRecorder _recorder;
  
  bool _isInitialized = false;
  bool _isRecording = false;
  String? _currentRecordingPath;
  DateTime? _recordingStartTime;

  // Getters
  bool get isInitialized => _isInitialized;
  bool get isRecording => _isRecording;
  Duration? get recordingDuration => _recordingStartTime != null 
    ? DateTime.now().difference(_recordingStartTime!)
    : null;

  /// Initialize the audio service and request permissions
  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      _logger.i('🔧 Initializing Modern Audio Service with flutter_sound');

      // Initialize flutter_sound recorder
      _recorder = FlutterSoundRecorder();
      await _recorder.openRecorder();
      
      // Request permissions
      await _requestPermissions();

      // Verify permission after request
      final permissionStatus = await Permission.microphone.status;
      if (!permissionStatus.isGranted) {
        throw AudioValidationException(
          userMessage: 'Microphone permission is required for voice recording.',
          technicalDetails: 'FlutterSound permission check failed: $permissionStatus',
          errorType: AudioValidationErrorType.permissionDenied,
          suggestions: [
            'Grant microphone permission in device settings',
            'Restart the app after granting permission',
            'Check if permission was permanently denied',
          ],
        );
      }

      _isInitialized = true;
      _logger.i('✅ Modern Audio Service initialized successfully');
      
      // Run a quick system test
      await _performSystemTest();
      
    } catch (e) {
      _logger.e('❌ Failed to initialize Modern Audio Service: $e');
      if (e is AudioValidationException) {
        rethrow;
      }
      throw AudioValidationException(
        userMessage: 'Failed to initialize audio recording. Please restart the app.',
        technicalDetails: 'Audio service initialization error: $e',
        errorType: AudioValidationErrorType.systemError,
        suggestions: ['Restart the app', 'Check device audio settings'],
      );
    }
  }

  /// Request microphone permissions using permission_handler
  Future<void> _requestPermissions() async {
    try {
      _logger.i('🎤 Requesting microphone permission...');
      
      final status = await Permission.microphone.request();
      _logger.i('📋 Permission request result: $status');
      
      switch (status) {
        case PermissionStatus.granted:
          _logger.i('✅ Microphone permission granted');
          break;
        case PermissionStatus.denied:
          throw AudioValidationException(
            userMessage: 'Microphone permission denied. Please grant permission to record audio.',
            technicalDetails: 'Permission status: denied',
            errorType: AudioValidationErrorType.permissionDenied,
            suggestions: [
              'Tap "Allow" when prompted for microphone access',
              'Try recording again to get permission prompt',
            ],
          );
        case PermissionStatus.permanentlyDenied:
          throw AudioValidationException(
            userMessage: 'Microphone permission permanently denied. Please enable it in device settings.',
            technicalDetails: 'Permission status: permanently denied',
            errorType: AudioValidationErrorType.permissionDenied,
            suggestions: [
              'Go to device Settings > Apps > [App Name] > Permissions',
              'Enable microphone permission',
              'Restart the app after enabling permission',
            ],
          );
        case PermissionStatus.restricted:
          throw AudioValidationException(
            userMessage: 'Microphone access is restricted on this device.',
            technicalDetails: 'Permission status: restricted',
            errorType: AudioValidationErrorType.permissionDenied,
            suggestions: [
              'Check if device has parental controls',
              'Contact device administrator',
            ],
          );
        default:
          throw AudioValidationException(
            userMessage: 'Unable to access microphone. Please check device settings.',
            technicalDetails: 'Permission status: $status',
            errorType: AudioValidationErrorType.permissionDenied,
            suggestions: ['Check device microphone settings'],
          );
      }
    } catch (e) {
      _logger.e('❌ Permission request failed: $e');
      if (e is AudioValidationException) {
        rethrow;
      }
      throw AudioValidationException(
        userMessage: 'Failed to request microphone permission.',
        technicalDetails: 'Permission request error: $e',
        errorType: AudioValidationErrorType.systemError,
        suggestions: ['Restart the app', 'Check device settings'],
      );
    }
  }

  /// Perform a quick system test to verify recording capability
  Future<void> _performSystemTest() async {
    try {
      _logger.i('🧪 Performing audio system test...');
      
      // Check if we can get temporary directory
      final tempDir = await getTemporaryDirectory();
      _logger.i('📁 Temp directory: ${tempDir.path}');
      
      // Verify directory is writable
      final testFile = File('${tempDir.path}/audio_test_${DateTime.now().millisecondsSinceEpoch}.tmp');
      await testFile.writeAsString('test');
      final canWrite = await testFile.exists();
      await testFile.delete();
      
      if (!canWrite) {
        throw Exception('Cannot write to temporary directory');
      }
      
      _logger.i('✅ Audio system test completed successfully');
      
    } catch (e) {
      _logger.e('❌ Audio system test failed: $e');
      throw AudioValidationException(
        userMessage: 'Audio system is not ready. Please restart the app.',
        technicalDetails: 'System test failed: $e',
        errorType: AudioValidationErrorType.systemError,
        suggestions: ['Restart the app', 'Check device storage space'],
      );
    }
  }

  /// Start audio recording
  Future<void> startRecording() async {
    if (_isRecording) {
      _logger.w('⚠️ Already recording, ignoring start request');
      return;
    }

    if (!_isInitialized) {
      _logger.w('⚠️ Service not initialized, initializing now...');
      await initialize();
    }

    try {
      _logger.i('🎤 Starting audio recording...');
      
      // Double-check permission before recording
      final permissionStatus = await Permission.microphone.status;
      if (!permissionStatus.isGranted) {
        throw AudioValidationException(
          userMessage: 'Microphone permission lost. Please restart the app.',
          technicalDetails: 'Permission check failed before recording: $permissionStatus',
          errorType: AudioValidationErrorType.permissionDenied,
          suggestions: ['Restart the app', 'Check device permissions'],
        );
      }

      // Get recording path (using M4A for better compatibility)
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      _currentRecordingPath = '${tempDir.path}/modern_recording_$timestamp.m4a';
      
      _logger.i('📁 Recording to: $_currentRecordingPath');

      // Start recording with flutter_sound (M4A format)
      await _recorder.startRecorder(
        toFile: _currentRecordingPath,
        codec: Codec.aacMP4,
        sampleRate: 16000,
        bitRate: 128000,
        numChannels: 1,
      );
      
      _isRecording = true;
      _recordingStartTime = DateTime.now();
      
      _logger.i('✅ Recording started successfully');
      _logger.i('🔧 MODERN AUDIO SERVICE ACTIVE - Using flutter_sound package');
      
    } catch (e) {
      _isRecording = false;
      _recordingStartTime = null;
      _currentRecordingPath = null;
      
      _logger.e('❌ Failed to start recording: $e');
      
      if (e is AudioValidationException) {
        rethrow;
      }
      
      throw AudioValidationException(
        userMessage: 'Failed to start recording. Please try again.',
        technicalDetails: 'Recording start error: $e',
        errorType: AudioValidationErrorType.systemError,
        suggestions: [
          'Check microphone permissions',
          'Restart the app',
          'Try recording again',
        ],
      );
    }
  }

  /// Stop audio recording and return the audio data
  Future<Uint8List> stopRecording() async {
    if (!_isRecording) {
      throw AudioValidationException(
        userMessage: 'No recording in progress.',
        technicalDetails: 'Stop called but not recording',
        errorType: AudioValidationErrorType.systemError,
        suggestions: ['Start recording first'],
      );
    }

    try {
      _logger.i('🛑 Stopping audio recording...');
      
      // Calculate recording duration
      final duration = recordingDuration ?? Duration.zero;
      _logger.i('⏱️ Recording duration: ${duration.inMilliseconds}ms');

      // Stop the recording
      final recordingPath = await _recorder.stopRecorder();
      _isRecording = false;
      _recordingStartTime = null;
      
      if (recordingPath == null) {
        throw Exception('Recording path is null - flutter_sound failed to record');
      }

      _logger.i('📁 Recording saved to: $recordingPath');

      // Wait for file finalization
      await Future.delayed(const Duration(milliseconds: 300));

      // Read and validate the audio file
      final audioFile = File(recordingPath);
      if (!await audioFile.exists()) {
        throw Exception('Recording file not found');
      }

      final audioData = await audioFile.readAsBytes();
      final fileSize = audioData.length;
      
      _logger.i('📊 Recording completed:');
      _logger.i('   Duration: ${duration.inSeconds}s');
      _logger.i('   File size: $fileSize bytes');
      _logger.i('   Path: $recordingPath');

      // Clean up temporary file
      try {
        await audioFile.delete();
        _logger.i('🗑️ Cleaned up temporary file');
      } catch (e) {
        _logger.w('⚠️ Failed to delete temp file: $e');
      }

      _currentRecordingPath = null;

      // Validate the audio data
      _logger.i('🔍 Validating recorded audio...');
      AudioDebugHelper.logAudioValidation(audioData, 'Modern Audio Recording');

      // Check minimum duration
      if (duration.inMilliseconds < 500) {
        throw AudioValidationException(
          userMessage: 'Recording too short. Please record for at least 1 second.',
          technicalDetails: 'Duration: ${duration.inMilliseconds}ms (minimum: 500ms)',
          errorType: AudioValidationErrorType.recordingTooShort,
          suggestions: [
            'Hold the record button longer',
            'Speak for at least 1-2 seconds',
            'Make sure to speak clearly',
          ],
        );
      }

      // Validate file size and content
      if (fileSize <= 44) {
        _logger.e('🚨 44-byte issue detected with modern recorder!');
        _logger.e('📊 File size: $fileSize bytes (expected >44 for real audio)');
        _logger.e('📊 Recording duration: ${recordingDuration?.inMilliseconds ?? 0}ms');
        _logger.e('📊 This indicates the recording didn\'t capture actual audio content');
        
        throw AudioValidationException(
          userMessage: 'Recording failed - no audio captured. Please check microphone and try again.',
          technicalDetails: 'File size: $fileSize bytes (WAV header only)',
          errorType: AudioValidationErrorType.tooSmall,
          suggestions: [
            'Speak louder and clearer',
            'Check microphone is not blocked',
            'Try recording in a quieter environment',
            'Restart the app if problem persists',
          ],
        );
      }

      _logger.i('✅ Audio recording completed successfully');
      return audioData;
      
    } catch (e) {
      _isRecording = false;
      _recordingStartTime = null;
      _currentRecordingPath = null;
      
      _logger.e('❌ Failed to stop recording: $e');
      
      if (e is AudioValidationException) {
        rethrow;
      }
      
      throw AudioValidationException(
        userMessage: 'Failed to complete recording. Please try again.',
        technicalDetails: 'Recording stop error: $e',
        errorType: AudioValidationErrorType.systemError,
        suggestions: ['Try recording again', 'Restart the app'],
      );
    }
  }

  /// Cancel current recording
  Future<void> cancelRecording() async {
    if (!_isRecording) return;

    try {
      _logger.i('❌ Cancelling recording...');
      
      await _recorder.stopRecorder();
      _isRecording = false;
      _recordingStartTime = null;

      // Clean up file if it exists
      if (_currentRecordingPath != null) {
        try {
          final file = File(_currentRecordingPath!);
          if (await file.exists()) {
            await file.delete();
          }
        } catch (e) {
          _logger.w('Failed to delete cancelled recording: $e');
        }
        _currentRecordingPath = null;
      }

      _logger.i('✅ Recording cancelled successfully');
      
    } catch (e) {
      _logger.e('❌ Failed to cancel recording: $e');
      // Reset state anyway
      _isRecording = false;
      _recordingStartTime = null;
      _currentRecordingPath = null;
    }
  }

  /// Check if recording is supported on this device
  Future<bool> isRecordingSupported() async {
    try {
      final permissionStatus = await Permission.microphone.status;
      return permissionStatus.isGranted;
    } catch (e) {
      _logger.e('Failed to check recording support: $e');
      return false;
    }
  }

  /// Dispose of the audio service
  Future<void> dispose() async {
    _logger.i('🔧 Disposing Modern Audio Service');
    
    if (_isRecording) {
      await cancelRecording();
    }
    
    await _recorder.closeRecorder();
    _isInitialized = false;
    
    _logger.i('✅ Modern Audio Service disposed');
  }
}