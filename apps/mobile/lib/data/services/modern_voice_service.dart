import 'dart:io';
import 'dart:typed_data';
import 'dart:convert';
import 'package:logger/logger.dart';
import 'package:dio/dio.dart';
import 'package:path_provider/path_provider.dart';
import 'modern_audio_service.dart';
import 'voice_settings_service.dart';
import '../../core/constants/api_endpoints.dart';
import '../../utils/audio_debug_helper.dart';
import '../../utils/audio_validation_exception.dart';

/// Modern voice service using the reliable record package
class ModernVoiceService {
  static final ModernVoiceService _instance = ModernVoiceService._internal();
  factory ModernVoiceService() => _instance;
  ModernVoiceService._internal();

  final Logger _logger = Logger();
  final ModernAudioService _audioService = ModernAudioService();
  final VoiceSettingsService _voiceSettingsService = VoiceSettingsService();
  bool _isInitialized = false;
  String? _accessToken;

  // Getters
  bool get isRecording => _audioService.isRecording;
  bool get isInitialized => _isInitialized;
  Duration? get recordingDuration => _audioService.recordingDuration;

  /// Set access token for API calls
  void setAccessToken(String token) {
    _accessToken = token;
    _logger.i('🔑 Access token set for ModernVoiceService');
    _logger.d('🔑 Token preview: ${token.substring(0, token.length > 20 ? 20 : token.length)}...');
  }

  /// Clear access token
  void clearAccessToken() {
    _accessToken = null;
    _logger.i('🔑 Access token cleared for ModernVoiceService');
  }

  /// Initialize the voice service
  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      _logger.i('🔧 Initializing Modern Voice Service');
      await _audioService.initialize();
      _isInitialized = true;
      _logger.i('✅ Modern Voice Service initialized successfully');
    } catch (e) {
      _logger.e('❌ Failed to initialize Modern Voice Service: $e');
      rethrow;
    }
  }

  /// Start recording audio
  Future<void> startRecording() async {
    try {
      if (!_isInitialized) {
        await initialize();
      }
      await _audioService.startRecording();
    } catch (e) {
      _logger.e('❌ Failed to start recording: $e');
      rethrow;
    }
  }

  /// Stop recording and return audio data
  Future<Uint8List> stopRecording() async {
    try {
      return await _audioService.stopRecording();
    } catch (e) {
      _logger.e('❌ Failed to stop recording: $e');
      rethrow;
    }
  }

  /// Cancel current recording
  Future<void> cancelRecording() async {
    try {
      await _audioService.cancelRecording();
    } catch (e) {
      _logger.e('❌ Failed to cancel recording: $e');
    }
  }

  /// Process voice-to-voice conversation with validation
  Future<Map<String, dynamic>> voiceToVoiceConversation({
    required Uint8List audioData,
    String queryType = 'analytics',
    bool autoPlayResponse = true,
  }) async {
    try {
      _logger.i('🎤→🎤 Starting voice-to-voice conversation with FastAPI...');
      
      // Strict validation before API call
      final validationResult = AudioDebugHelper.validateForAPI(audioData, minimumDurationMs: 500);
      if (!validationResult.isValid) {
        _logger.e('❌ Audio validation failed - BLOCKING API call');
        throw validationResult.error!;
      }
      
      _logger.i('✅ Audio validation passed - proceeding with API call');
      
      // Save audio to temporary file for API call  
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final tempPath = '${tempDir.path}/voice_api_$timestamp.m4a';
      
      final audioFile = File(tempPath);
      await audioFile.writeAsBytes(audioData);
      
      // Send to FastAPI voice endpoint
      final response = await _sendVoiceToFastAPI(audioFile, autoPlayResponse);
      
      // Clean up temp file
      await audioFile.delete();
      
      _logger.i('✅ Voice-to-voice conversation completed');
      return response;
      
    } catch (e) {
      _logger.e('❌ Voice-to-voice conversation failed: $e');
      rethrow;
    }
  }

  /// Process audio-to-text conversation with validation
  Future<Map<String, dynamic>> audioToTextConversation({
    required Uint8List audioData,
    String queryType = 'analytics',
  }) async {
    try {
      _logger.i('🎤→📝 Starting audio-to-text conversation with FastAPI...');
      
      // Strict validation before API call
      final validationResult = AudioDebugHelper.validateForAPI(audioData, minimumDurationMs: 500);
      if (!validationResult.isValid) {
        _logger.e('❌ Audio validation failed - BLOCKING API call');
        throw validationResult.error!;
      }
      
      _logger.i('✅ Audio validation passed - proceeding with API call');
      
      // Save audio to temporary file for API call
      final tempDir = await getTemporaryDirectory();
      final timestamp = DateTime.now().millisecondsSinceEpoch;
      final tempPath = '${tempDir.path}/audio_text_api_$timestamp.m4a';
      
      final audioFile = File(tempPath);
      await audioFile.writeAsBytes(audioData);
      
      // Send to FastAPI audio-to-text endpoint
      final response = await _sendAudioToTextAPI(audioFile);
      
      // Clean up temp file
      await audioFile.delete();
      
      _logger.i('✅ Audio-to-text conversation completed');
      return response;
      
    } catch (e) {
      _logger.e('❌ Audio-to-text conversation failed: $e');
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
      
      // Get selected voice preference
      final selectedVoiceId = await _voiceSettingsService.getSelectedVoiceId();
      _logger.i('🎭 Using selected voice: $selectedVoiceId');
      
      // Create multipart form data
      final formData = FormData.fromMap({
        'audio_file': await MultipartFile.fromFile(
          audioFile.path,
          filename: 'voice_query.m4a',
          contentType: DioMediaType('audio', 'm4a'),
        ),
        'voice_preference': selectedVoiceId, // Use selected voice
      });
      
      // FastAPI voice endpoint
      final voiceEndpoint = ApiEndpoints.voiceQuery;
      _logger.i('📤 Sending voice data to: $voiceEndpoint');
      _logger.i('📁 Audio file size: ${await audioFile.length()} bytes');
      _logger.i('🔑 Access token available: ${_accessToken != null ? "YES" : "NO"}');
      if (_accessToken != null) {
        _logger.i('🔑 Token preview: ${_accessToken!.substring(0, _accessToken!.length > 20 ? 20 : _accessToken!.length)}...');
      } else {
        _logger.e('⚠️ NO ACCESS TOKEN AVAILABLE - This will likely cause a 401 error');
        throw Exception('No access token available for voice API call');
      }
      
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
          sendTimeout: const Duration(seconds: 90),
          receiveTimeout: const Duration(seconds: 90),
          followRedirects: true,
          maxRedirects: 3,
        ),
      ).timeout(
        const Duration(seconds: 95),
        onTimeout: () {
          throw DioException(
            requestOptions: RequestOptions(path: voiceEndpoint),
            error: 'Request timeout after 95 seconds',
            type: DioExceptionType.sendTimeout,
          );
        },
      );
      
      _logger.i('📨 FastAPI Response Status: ${response.statusCode}');
      
      if (response.statusCode == 200) {
        final responseData = response.data as Map<String, dynamic>;
        _logger.i('✅ Voice query processed successfully');
        _logger.d('Response keys: ${responseData.keys}');
        
        return responseData;
      } else {
        _logger.e('❌ FastAPI voice processing failed: ${response.statusCode}');
        _logger.e('Response: ${response.data}');
        throw Exception('Voice processing failed with status: ${response.statusCode}');
      }
      
    } catch (e) {
      _logger.e('❌ FastAPI voice request failed: $e');
      if (e is DioException) {
        _logger.e('Dio error: ${e.type} - ${e.message}');
        _logger.e('Response: ${e.response?.data}');
      }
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
          filename: 'audio_query.m4a',
          contentType: DioMediaType('audio', 'm4a'),
        ),
      });
      
      // FastAPI audio-to-text endpoint
      final audioToTextEndpoint = ApiEndpoints.audioToText;
      _logger.i('📤 Sending audio data to: $audioToTextEndpoint');
      _logger.i('📁 Audio file size: ${await audioFile.length()} bytes');
      
      final response = await dioClient.post(
        audioToTextEndpoint,
        data: formData,
        options: Options(
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'multipart/form-data',
            if (_accessToken != null) 'Authorization': 'Bearer $_accessToken',
          },
          validateStatus: (status) => status != null && status < 500,
          sendTimeout: const Duration(seconds: 45),
          receiveTimeout: const Duration(seconds: 60),
          followRedirects: true,
          maxRedirects: 3,
        ),
      ).timeout(
        const Duration(seconds: 65),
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
        _logger.i('✅ Audio-to-text query processed successfully');
        _logger.d('Response keys: ${responseData.keys}');
        
        return responseData;
      } else {
        _logger.e('❌ FastAPI audio-to-text processing failed: ${response.statusCode}');
        _logger.e('Response: ${response.data}');
        throw Exception('Audio-to-text processing failed with status: ${response.statusCode}');
      }
      
    } catch (e) {
      _logger.e('❌ FastAPI audio-to-text request failed: $e');
      if (e is DioException) {
        _logger.e('Dio error: ${e.type} - ${e.message}');
        _logger.e('Response: ${e.response?.data}');
      }
      rethrow;
    }
  }

  /// Check if voice recording is supported
  Future<bool> isRecordingSupported() async {
    try {
      return await _audioService.isRecordingSupported();
    } catch (e) {
      _logger.e('Failed to check recording support: $e');
      return false;
    }
  }

  /// Dispose of resources
  Future<void> dispose() async {
    _logger.i('🔧 Disposing Modern Voice Service');
    await _audioService.dispose();
    _isInitialized = false;
    _logger.i('✅ Modern Voice Service disposed');
  }
}