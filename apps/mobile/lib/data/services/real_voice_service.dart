import 'dart:io';
import 'dart:typed_data';
import 'dart:convert';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:path_provider/path_provider.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:logger/logger.dart';
import 'package:dio/dio.dart';
import 'real_api_service.dart';
import '../../core/constants/api_endpoints.dart';
import '../../utils/audio_debug_helper.dart';
import '../../utils/recording_debug_helper.dart';
import '../../utils/audio_validation_exception.dart';

class RealVoiceService {
  static final RealVoiceService _instance = RealVoiceService._internal();
  factory RealVoiceService() => _instance;
  RealVoiceService._internal();

  late FlutterSoundRecorder _recorder;
  late FlutterSoundPlayer _player;
  final RealApiService _apiService = RealApiService();
  final Logger _logger = Logger();

  bool _isRecording = false;
  bool _isPlaying = false;
  String? _currentRecordingPath;
  Map<String, dynamic>? _voiceSettings;
  bool _isInitialized = false;
  String? _accessToken;

  // Getters
  bool get isRecording => _isRecording;
  bool get isPlaying => _isPlaying;
  Map<String, dynamic>? get voiceSettings => _voiceSettings;

  // Set access token for API calls
  void setAccessToken(String token) {
    _accessToken = token;
    _apiService.setAccessToken(token);  // Pass token to the API service
    _logger.i('🔑 Access token set for voice service and API service');
  }

  // Clear access token
  void clearAccessToken() {
    _accessToken = null;
    _apiService.clearAccessToken();  // Clear token from the API service
    _logger.i('🔑 Access token cleared for voice service and API service');
  }

  /// Initialize voice service and load settings
  Future<void> initialize() async {
    try {
      if (_isInitialized) return;
      
      // Initialize FlutterSound
      _recorder = FlutterSoundRecorder();
      _player = FlutterSoundPlayer();
      
      await _recorder.openRecorder();
      await _player.openPlayer();
      
      // Request permissions
      await _requestPermissions();
      
      // Load voice settings from API
      await loadVoiceSettings();
      
      _isInitialized = true;
      _logger.i('Voice service initialized successfully');
    } catch (e) {
      _logger.e('Failed to initialize voice service: $e');
      rethrow;
    }
  }

  /// Request necessary permissions for recording
  Future<void> _requestPermissions() async {
    final microphoneStatus = await Permission.microphone.request();
    
    if (microphoneStatus != PermissionStatus.granted) {
      throw Exception('Microphone permission is required for voice recording');
    }
    
    _logger.i('Microphone permission granted');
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

  /// Start voice recording
  Future<void> startRecording() async {
    if (_isRecording) {
      _logger.w('Already recording');
      return;
    }

    try {
      _logger.i('🎤 Starting voice recording...');
      
      if (!_isInitialized) {
        _logger.i('Service not initialized, initializing now...');
        await initialize();
      }

      // Check permissions thoroughly
      final micStatus = await Permission.microphone.status;
      _logger.i('Microphone permission status: $micStatus');
      
      if (!await Permission.microphone.isGranted) {
        _logger.w('Microphone permission not granted, requesting...');
        await _requestPermissions();
        
        // Double-check after request
        final newStatus = await Permission.microphone.status;
        if (newStatus != PermissionStatus.granted) {
          throw Exception('Microphone permission required for recording. Status: $newStatus');
        }
      }

      // Get temporary directory for recording
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      _currentRecordingPath = '${tempDir.path}/voice_query_$timestamp.wav';

      // Ensure directory exists and is writable
      final recordingDir = Directory(tempDir.path);
      if (!await recordingDir.exists()) {
        await recordingDir.create(recursive: true);
        _logger.i('📁 Created recording directory: ${tempDir.path}');
      }
      
      // Start recording with optimal settings for speech
      _logger.i('🎤 Starting recorder with settings:');
      _logger.i('   File: $_currentRecordingPath');
      _logger.i('   Codec: pcm16WAV');
      _logger.i('   Sample Rate: 16000Hz');
      _logger.i('   Channels: 1 (Mono)');
      
      try {
        await _recorder.startRecorder(
          toFile: _currentRecordingPath,
          codec: Codec.pcm16WAV,
          sampleRate: 16000,
          numChannels: 1,
        );
        
        _logger.i('✅ startRecorder() call completed without exception');
      } catch (e) {
        _logger.e('❌ startRecorder() failed: $e');
        throw Exception('Failed to start recorder: $e');
      }
      
      // Wait longer to ensure recording actually starts
      _logger.i('⏳ Waiting 500ms for recording to stabilize...');
      await Future.delayed(const Duration(milliseconds: 500));
      
      // Check if file was created
      final recordingFile = File(_currentRecordingPath!);
      if (await recordingFile.exists()) {
        final initialSize = await recordingFile.length();
        _logger.i('📊 Initial recording file size: $initialSize bytes');
      } else {
        _logger.e('❌ Recording file was not created at $_currentRecordingPath');
        throw Exception('Recording file not created - possible permission or path issue');
      }
      
      _logger.i('✅ Recording system appears to be active');

      _isRecording = true;
      _logger.i('✅ Started voice recording successfully: $_currentRecordingPath');
      _logger.i('🔧 ENHANCED REAL VOICE SERVICE ACTIVE - Version with 44-byte diagnostics');
    } catch (e) {
      _logger.e('Failed to start recording: $e');
      _isRecording = false;
      rethrow;
    }
  }

  /// Stop voice recording and return audio data
  Future<Uint8List?> stopRecording() async {
    if (!_isRecording) {
      _logger.w('Not currently recording');
      return null;
    }

    try {
      _logger.i('🛑 Stopping voice recording...');
      _logger.i('🔧 ENHANCED REAL VOICE SERVICE - About to stop recording with diagnostics');
      
      // Check file size before stopping
      if (_currentRecordingPath != null) {
        final recordingFile = File(_currentRecordingPath!);
        if (await recordingFile.exists()) {
          final preStopSize = await recordingFile.length();
          _logger.i('📊 File size before stopping: $preStopSize bytes');
        }
      }
      
      // Stop recording
      await _recorder.stopRecorder();
      _isRecording = false;
      _logger.i('✅ Recorder stopped successfully');
      
      // Wait longer for file finalization
      _logger.i('⏳ Waiting 1 second for file finalization...');
      await Future.delayed(const Duration(milliseconds: 1000));
      
      if (_currentRecordingPath == null) {
        throw Exception('Recording file path is null');
      }
      
      final audioFile = File(_currentRecordingPath!);
      if (!await audioFile.exists()) {
        throw Exception('Recording file not found at: $_currentRecordingPath');
      }

      // Read the recorded file
      final audioData = await audioFile.readAsBytes();
      final finalSize = audioData.length;
      
      _logger.i('📊 Final recording details:');
      _logger.i('   Path: $_currentRecordingPath');
      _logger.i('   Size: $finalSize bytes');
      _logger.i('   Expected minimum: ~1000 bytes for 1 second at 16kHz/16-bit/mono');
      
      // Comprehensive audio validation
      AudioDebugHelper.logAudioValidation(audioData, 'Voice Recording Stop');
      
      // Quick validation before cleanup
      if (!AudioDebugHelper.isAudioValidForAPI(audioData)) {
        _logger.e('❌ Audio validation failed - audio not suitable for API');
        
        // Additional debugging for 44-byte files
        if (finalSize == 44) {
          _logger.e('🚨 CRITICAL: Only WAV header written - NO AUDIO CONTENT!');
          _logger.e('   Running comprehensive diagnosis...');
          
          // Run detailed diagnosis
          try {
            final diagnosis = await RecordingDebugHelper.diagnose44ByteIssue();
            _logger.e('📊 DIAGNOSIS REPORT:\n$diagnosis');
          } catch (e) {
            _logger.e('Failed to run diagnosis: $e');
          }
        }
      }
      
      // Clean up the temporary file
      try {
        await audioFile.delete();
        _logger.i('🗑️ Cleaned up temporary recording file');
      } catch (e) {
        _logger.w('⚠️ Failed to delete temp file: $e');
      }
      
      _currentRecordingPath = null;
      
      return audioData;
    } catch (e) {
      _logger.e('❌ Failed to stop recording: $e');
      _isRecording = false;
      _currentRecordingPath = null;
      rethrow;
    }
  }

  /// Cancel current recording
  Future<void> cancelRecording() async {
    if (!_isRecording) return;

    try {
      await _recorder.stopRecorder();
      _isRecording = false;
      
      // Delete the recording file
      if (_currentRecordingPath != null && File(_currentRecordingPath!).existsSync()) {
        await File(_currentRecordingPath!).delete();
      }
      
      _currentRecordingPath = null;
      _logger.i('Recording cancelled');
    } catch (e) {
      _logger.e('Failed to cancel recording: $e');
    }
  }

  /// Send voice query to AI and get response
  Future<Map<String, dynamic>> processVoiceQuery({
    required Uint8List audioData,
    String queryType = 'analytics',
  }) async {
    try {
      _logger.i('Processing voice query...');
      
      final response = await _apiService.sendVoiceQuery(
        audioData: audioData,
        queryType: queryType,
      );
      
      _logger.i('Voice query processed successfully');
      return response;
    } catch (e) {
      _logger.e('Failed to process voice query: $e');
      rethrow;
    }
  }

  /// Play audio from bytes (AI response)
  Future<void> playAudioFromBytes(Uint8List audioData) async {
    if (_isPlaying) {
      await stopPlayback();
    }

    try {
      if (!_isInitialized) {
        await initialize();
      }

      _logger.i('🔊 Playing audio from bytes: ${audioData.length} bytes');
      
      // Validate audio data before playback
      if (audioData.isEmpty) {
        throw Exception('Empty audio data provided for playback');
      }
      
      if (audioData.length < 100) {
        throw Exception('Audio data too small for playback: ${audioData.length} bytes');
      }
      
      // Detect audio format from header
      final audioFormat = _detectAudioFormat(audioData);
      _logger.i('🎵 Detected audio format: $audioFormat');
      
      // Save audio data to temporary file with correct extension
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final fileExtension = audioFormat == 'mp3' ? 'mp3' : 'wav';
      final tempPath = '${tempDir.path}/ai_response_$timestamp.$fileExtension';
      
      final tempFile = File(tempPath);
      await tempFile.writeAsBytes(audioData);
      
      // Verify file was written correctly
      if (!await tempFile.exists()) {
        throw Exception('Failed to create temporary audio file');
      }
      
      final fileSize = await tempFile.length();
      if (fileSize != audioData.length) {
        throw Exception('Audio file size mismatch: expected ${audioData.length}, got $fileSize');
      }
      
      _logger.i('📁 Created temp audio file: $tempPath ($fileSize bytes)');
      
      _isPlaying = true;
      
      // Determine codec based on format
      final codec = audioFormat == 'mp3' ? Codec.mp3 : Codec.pcm16WAV;
      
      // Play the audio file with proper codec
      await _player.startPlayer(
        fromURI: tempPath,
        codec: codec,
        whenFinished: () {
          _isPlaying = false;
          _logger.i('🎵 Audio playback finished');
          // Clean up temp file
          tempFile.delete().catchError((e) => _logger.w('Failed to delete temp audio file: $e'));
        },
      );
      
      _logger.i('✅ Started playing AI response audio with codec: $codec');
    } catch (e) {
      _isPlaying = false;
      _logger.e('❌ Failed to play audio: $e');
      rethrow;
    }
  }

  /// Play audio from URL
  Future<void> playAudioFromUrl(String url) async {
    if (_isPlaying) {
      await stopPlayback();
    }

    try {
      if (!_isInitialized) {
        await initialize();
      }

      _logger.i('🌐 Playing audio from URL: $url');
      
      // Validate URL
      if (url.isEmpty) {
        throw Exception('Empty URL provided for audio playback');
      }
      
      // Determine codec from URL extension
      final codec = url.toLowerCase().endsWith('.mp3') ? Codec.mp3 : Codec.pcm16WAV;
      
      _isPlaying = true;
      
      await _player.startPlayer(
        fromURI: url,
        codec: codec,
        whenFinished: () {
          _isPlaying = false;
          _logger.i('🎵 URL audio playback finished');
        },
      );
      
      _logger.i('✅ Started playing audio from URL with codec: $codec');
    } catch (e) {
      _isPlaying = false;
      _logger.e('❌ Failed to play audio from URL: $e');
      rethrow;
    }
  }

  /// Stop current audio playback
  Future<void> stopPlayback() async {
    if (!_isPlaying) return;

    try {
      _logger.i('🛑 Stopping audio playback...');
      await _player.stopPlayer();
      _isPlaying = false;
      _logger.i('✅ Audio playback stopped successfully');
    } catch (e) {
      _logger.e('❌ Failed to stop playback: $e');
      // Force reset playing state even if stop fails
      _isPlaying = false;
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

  /// Complete voice-to-voice conversation flow using FastAPI voice endpoint
  Future<Map<String, dynamic>> voiceToVoiceConversation({
    required dynamic audioData,
    String queryType = 'analytics',
    bool autoPlayResponse = true,
  }) async {
    try {
      _logger.i('Starting voice-to-voice conversation with FastAPI...');
      
      // Quick validation before processing
      if (audioData is List<int> && audioData.isNotEmpty) {
        final audioBytes = Uint8List.fromList(audioData);
        
        // Perform strict validation - this will throw AudioValidationException if invalid
        try {
          final validationResult = AudioDebugHelper.validateForAPI(audioBytes, minimumDurationMs: 1000);
          if (!validationResult.isValid) {
            // This will throw the validation exception with user-friendly message
            throw validationResult.error!;
          }
          
          // Audio is valid - proceed with real voice processing
          return await _processRealVoiceData(
            audioBytes,
            queryType,
            autoPlayResponse,
          );
        } on AudioValidationException {
          // Re-throw validation exceptions so UI can handle them
          rethrow;
        } catch (e) {
          // For other errors, throw a generic validation exception
          throw AudioValidationException(
            userMessage: 'Audio processing failed. Please try recording again.',
            technicalDetails: 'Voice processing error: $e',
            errorType: AudioValidationErrorType.systemError,
            suggestions: ['Try recording again', 'Check microphone permissions'],
          );
        }
      } else {
        // No audio data provided
        throw AudioValidationException(
          userMessage: 'No audio recorded. Please hold the record button and speak clearly.',
          technicalDetails: 'No audio data received (type: ${audioData.runtimeType})',
          errorType: AudioValidationErrorType.emptyFile,
          suggestions: [
            'Hold the record button while speaking',
            'Check microphone permissions',
            'Speak louder and clearer',
          ],
        );
      }
    } catch (e) {
      _logger.e('Voice-to-voice conversation failed: $e');
      rethrow;
    }
  }

  /// Audio-to-text chat conversation (for chat mode - returns text only)
  Future<Map<String, dynamic>> audioToTextConversation({
    required dynamic audioData,
    String queryType = 'analytics',
  }) async {
    try {
      _logger.i('Starting audio-to-text conversation with FastAPI...');
      
      // Quick validation before processing
      if (audioData is List<int> && audioData.isNotEmpty) {
        final audioBytes = Uint8List.fromList(audioData);
        
        // Perform strict validation - this will throw AudioValidationException if invalid
        try {
          final validationResult = AudioDebugHelper.validateForAPI(audioBytes, minimumDurationMs: 1000);
          if (!validationResult.isValid) {
            // This will throw the validation exception with user-friendly message
            throw validationResult.error!;
          }
          
          // Audio is valid - proceed with audio-to-text processing
          return await _processAudioToText(
            audioBytes,
            queryType,
          );
        } on AudioValidationException {
          // Re-throw validation exceptions so UI can handle them
          rethrow;
        } catch (e) {
          // For other errors, throw a generic validation exception
          throw AudioValidationException(
            userMessage: 'Audio processing failed. Please try recording again.',
            technicalDetails: 'Audio-to-text processing error: $e',
            errorType: AudioValidationErrorType.systemError,
            suggestions: ['Try recording again', 'Check microphone permissions'],
          );
        }
      } else {
        // No audio data provided
        throw AudioValidationException(
          userMessage: 'No audio recorded. Please hold the record button and speak clearly.',
          technicalDetails: 'No audio data received (type: ${audioData.runtimeType})',
          errorType: AudioValidationErrorType.emptyFile,
          suggestions: [
            'Hold the record button while speaking',
            'Check microphone permissions',
            'Speak louder and clearer',
          ],
        );
      }
    } catch (e) {
      _logger.e('Audio-to-text conversation failed: $e');
      rethrow;
    }
  }
  
  /// Process real voice data with FastAPI voice endpoint
  Future<Map<String, dynamic>> _processRealVoiceData(
    Uint8List audioData,
    String queryType,
    bool autoPlayResponse,
  ) async {
    try {
      _logger.i('🎤 Processing ${audioData.length} bytes of audio data with FastAPI voice endpoint');
      
      // STRICT audio validation before FastAPI call
      _logger.i('🔍 Performing STRICT audio validation before FastAPI...');
      final validationResult = AudioDebugHelper.validateForAPI(audioData, minimumDurationMs: 1000);
      
      if (!validationResult.isValid) {
        final error = validationResult.error!;
        _logger.e('❌ AUDIO VALIDATION FAILED - BLOCKING API CALL');
        _logger.e('   User Message: ${error.userMessage}');
        _logger.e('   Technical Details: ${error.technicalDetails}');
        _logger.e('   Error Type: ${error.errorType}');
        _logger.e('   Suggestions: ${error.suggestions.join(", ")}');
        
        // Throw the validation exception to be caught by UI
        throw error;
      }
      
      _logger.i('✅ Audio validation PASSED - Proceeding with FastAPI call');
      _logger.i('   Audio details: ${validationResult.details}');
      
      // Save audio data to temporary file
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final tempPath = '${tempDir.path}/voice_query_$timestamp.wav';
      
      _logger.i('💾 Saving audio to temporary file: $tempPath');
      final audioFile = File(tempPath);
      await audioFile.writeAsBytes(audioData);
      
      // Verify file was written correctly
      final writtenSize = await audioFile.length();
      if (writtenSize != audioData.length) {
        throw Exception('File write mismatch: expected ${audioData.length} bytes, wrote $writtenSize bytes');
      }
      _logger.i('✅ Audio file written successfully: $writtenSize bytes');
      
      // Send to FastAPI voice processing endpoint
      final response = await _sendVoiceToFastAPI(audioFile, autoPlayResponse);
      
      // Clean up temp file
      await audioFile.delete();
      
      _logger.i('Voice processing completed successfully');
      return response;
    } catch (e) {
      _logger.e('Real voice processing failed: $e');
      rethrow;
    }
  }
  
  /// Send voice file to FastAPI voice processing endpoint
  Future<Map<String, dynamic>> _sendVoiceToFastAPI(
    File audioFile,
    bool autoPlayResponse,
  ) async {
    try {
      final dioClient = Dio();
      
      // Create multipart form data
      final formData = FormData.fromMap({
        'audio_file': await MultipartFile.fromFile(
          audioFile.path,
          filename: 'voice_query.wav',
          contentType: DioMediaType('audio', 'wav'),
        ),
        'voice_preference': _voiceSettings?['preferred_voice'] ?? 'alloy',
      });
      
      // CORRECT FastAPI voice endpoint (using port 8002 as shown in logs)
      final voiceEndpoint = ApiEndpoints.voiceQuery;
      _logger.i('🎤 Sending REAL VOICE DATA to FastAPI: $voiceEndpoint');
      _logger.i('📁 Audio file size: ${await audioFile.length()} bytes');
      
      final response = await dioClient.post(
        voiceEndpoint,
        data: formData,
        options: Options(
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'multipart/form-data',
            if (_accessToken != null) 'Authorization': 'Bearer $_accessToken',
          },
          validateStatus: (status) => status != null && status < 500,
          sendTimeout: const Duration(seconds: 90), // Increased timeout for voice processing
          receiveTimeout: const Duration(seconds: 90),
          followRedirects: true,
          maxRedirects: 3,
        ),
      ).timeout(
        const Duration(seconds: 95), // Overall timeout slightly higher than individual timeouts
        onTimeout: () {
          throw DioException(
            requestOptions: RequestOptions(path: voiceEndpoint),
            error: 'Request timeout after 95 seconds',
            type: DioExceptionType.sendTimeout,
          );
        },
      );
      
      _logger.i('📨 FastAPI Response Status: ${response.statusCode}');
      _logger.i('📨 FastAPI Response Headers: ${response.headers}');
      
      if (response.statusCode == 200) {
        final responseData = response.data as Map<String, dynamic>;
        _logger.i('✅ VOICE query processed successfully by FastAPI');
        _logger.i('🔍 Response structure: ${responseData.keys}');
        
        // Log the actual response for debugging
        _logger.d('Full response: $responseData');
        
        // If auto-play is enabled and we have audio response, play it
        if (autoPlayResponse && responseData['response_audio'] != null) {
          try {
            final audioBase64 = responseData['response_audio'] as String;
            _logger.i('🔊 Preparing to auto-play voice response...');
            _logger.i('📊 Base64 audio length: ${audioBase64.length} characters');
            
            final audioBytes = base64Decode(audioBase64);
            _logger.i('📊 Decoded audio size: ${audioBytes.length} bytes');
            
            if (audioBytes.isNotEmpty) {
              await playAudioFromBytes(audioBytes);
              _logger.i('🔊 Auto-playing voice response audio successfully');
            } else {
              _logger.w('⚠️ Empty audio data received from API');
            }
          } catch (e) {
            _logger.w('⚠️ Failed to auto-play voice response: $e');
            _logger.w('⚠️ Audio data type: ${responseData['response_audio'].runtimeType}');
          }
        } else if (autoPlayResponse) {
          _logger.i('ℹ️ Auto-play enabled but no audio response received');
        }
        
        return responseData;
      } else {
        _logger.e('❌ FastAPI Voice processing failed with status: ${response.statusCode}');
        _logger.e('❌ Response data: ${response.data}');
        throw Exception('Voice processing failed with status: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ FastAPI VOICE request failed: $e');
      if (e is DioException) {
        _logger.e('❌ Dio error type: ${e.type}');
        _logger.e('❌ Dio message: ${e.message}');
        _logger.e('❌ Dio response: ${e.response?.data}');
      }
      rethrow;
    }
  }
  
  /// Simulate voice response when no audio data is available
  Future<Map<String, dynamic>> _simulateVoiceResponse(String queryType) async {
    final response = await _apiService.sendTextQuery(
      query: "Voice message received - please respond as if you heard a business question about analytics",
      queryType: queryType,
    );
    
    // Add voice indicators to the response
    final enhancedResponse = Map<String, dynamic>.from(response);
    enhancedResponse['transcription'] = 'Voice message received (simulated - no audio data)';
    enhancedResponse['has_audio_response'] = false;
    enhancedResponse['voice_enabled'] = true;
    enhancedResponse['is_simulation'] = true;
    
    _logger.i('Voice simulation completed');
    return enhancedResponse;
  }

  /// Process audio data for text-only chat response
  Future<Map<String, dynamic>> _processAudioToText(
    Uint8List audioData,
    String queryType,
  ) async {
    try {
      _logger.i('🎤→📝 Processing ${audioData.length} bytes of audio data for text response');
      
      // STRICT audio validation before FastAPI call
      _logger.i('🔍 Performing STRICT audio validation before FastAPI...');
      final validationResult = AudioDebugHelper.validateForAPI(audioData, minimumDurationMs: 1000);
      
      if (!validationResult.isValid) {
        final error = validationResult.error!;
        _logger.e('❌ AUDIO VALIDATION FAILED - BLOCKING API CALL');
        _logger.e('   User Message: ${error.userMessage}');
        _logger.e('   Technical Details: ${error.technicalDetails}');
        _logger.e('   Error Type: ${error.errorType}');
        _logger.e('   Suggestions: ${error.suggestions.join(", ")}');
        
        // Throw the validation exception to be caught by UI
        throw error;
      }
      
      _logger.i('✅ Audio validation PASSED - Proceeding with FastAPI call');
      _logger.i('   Audio details: ${validationResult.details}');
      
      // Save audio data to temporary file
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final tempPath = '${tempDir.path}/audio_to_text_$timestamp.wav';
      
      _logger.i('💾 Saving audio to temporary file: $tempPath');
      final audioFile = File(tempPath);
      await audioFile.writeAsBytes(audioData);
      
      // Verify file was written correctly
      final writtenSize = await audioFile.length();
      if (writtenSize != audioData.length) {
        throw Exception('File write mismatch: expected ${audioData.length} bytes, wrote $writtenSize bytes');
      }
      _logger.i('✅ Audio file written successfully: $writtenSize bytes');
      
      // Send to FastAPI audio-to-text endpoint
      final response = await _sendAudioToTextAPI(audioFile);
      
      // Clean up temp file
      await audioFile.delete();
      
      _logger.i('Audio-to-text processing completed successfully');
      return response;
    } catch (e) {
      _logger.e('Audio-to-text processing failed: $e');
      rethrow;
    }
  }

  /// Send audio file to FastAPI audio-to-text endpoint
  Future<Map<String, dynamic>> _sendAudioToTextAPI(File audioFile) async {
    try {
      final dioClient = Dio();
      
      // Create multipart form data
      final formData = FormData.fromMap({
        'audio_file': await MultipartFile.fromFile(
          audioFile.path,
          filename: 'audio_query.wav',
          contentType: DioMediaType('audio', 'wav'),
        ),
      });
      
      // Audio-to-text endpoint (using port 8002 as shown in logs)
      final audioToTextEndpoint = ApiEndpoints.audioToText;
      _logger.i('🎤 Sending AUDIO DATA for text response to FastAPI: $audioToTextEndpoint');
      _logger.i('📁 Audio file size: ${await audioFile.length()} bytes');
      
      final response = await dioClient.post(
        audioToTextEndpoint,
        data: formData,
        options: Options(
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'multipart/form-data',
          },
          validateStatus: (status) => status != null && status < 500,
          sendTimeout: const Duration(seconds: 45),
          receiveTimeout: const Duration(seconds: 60),
          followRedirects: true,
          maxRedirects: 3,
        ),
      ).timeout(
        const Duration(seconds: 65), // Overall timeout slightly higher
        onTimeout: () {
          throw DioException(
            requestOptions: RequestOptions(path: audioToTextEndpoint),
            error: 'Request timeout after 65 seconds',
            type: DioExceptionType.sendTimeout,
          );
        },
      );
      
      if (response.statusCode == 200) {
        final responseData = response.data as Map<String, dynamic>;
        _logger.i('✅ AUDIO-TO-TEXT query processed successfully by FastAPI');
        _logger.i('🔍 Response structure: ${responseData.keys}');
        _logger.d('Full response: $responseData');
        
        return responseData;
      } else {
        _logger.e('❌ FastAPI Audio-to-text processing failed with status: ${response.statusCode}');
        _logger.e('❌ Response data: ${response.data}');
        throw Exception('Audio-to-text processing failed with status: ${response.statusCode}');
      }
    } catch (e) {
      _logger.e('❌ FastAPI AUDIO-TO-TEXT request failed: $e');
      if (e is DioException) {
        _logger.e('❌ Dio error type: ${e.type}');
        _logger.e('❌ Dio message: ${e.message}');
        _logger.e('❌ Dio response: ${e.response?.data}');
      }
      rethrow;
    }
  }

  /// Simulate text response when no audio data is available
  Future<Map<String, dynamic>> _simulateTextResponse(String queryType) async {
    final response = await _apiService.sendTextQuery(
      query: "Audio message received - please respond with text only",
      queryType: queryType,
    );
    
    // Add audio indicators to the response
    final enhancedResponse = Map<String, dynamic>.from(response);
    enhancedResponse['transcribed_text'] = 'Audio message received (simulated - no audio data)';
    enhancedResponse['response_text'] = response['response'] ?? 'I received your audio message but couldn\'t process it. Please try again.';
    enhancedResponse['is_simulation'] = true;
    
    _logger.i('Audio-to-text simulation completed');
    return enhancedResponse;
  }

  /// Detect audio format from byte header
  String _detectAudioFormat(Uint8List audioData) {
    if (audioData.length < 12) return 'unknown';
    
    // Check for MP3 header (ID3 tag or MPEG header)
    if (audioData.length >= 3) {
      // ID3v2 tag
      if (audioData[0] == 0x49 && audioData[1] == 0x44 && audioData[2] == 0x33) {
        return 'mp3';
      }
      // MPEG header
      if (audioData[0] == 0xFF && (audioData[1] & 0xE0) == 0xE0) {
        return 'mp3';
      }
    }
    
    // Check for WAV header (RIFF)
    if (audioData.length >= 12) {
      if (audioData[0] == 0x52 && audioData[1] == 0x49 && 
          audioData[2] == 0x46 && audioData[3] == 0x46 &&
          audioData[8] == 0x57 && audioData[9] == 0x41 &&
          audioData[10] == 0x56 && audioData[11] == 0x45) {
        return 'wav';
      }
    }
    
    // Default to mp3 for unknown formats (most AI responses are MP3)
    return 'mp3';
  }
  
  /// Pause current audio playback
  Future<void> pausePlayback() async {
    if (!_isPlaying) return;

    try {
      _logger.i('⏸️ Pausing audio playback...');
      await _player.pausePlayer();
      _logger.i('✅ Audio playback paused');
    } catch (e) {
      _logger.e('❌ Failed to pause playback: $e');
    }
  }
  
  /// Resume current audio playback
  Future<void> resumePlayback() async {
    if (!_isPlaying) return;

    try {
      _logger.i('▶️ Resuming audio playback...');
      await _player.resumePlayer();
      _logger.i('✅ Audio playback resumed');
    } catch (e) {
      _logger.e('❌ Failed to resume playback: $e');
    }
  }
  
  /// Get current playback position
  Future<Duration?> getPlaybackPosition() async {
    try {
      return await _player.getProgress().then((progress) => progress['position']);
    } catch (e) {
      _logger.e('❌ Failed to get playback position: $e');
      return null;
    }
  }
  
  /// Set playback volume (0.0 to 1.0)
  Future<void> setPlaybackVolume(double volume) async {
    try {
      final clampedVolume = volume.clamp(0.0, 1.0);
      await _player.setVolume(clampedVolume);
      _logger.i('🔊 Set playback volume to: $clampedVolume');
    } catch (e) {
      _logger.e('❌ Failed to set playback volume: $e');
    }
  }

  /// Dispose of resources
  Future<void> dispose() async {
    await stopPlayback();
    await cancelRecording();
    
    if (_isInitialized) {
      await _player.closePlayer();
      await _recorder.closeRecorder();
      _isInitialized = false;
    }
    
    _logger.i('Voice service disposed');
  }
}