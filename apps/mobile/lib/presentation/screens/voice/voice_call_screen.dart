import 'dart:typed_data';
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:audioplayers/audioplayers.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/chat_message.dart';
import '../../../data/services/modern_platform_voice_service.dart';
import '../../../data/services/auth_service.dart';
import '../../../data/services/conversation_service.dart';
import '../../../utils/audio_validation_exception.dart';
import '../../providers/conversation_provider.dart';
import '../../widgets/common/nova_futuristic_components.dart';
import '../../widgets/voice/nova_voice_visualizer.dart';
import '../../widgets/voice/nova_voice_status.dart';
import 'dart:math' as math;
import 'package:logger/logger.dart';

class VoiceCallScreen extends StatefulWidget {
  const VoiceCallScreen({super.key});

  @override
  State<VoiceCallScreen> createState() => _VoiceCallScreenState();
}

class _VoiceCallScreenState extends State<VoiceCallScreen>
    with TickerProviderStateMixin {
  final ModernPlatformVoiceService _voiceService = ModernPlatformVoiceService();
  final AudioPlayer _audioPlayer = AudioPlayer();
  final Logger _logger = Logger();
  final List<ChatMessage> _callMessages = []; // Chat messages for this call
  final ScrollController _scrollController = ScrollController();
  final ConversationService _conversationService = ConversationService();
  
  // Conversation management
  String? _currentConversationId;
  bool _isNewConversation = true;
  
  bool _isRecording = false; // Changed from _isListening for consistency
  bool _isProcessing = false;
  bool _isConnected = false;
  bool _isPlayingResponse = false;
  String _statusText = "Press to start";
  String _transcriptionText = "";
  String _responseText = "";
  
  // Animation controllers
  late AnimationController _pulseController;
  late AnimationController _waveController;
  late Animation<double> _pulseAnimation;
  late Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _initializeAnimations();
    _initializeVoiceService();
    _loadCurrentConversation();
  }

  void _initializeAnimations() {
    _pulseController = AnimationController(
      duration: const Duration(milliseconds: 1000),
      vsync: this,
    );
    
    _waveController = AnimationController(
      duration: const Duration(milliseconds: 2000),
      vsync: this,
    );
    
    _pulseAnimation = Tween<double>(
      begin: 1.0,
      end: 1.3,
    ).animate(CurvedAnimation(
      parent: _pulseController,
      curve: Curves.easeInOut,
    ));

    _scaleAnimation = Tween<double>(
      begin: 1.0,
      end: 1.1,
    ).animate(CurvedAnimation(
      parent: _waveController,
      curve: Curves.easeInOut,
    ));
  }

  void _initializeVoiceService() async {
    try {
      print('🎤 Initializing modern voice service for call...');
      await _voiceService.initialize();
      setState(() {
        _isConnected = true;
        _statusText = "Ready - Press to record";
      });
      print('✅ Modern voice service initialized for call');
    } catch (e) {
      print('❌ Failed to initialize voice service: $e');
      setState(() {
        _statusText = "Voice service unavailable";
        _isConnected = false;
      });
    }
  }

  /// Load current conversation from provider
  Future<void> _loadCurrentConversation() async {
    try {
      final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
      final currentConversation = conversationProvider.currentConversation;
      
      if (currentConversation != null) {
        _currentConversationId = currentConversation.id;
        _isNewConversation = false;
        print('✅ Loaded existing conversation for voice call: ${currentConversation.title}');
      } else {
        print('📝 Starting new voice conversation');
        _isNewConversation = true;
      }
    } catch (e) {
      print('❌ Failed to load current conversation: $e');
      _isNewConversation = true;
    }
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _waveController.dispose();
    _scrollController.dispose();
    _audioPlayer.dispose();
    _voiceService.dispose();
    super.dispose();
  }

  void _startVoiceCall() async {
    if (!_isConnected || _isRecording || _isProcessing) return;

    try {
      HapticFeedback.lightImpact();
      
      setState(() {
        _isRecording = true;
        _statusText = "Recording... Press to stop";
        _transcriptionText = "";
        _responseText = "";
      });

      // Start animations
      _pulseController.repeat(reverse: true);
      _waveController.repeat(reverse: true);

      // Use modern audio service
      await _voiceService.startRecording();
      print('✅ Modern voice call recording started');
      
      // Auto-stop after 60 seconds (longer for voice calls)
      Future.delayed(const Duration(seconds: 60), () {
        if (_isRecording) {
          print('⏰ Auto-stopping voice call recording after 60 seconds');
          _stopVoiceCall();
        }
      });

    } catch (e) {
      print('❌ Failed to start voice call recording: $e');
      _handleError('Failed to start recording: $e');
    }
  }

  void _stopVoiceCall() async {
    if (!_isRecording) return;

    try {
      HapticFeedback.mediumImpact();
      
      // Stop animations
      _pulseController.stop();
      _waveController.stop();

      setState(() {
        _isRecording = false;
        _isProcessing = true;
        _statusText = "Processing voice...";
      });

      // Get recording duration for logging
      final duration = _voiceService.recordingDuration;
      print('⏱️ Voice call recording duration: ${duration?.inSeconds ?? 0}s');

      final audioData = await _voiceService.stopRecording();
      
      if (audioData != null && audioData.isNotEmpty) {
        print('✅ Voice call recording completed. Processing ${audioData.length} bytes...');
        await _processVoiceData(audioData);
      } else {
        _handleError('No audio data captured');
      }

    } on AudioValidationException catch (e) {
      print('❌ Voice call audio validation failed: ${e.userMessage}');
      _handleError('Recording validation failed: ${e.userMessage}');
    } catch (e) {
      print('❌ Failed to process voice call: $e');
      _handleError('Failed to process voice: $e');
    }
  }

  Future<void> _processVoiceData(Uint8List audioData) async {
    try {
      print('🧠 Processing voice call data with FastAPI...');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        _handleError('User email not found. Please login again.');
        return;
      }
      
      print('👤 Using user email: $userEmail');
      
      final response = await _voiceService.voiceToVoiceConversation(
        audioData: audioData,
        queryType: 'analytics',
        autoPlayResponse: false, // We'll handle playback manually
      );

      print('📨 Received voice call response from FastAPI');
      print('Response keys: ${response.keys}');
      print('Full response: $response');

      // Check if we have audio response (voice-to-voice mode)
      bool hasAudioResponse = response['response_audio'] != null;
      
      // Extract transcription - check all possible keys
      String transcription = 'Voice message';
      if (response['transcribed_text'] != null && 
          response['transcribed_text'].toString().isNotEmpty && 
          response['transcribed_text'].toString() != 'null') {
        transcription = response['transcribed_text'].toString();
        print('✅ Found transcribed_text: $transcription');
      } else if (response['transcription'] != null && 
                 response['transcription'].toString().isNotEmpty && 
                 response['transcription'].toString() != 'null') {
        transcription = response['transcription'].toString();
        print('✅ Found transcription: $transcription');
      } else if (response['user_query'] != null && 
                 response['user_query'].toString().isNotEmpty && 
                 response['user_query'].toString() != 'null') {
        transcription = response['user_query'].toString();
        print('✅ Found user_query: $transcription');
      } else if (response['query'] != null && 
                 response['query'].toString().isNotEmpty && 
                 response['query'].toString() != 'null') {
        transcription = response['query'].toString();
        print('✅ Found query: $transcription');
      } else {
        print('❌ No transcription found in response - using fallback');
        // Try to extract from extracted_parameters
        if (response['extracted_parameters'] != null && 
            response['extracted_parameters'] is Map &&
            response['extracted_parameters']['original_text'] != null) {
          transcription = response['extracted_parameters']['original_text'].toString();
          print('✅ Found transcription in extracted_parameters: $transcription');
        }
      }

      // Extract AI response - always extract text for display, regardless of mode
      String aiResponse = 'Voice response received';
      if (response['response_text'] != null && 
          response['response_text'].toString().isNotEmpty && 
          response['response_text'].toString() != 'null') {
        aiResponse = response['response_text'].toString();
        print('✅ Found response_text: $aiResponse');
      } else if (response['response'] != null && 
                 response['response'].toString().isNotEmpty && 
                 response['response'].toString() != 'null') {
        aiResponse = response['response'].toString();
        print('✅ Found response: $aiResponse');
      } else if (response['ai_response'] != null && 
                 response['ai_response'].toString().isNotEmpty && 
                 response['ai_response'].toString() != 'null') {
        aiResponse = response['ai_response'].toString();
        print('✅ Found ai_response: $aiResponse');
      } else if (response['text_response'] != null && 
                 response['text_response'].toString().isNotEmpty && 
                 response['text_response'].toString() != 'null') {
        aiResponse = response['text_response'].toString();
        print('✅ Found text_response: $aiResponse');
      } else if (response['answer'] != null && 
                 response['answer'].toString().isNotEmpty && 
                 response['answer'].toString() != 'null') {
        aiResponse = response['answer'].toString();
        print('✅ Found answer: $aiResponse');
      } else {
        print('❌ No AI response found in response');
      }
      
      // Log the mode for debugging
      if (hasAudioResponse) {
        print('🔊 Voice-to-voice mode: displaying text response and playing audio');
      } else {
        print('📝 Voice-to-text mode: displaying text response only');
      }

      // Save conversation with user email (only if not in voice-to-voice mode)
      if (!hasAudioResponse) {
        await _saveVoiceConversation(transcription, aiResponse, userEmail);
      } else {
        print('🔊 Voice-to-voice mode detected - skipping text conversation save');
      }

      // Add messages to call chat
      setState(() {
        // Add user message
        _callMessages.add(ChatMessage(
          text: transcription,
          isUser: true,
          timestamp: DateTime.now(),
        ));
        
        // Add AI response
        _callMessages.add(ChatMessage(
          text: aiResponse,
          isUser: false,
          timestamp: DateTime.now(),
        ));
        
        _transcriptionText = transcription;
        _responseText = aiResponse;
        _isProcessing = false;
        _statusText = "Press to speak again";
      });

      // Scroll to bottom of chat
      _scrollToBottom();

      // Play audio response if available
      await _playAudioResponse(response);
      
      print('✅ Voice call conversation completed successfully');

    } catch (e) {
      print('❌ Voice call processing failed: $e');
      _handleError('Voice processing failed: $e');
    }
  }

  /// Save voice conversation with user email
  Future<void> _saveVoiceConversation(String transcription, String aiResponse, String userEmail) async {
    try {
      if (_currentConversationId == null && _isNewConversation) {
        // Create new conversation with the user message
        final response = await _conversationService.sendMessage(
          userEmail: userEmail,
          message: transcription,
          conversationId: null, // No conversation ID = new conversation
        );
        
        // Extract conversation ID from response
        final conversationId = response['conversation_id'] as String?;
        if (conversationId != null) {
          _currentConversationId = conversationId;
          _isNewConversation = false;
          print('✅ Created new voice conversation: $conversationId');
          
          // Update conversation provider
          if (mounted) {
            final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
            await conversationProvider.loadConversations();
          }
        }
      } else if (_currentConversationId != null) {
        // Continue existing conversation
        await _conversationService.sendMessage(
          userEmail: userEmail,
          message: transcription,
          conversationId: _currentConversationId, // Include conversation ID to continue
        );
        
        print('✅ Continued voice conversation: $_currentConversationId');
      }
    } catch (e) {
      print('❌ Failed to save voice conversation: $e');
      // Don't throw error - voice call should continue even if saving fails
    }
  }

  /// Play audio response if available
  Future<void> _playAudioResponse(Map<String, dynamic> response) async {
    try {
      setState(() {
        _isPlayingResponse = true;
        _statusText = "Playing AI response...";
      });
      
      print('🔊 Playing voice response...');
      print('Audio keys available: ${response.keys.where((k) => k.toString().toLowerCase().contains('audio')).toList()}');
      
      // Check if we have audio response data - try multiple possible keys
      if (response['response_audio'] != null && 
          response['response_audio'].toString().isNotEmpty && 
          response['response_audio'].toString() != 'null') {
        // If we have base64 audio data in response_audio
        print('🎵 Playing audio from response_audio (base64)');
        
        final audioData = response['response_audio'].toString();
        
        // Decode base64 and save to temp file
        try {
          final bytes = base64Decode(audioData);
          final tempDir = await getTemporaryDirectory();
          final tempFile = File('${tempDir.path}/temp_response_${DateTime.now().millisecondsSinceEpoch}.wav');
          await tempFile.writeAsBytes(bytes);
          
          await _audioPlayer.play(DeviceFileSource(tempFile.path));
          await _audioPlayer.onPlayerComplete.first;
          
          // Clean up temp file
          await tempFile.delete();
          
        } catch (e) {
          print('❌ Failed to decode and play base64 audio from response_audio: $e');
          await Future.delayed(const Duration(seconds: 2));
        }
        
      } else if (response['audio_file'] != null && 
                 response['audio_file'].toString().isNotEmpty && 
                 response['audio_file'].toString() != 'null') {
        // If we have an audio file URL
        final audioUrl = response['audio_file'].toString();
        print('🎵 Playing audio from URL: $audioUrl');
        
        await _audioPlayer.play(UrlSource(audioUrl));
        
        // Wait for playback to complete
        await _audioPlayer.onPlayerComplete.first;
        
      } else if (response['audio_data'] != null && 
                 response['audio_data'].toString().isNotEmpty && 
                 response['audio_data'].toString() != 'null') {
        // If we have base64 audio data in audio_data
        print('🎵 Playing audio from audio_data (base64)');
        
        final audioData = response['audio_data'].toString();
        
        // Decode base64 and save to temp file
        try {
          final bytes = base64Decode(audioData);
          final tempDir = await getTemporaryDirectory();
          final tempFile = File('${tempDir.path}/temp_response_${DateTime.now().millisecondsSinceEpoch}.wav');
          await tempFile.writeAsBytes(bytes);
          
          await _audioPlayer.play(DeviceFileSource(tempFile.path));
          await _audioPlayer.onPlayerComplete.first;
          
          // Clean up temp file
          await tempFile.delete();
          
        } catch (e) {
          print('❌ Failed to decode and play base64 audio from audio_data: $e');
          await Future.delayed(const Duration(seconds: 2));
        }
        
      } else if (response['audio_url'] != null && 
                 response['audio_url'].toString().isNotEmpty && 
                 response['audio_url'].toString() != 'null') {
        // Alternative audio URL key
        final audioUrl = response['audio_url'].toString();
        print('🎵 Playing audio from audio_url: $audioUrl');
        
        await _audioPlayer.play(UrlSource(audioUrl));
        await _audioPlayer.onPlayerComplete.first;
        
      } else {
        // No audio data available, simulate response time
        print('ℹ️ No audio response data available, simulating playback');
        print('Available response keys: ${response.keys.toList()}');
        await Future.delayed(const Duration(seconds: 2));
      }
      
      setState(() {
        _isPlayingResponse = false;
        _statusText = "Press to speak again";
      });
      
      print('✅ Voice response playback completed');
      
    } catch (e) {
      print('❌ Failed to play audio response: $e');
      setState(() {
        _isPlayingResponse = false;
        _statusText = "Press to speak again";
      });
    }
  }

  void _scrollToBottom() {
    if (_scrollController.hasClients) {
      Timer(const Duration(milliseconds: 100), () {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      });
    }
  }

  void _handleError(String error) {
    print('❌ Voice Call Error: $error');
    
    setState(() {
      _isRecording = false;
      _isProcessing = false;
      _isPlayingResponse = false;
      _statusText = "Press to try again";
    });

    _pulseController.stop();
    _waveController.stop();

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(error),
        backgroundColor: NovaColors.errorRed,
        duration: const Duration(seconds: 4),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      body: Container(
        decoration: const BoxDecoration(
          gradient: NovaColors.backgroundGradient,
        ),
        child: SafeArea(
          child: Column(
            children: [
              // Simple header
              _buildSimpleHeader(),
              
              // Central voice interface - voice button at top center
              Expanded(
                child: _buildCentralVoiceInterface(),
              ),
              
              // Fixed chat view at bottom
              _buildFixedChatView(),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSimpleHeader() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        color: NovaColors.surfaceDark.withOpacity(0.8),
        border: Border(
          bottom: BorderSide(
            color: NovaColors.accentCyan.withOpacity(0.2),
            width: 1,
          ),
        ),
      ),
      child: Row(
        children: [
          IconButton(
            icon: const Icon(Icons.arrow_back, color: Colors.white, size: 24),
            onPressed: () => Navigator.pop(context),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                const Text(
                  'NOVA Voice Assistant',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                Text(
                  _isConnected ? 'Connected' : 'Disconnected',
                  style: TextStyle(
                    color: _isConnected ? NovaColors.accentGreen : NovaColors.errorRed,
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: _getStatusColor().withOpacity(0.2),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: _getStatusColor().withOpacity(0.4),
                width: 1,
              ),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  width: 6,
                  height: 6,
                  decoration: BoxDecoration(
                    color: _getStatusColor(),
                    shape: BoxShape.circle,
                  ),
                ),
                const SizedBox(width: 6),
                Text(
                  _getCurrentStatusText(),
                  style: TextStyle(
                    color: _getStatusColor(),
                    fontSize: 11,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCentralVoiceInterface() {
    return Container(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          // Simple status text
          Text(
            _statusText,
            style: TextStyle(
              color: _getStatusColor(),
              fontSize: 18,
              fontWeight: FontWeight.w600,
              letterSpacing: 0.5,
            ),
            textAlign: TextAlign.center,
          ),
          
          const SizedBox(height: 32),
          
          // Main voice button - centered at top
          GestureDetector(
            onTap: () {
              if (_isRecording) {
                _stopVoiceCall();
              } else {
                _startVoiceCall();
              }
            },
            child: Container(
              width: 120,
              height: 120,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: RadialGradient(
                  colors: [
                    _getStatusColor().withOpacity(0.3),
                    _getStatusColor().withOpacity(0.1),
                    Colors.transparent,
                  ],
                ),
                border: Border.all(
                  color: _getStatusColor().withOpacity(0.5),
                  width: 2,
                ),
              ),
              child: Icon(
                _getMainIcon(),
                size: 48,
                color: Colors.white,
              ),
            ),
          ),
          
          const SizedBox(height: 24),
          
          // Simple voice waveform when recording
          if (_isRecording || _isProcessing)
            Container(
              height: 60,
              margin: const EdgeInsets.symmetric(horizontal: 32),
              child: NovaVoiceWaveform(
                isActive: _isRecording,
                color: _getStatusColor(),
                barCount: 15,
              ),
            ),
          
          const SizedBox(height: 32),
        ],
      ),
    );
  }

  Widget _buildEnhancedStatusDisplay() {
    VoiceStatusType statusType = VoiceStatusType.idle;
    String statusText = 'READY TO CONNECT';
    
    if (_isRecording) {
      statusType = VoiceStatusType.listening;
      statusText = 'RECORDING VOICE INPUT';
    } else if (_isProcessing) {
      statusType = VoiceStatusType.processing;
      statusText = 'PROCESSING NEURAL PATTERNS';
    } else if (_isPlayingResponse) {
      statusType = VoiceStatusType.speaking;
      statusText = 'TRANSMITTING RESPONSE';
    } else if (!_isConnected) {
      statusType = VoiceStatusType.error;
      statusText = 'CONNECTION LOST';
    }
    
    return NovaVoiceStatus(
      status: statusText,
      type: statusType,
      isAnimated: _isRecording || _isProcessing || _isPlayingResponse,
      size: 200,
    );
  }

  Widget _buildVoiceEnergyBars() {
    return Column(
      children: [
        const NovaHolographicText(
          text: 'VOICE ENERGY LEVELS',
          style: TextStyle(
            fontSize: 12,
            fontWeight: FontWeight.w600,
            letterSpacing: 1.0,
          ),
          glowColor: NovaColors.accentCyan,
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'INPUT',
                    style: NovaTextStyles.quantumText.copyWith(fontSize: 10),
                  ),
                  const SizedBox(height: 4),
                  NovaVoiceEnergyBar(
                    value: _isRecording ? 0.8 : 0.1,
                    color: NovaColors.accentGreen,
                    isAnimated: _isRecording,
                  ),
                ],
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'PROCESSING',
                    style: NovaTextStyles.quantumText.copyWith(fontSize: 10),
                  ),
                  const SizedBox(height: 4),
                  NovaVoiceEnergyBar(
                    value: _isProcessing ? 0.9 : 0.0,
                    color: NovaColors.accentPurple,
                    isAnimated: _isProcessing,
                  ),
                ],
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'OUTPUT',
                    style: NovaTextStyles.quantumText.copyWith(fontSize: 10),
                  ),
                  const SizedBox(height: 4),
                  NovaVoiceEnergyBar(
                    value: _isPlayingResponse ? 0.7 : 0.0,
                    color: NovaColors.accentOrange,
                    isAnimated: _isPlayingResponse,
                  ),
                ],
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildVoiceRecordingIndicator() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: const Color(0xFF10A37F).withOpacity(0.1),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: const Color(0xFF10A37F).withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Animated microphone icon
          AnimatedBuilder(
            animation: _pulseAnimation,
            builder: (context, child) {
              return Transform.scale(
                scale: _pulseAnimation.value,
                child: Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    color: const Color(0xFF10A37F),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.mic,
                    color: Colors.white,
                    size: 20,
                  ),
                ),
              );
            },
          ),
          
          const SizedBox(width: 16),
          
          // Recording text
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Recording in progress...',
                style: NovaTextStyles.bodyMedium.copyWith(
                  color: const Color(0xFF10A37F),
                  fontWeight: FontWeight.w600,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Press microphone to stop and send',
                style: NovaTextStyles.bodySmall.copyWith(
                  color: Colors.white.withOpacity(0.7),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildSimpleTextDisplays() {
    return Column(
      children: [
        if (_transcriptionText.isNotEmpty) ...[
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              gradient: NovaColors.cardGlowGradient,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: NovaColors.accentGreen.withOpacity(0.3),
                width: 1,
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(
                      Icons.mic,
                      size: 16,
                      color: NovaColors.accentGreen,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      'You said:',
                      style: TextStyle(
                        color: NovaColors.accentGreen,
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  _transcriptionText,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 16,
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
        ],
        
        if (_responseText.isNotEmpty) ...[
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              gradient: NovaColors.cardGlowGradient,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: NovaColors.accentPurple.withOpacity(0.3),
                width: 1,
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(
                      Icons.psychology,
                      size: 16,
                      color: NovaColors.accentPurple,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      'AI Response:',
                      style: TextStyle(
                        color: NovaColors.accentPurple,
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  _responseText,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 16,
                    height: 1.4,
                  ),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildFixedChatView() {
    return Container(
      height: 280,
      decoration: BoxDecoration(
        color: NovaColors.surfaceDark.withOpacity(0.95),
        border: Border(
          top: BorderSide(
            color: NovaColors.accentCyan.withOpacity(0.3),
            width: 1,
          ),
        ),
        borderRadius: const BorderRadius.only(
          topLeft: Radius.circular(16),
          topRight: Radius.circular(16),
        ),
      ),
      child: Column(
        children: [
          // Simple chat header
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              border: Border(
                bottom: BorderSide(
                  color: NovaColors.accentCyan.withOpacity(0.2),
                  width: 1,
                ),
              ),
            ),
            child: Row(
              children: [
                Icon(
                  Icons.chat,
                  color: NovaColors.accentCyan,
                  size: 20,
                ),
                const SizedBox(width: 8),
                const Text(
                  'Conversation',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const Spacer(),
                IconButton(
                  icon: Icon(
                    Icons.clear_all,
                    color: Colors.white.withOpacity(0.6),
                    size: 20,
                  ),
                  onPressed: () {
                    setState(() {
                      _callMessages.clear();
                    });
                  },
                ),
              ],
            ),
          ),
          
          // Messages list
          Expanded(
            child: _callMessages.isEmpty
                ? Center(
                    child: Text(
                      'Start speaking to begin conversation...',
                      style: TextStyle(
                        color: Colors.white.withOpacity(0.5),
                        fontSize: 14,
                      ),
                    ),
                  )
                : ListView.builder(
                    controller: _scrollController,
                    padding: const EdgeInsets.all(12),
                    itemCount: _callMessages.length,
                    itemBuilder: (context, index) {
                      return _buildSimpleChatMessage(_callMessages[index]);
                    },
                  ),
          ),
        ],
      ),
    );
  }

  Widget _buildSimpleChatMessage(ChatMessage message) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      child: Row(
        mainAxisAlignment: message.isUser 
            ? MainAxisAlignment.end 
            : MainAxisAlignment.start,
        children: [
          if (!message.isUser) ...[ 
            Container(
              width: 28,
              height: 28,
              decoration: BoxDecoration(
                color: NovaColors.accentPurple.withOpacity(0.2),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: NovaColors.accentPurple.withOpacity(0.5),
                  width: 1,
                ),
              ),
              child: const Icon(
                Icons.psychology,
                color: NovaColors.accentPurple,
                size: 14,
              ),
            ),
            const SizedBox(width: 8),
          ],
          
          Flexible(
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: message.isUser 
                    ? NovaColors.accentGreen.withOpacity(0.2)
                    : NovaColors.surfaceLight.withOpacity(0.3),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: message.isUser 
                      ? NovaColors.accentGreen.withOpacity(0.3)
                      : NovaColors.accentPurple.withOpacity(0.3),
                  width: 1,
                ),
              ),
              child: Text(
                message.text,
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 13,
                  height: 1.3,
                ),
              ),
            ),
          ),
          
          if (message.isUser) ...[ 
            const SizedBox(width: 8),
            Container(
              width: 28,
              height: 28,
              decoration: BoxDecoration(
                color: NovaColors.accentGreen.withOpacity(0.2),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: NovaColors.accentGreen.withOpacity(0.5),
                  width: 1,
                ),
              ),
              child: const Icon(
                Icons.person,
                color: NovaColors.accentGreen,
                size: 14,
              ),
            ),
          ],
        ],
      ),
    );
  }

  // Helper methods for simplified interface
  Color _getStatusColor() {
    if (_isRecording) return NovaColors.accentGreen;
    if (_isProcessing) return NovaColors.accentPurple;
    if (_isPlayingResponse) return NovaColors.accentOrange;
    return NovaColors.accentCyan;
  }

  String _getCurrentStatusText() {
    if (_isRecording) return 'Recording';
    if (_isProcessing) return 'Processing';
    if (_isPlayingResponse) return 'Playing';
    return 'Ready';
  }

  IconData _getMainIcon() {
    if (_isProcessing) return Icons.sync;
    if (_isPlayingResponse) return Icons.volume_up;
    if (_isRecording) return Icons.stop;
    return Icons.mic;
  }

  Widget _buildSimpleControlButton({
    required IconData icon,
    required String label,
    required bool isActive,
  }) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            color: isActive 
                ? NovaColors.accentCyan.withOpacity(0.2)
                : Colors.white.withOpacity(0.1),
            borderRadius: BorderRadius.circular(24),
            border: Border.all(
              color: isActive 
                  ? NovaColors.accentCyan.withOpacity(0.5)
                  : Colors.white.withOpacity(0.2),
              width: 1,
            ),
          ),
          child: Icon(
            icon,
            color: isActive ? NovaColors.accentCyan : Colors.white.withOpacity(0.6),
            size: 20,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          label,
          style: TextStyle(
            color: isActive ? NovaColors.accentCyan : Colors.white.withOpacity(0.6),
            fontSize: 11,
            fontWeight: FontWeight.w500,
          ),
        ),
      ],
    );
  }
}