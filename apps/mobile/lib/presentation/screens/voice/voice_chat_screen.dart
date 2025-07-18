import 'dart:typed_data';
import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/chat_message.dart';
import '../../../data/models/conversation_model.dart';
import '../../../data/services/real_api_service.dart';
import '../../../data/services/modern_platform_voice_service.dart';
import '../../../data/services/voice_settings_service.dart';
import '../../../data/services/auth_service.dart';
import '../../../data/services/conversation_service.dart';
import '../../../utils/audio_validation_exception.dart';
import '../../providers/conversation_provider.dart';
import '../../../app/router/app_router.dart';
import 'dart:math' as math;
import 'package:logger/logger.dart';
import 'voice_call_screen.dart';
import 'voice_settings_screen.dart';

class VoiceChatScreen extends StatefulWidget {
  const VoiceChatScreen({super.key});

  @override
  State<VoiceChatScreen> createState() => _VoiceChatScreenState();
}

class _VoiceChatScreenState extends State<VoiceChatScreen>
    with TickerProviderStateMixin {
  final List<ChatMessage> _messages = [];
  final TextEditingController _textController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final RealApiService _apiService = RealApiService();
  final ModernPlatformVoiceService _voiceService = ModernPlatformVoiceService();
  final VoiceSettingsService _voiceSettingsService = VoiceSettingsService();
  final Logger _logger = Logger();
  
  // Conversation management
  String? _currentConversationId;
  bool _isNewConversation = true;
  
  bool _isRecording = false; // Changed from _isListening to _isRecording for press-to-record
  bool _isThinking = false;
  bool _isConnected = false;
  bool _isVoiceHealthy = false;
  Map<String, dynamic>? _voiceCapabilities;
  String _currentVoice = 'Alloy'; // Default voice display name
  
  // Chat mode: always audio-to-text (no voice responses)
  // Voice input is optional for sending messages
  
  // Animation controllers for ChatGPT-style animations
  late AnimationController _pulseController;
  late AnimationController _voiceWaveController;
  late Animation<double> _pulseAnimation;
  late Animation<double> _voiceWaveAnimation;
  bool _showTextInput = false;
  bool _loadingMessages = false;

  @override
  void initState() {
    super.initState();
    
    // Add text controller listener to update UI when text changes
    _textController.addListener(() {
      setState(() {
        // UI will rebuild when text changes
      });
    });
    
    // Load existing conversation if available
    _loadCurrentConversation();
    
    // Load all conversations from API
    _loadAllConversations();
    
    // Initialize animations with optimized durations
    _pulseController = AnimationController(
      duration: const Duration(milliseconds: 1200), // Slightly faster
      vsync: this,
    );
    
    _voiceWaveController = AnimationController(
      duration: const Duration(milliseconds: 800), // Faster wave animation
      vsync: this,
    );
    
    _pulseAnimation = Tween<double>(
      begin: 1.0,
      end: 1.1, // Slightly less dramatic scaling
    ).animate(CurvedAnimation(
      parent: _pulseController,
      curve: Curves.easeInOut,
    ));
    
    _voiceWaveAnimation = Tween<double>(
      begin: 0.0,
      end: 1.0,
    ).animate(CurvedAnimation(
      parent: _voiceWaveController,
      curve: Curves.easeInOut,
    ));
    
    // Initialize services and check backend connection
    _initializeServices();
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _voiceWaveController.dispose();
    _textController.dispose();
    _scrollController.dispose();
    _voiceService.dispose();
    super.dispose();
  }

  Future<void> _initializeServices() async {
    await _initializeVoiceService();
    await _testBackendConnection();
    await _loadCapabilities();
    await _loadCurrentVoice();
  }

  Future<void> _testBackendConnection() async {
    try {
      print('🔗 Testing backend connection...');
      final isHealthy = await _apiService.checkHealth();
      final isVoiceHealthy = await _apiService.checkVoiceHealth();
      if (mounted) {
        setState(() {
          _isConnected = isHealthy;
          _isVoiceHealthy = isVoiceHealthy;
        });
      }
      print('✅ Backend connection: $_isConnected, Voice health: $_isVoiceHealthy');
    } catch (e) {
      print('❌ Backend connection test failed: $e');
      if (mounted) {
        setState(() {
          _isConnected = false;
          _isVoiceHealthy = false;
        });
      }
    }
  }

  Future<void> _initializeVoiceService() async {
    try {
      print('🎤 Initializing modern voice service...');
      await _voiceService.initialize();
      print('✅ Modern voice service initialized successfully');
    } catch (e) {
      print('❌ Failed to initialize modern voice service: $e');
    }
  }

  Future<void> _loadCapabilities() async {
    try {
      _voiceCapabilities = await _apiService.getAICapabilities();
      print('✅ AI capabilities loaded: voice=${_voiceCapabilities?['voice_processing']}');
    } catch (e) {
      print('❌ Failed to load capabilities: $e');
      _logger.w('Capabilities loading failed, but continuing with limited features');
    }
  }

  Future<void> _loadCurrentVoice() async {
    try {
      final selectedVoice = await _voiceSettingsService.getSelectedVoice();
      if (mounted) {
        setState(() {
          _currentVoice = selectedVoice.name;
        });
      }
      print('✅ Current voice loaded: ${selectedVoice.name} (${selectedVoice.id})');
    } catch (e) {
      print('❌ Failed to load current voice: $e');
      // Keep default voice name
    }
  }

  void _sendTextMessage() async {
    final text = _textController.text.trim();
    if (text.isEmpty) return;
    
    if (!_isConnected) {
      _showError('Not connected to backend service');
      return;
    }
    
    // Add user message
    if (mounted) {
      setState(() {
        _messages.add(ChatMessage(
          text: text,
          isUser: true,
          timestamp: DateTime.now(),
        ));
        _isThinking = true;
      });
    }
    
    _textController.clear();
    _scrollToBottom();
    
    try {
      // Send to API
      final response = await _apiService.sendTextQuery(
        query: text,
        queryType: 'analytics',
      );
      
      String aiResponse = 'AI response received';
      if (response['response'] != null) {
        aiResponse = response['response'].toString();
      }
      
      if (mounted) {
        setState(() {
          _messages.add(ChatMessage(
            text: aiResponse,
            isUser: false,
            timestamp: DateTime.now(),
          ));
          _isThinking = false;
        });
      }
      
      _scrollToBottom();
      print('✅ AI response added to chat');
      
    } catch (e) {
      print('❌ Error sending text message: $e');
      if (mounted) {
        setState(() {
          _messages.add(ChatMessage(
            text: 'Sorry, I encountered an error processing your message: ${e.toString()}. Please try again.',
            isUser: false,
            timestamp: DateTime.now(),
          ));
          _isThinking = false;
        });
      }
      _scrollToBottom();
    }
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: NovaColors.errorRed,
        duration: const Duration(seconds: 4),
      ),
    );
  }

  void _showAudioValidationError(AudioValidationException error) {
    // Show a more detailed error dialog for audio validation issues
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Row(
            children: [
              Icon(Icons.mic_off, color: NovaColors.errorRed),
              const SizedBox(width: 8),
              const Text('Recording Issue'),
            ],
          ),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                error.userMessage,
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
              ),
              if (error.suggestions.isNotEmpty) ...[
                const SizedBox(height: 16),
                const Text(
                  'How to fix:',
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 8),
                ...error.suggestions.map((suggestion) => Padding(
                  padding: const EdgeInsets.only(bottom: 4),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('• ', style: TextStyle(fontWeight: FontWeight.bold)),
                      Expanded(child: Text(suggestion)),
                    ],
                  ),
                )),
              ],
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('OK'),
            ),
          ],
        );
      },
    );
  }

  void _toggleVoiceRecording() async {
    // Don't allow voice recording if there's text in the field
    if (_textController.text.trim().isNotEmpty) {
      return;
    }
    
    if (_isRecording) {
      // Stop recording and process
      await _stopVoiceRecording();
    } else {
      // Start recording
      await _startVoiceRecording();
    }
  }

  Future<void> _startVoiceRecording() async {
    if (_isRecording) return;

    try {
      print('🎤 Starting voice recording (press-to-start)...');
      
      // Start animations
      _pulseController.repeat(reverse: true);
      _voiceWaveController.repeat(reverse: true);
      
      // Haptic feedback
      HapticFeedback.lightImpact();
      
      if (mounted) {
        setState(() {
          _isRecording = true;
          _showTextInput = false;
        });
      }
      
      // For platforms without real recording, just show the recording state
      if (!_voiceService.supportsRealRecording) {
        print('📱 Voice simulation mode - press again to stop');
      } else {
        await _voiceService.startRecording();
        print('✅ Modern voice recording started - press button again to stop and send');
        
        // Auto-stop after maximum recording time (60 seconds to allow longer recordings)
        Future.delayed(const Duration(seconds: 60), () {
          if (_isRecording) {
            print('⏰ Auto-stopping recording after 60 seconds');
            _stopVoiceRecording();
          }
        });
      }
    } catch (e) {
      print('❌ Failed to start voice recording: $e');
      _pulseController.stop();
      _voiceWaveController.stop();
      if (mounted) {
        setState(() {
          _isRecording = false;
        });
      }
      
      // Handle AudioValidationException specifically
      if (e.toString().contains('AudioValidationException')) {
        _showError('Recording setup failed: Please check microphone permissions');
      } else {
        _showError('Voice recording failed: ${e.toString()}');
      }
    }
  }

  Future<void> _stopVoiceRecording() async {
    if (!_isRecording) return;
    
    try {
      print('🛑 Stopping voice recording (press-to-stop)...');
      
      // Stop animations
      _pulseController.stop();
      _voiceWaveController.stop();
      
      // Haptic feedback
      HapticFeedback.mediumImpact();
      
      if (mounted) {
        setState(() {
          _isRecording = false;
          _isThinking = true;
        });
      }
      
      // Get recording duration for logging
      final duration = _voiceService.recordingDuration;
      print('⏱️ Recording duration: ${duration?.inSeconds ?? 0}s');
      
      // Try to get audio data from modern service
      final audioData = await _voiceService.stopRecording();
      
      if (_voiceService.supportsRealRecording && audioData != null && audioData.isNotEmpty) {
        print('✅ Modern voice recording completed. Processing ${audioData.length} bytes...');
        
        // Chat mode: always audio-to-text (no voice responses)
        print('💬 Processing in audio-to-text chat mode');
        await _processModernAudioToChatText(audioData);
      } else {
        // For desktop simulation or no audio
        print('📱 Processing text simulation (desktop/no audio)...');
        await _processSimulatedTextInput();
      }
    } on AudioValidationException catch (e) {
      print('❌ Audio validation failed: ${e.userMessage}');
      print('   Technical details: ${e.technicalDetails}');
      
      _pulseController.stop();
      _voiceWaveController.stop();
      if (mounted) {
        setState(() {
          _isRecording = false;
          _isThinking = false;
        });
      }
      
      // Show detailed error dialog for audio validation issues
      _showAudioValidationError(e);
      
    } catch (e) {
      print('❌ Failed to process voice recording: $e');
      _pulseController.stop();
      _voiceWaveController.stop();
      if (mounted) {
        setState(() {
          _isRecording = false;
          _isThinking = false;
        });
      }
      _showError('Failed to process voice recording: ${e.toString()}');
    }
  }

  // Voice-to-voice processing method removed - only chat mode (audio-to-text) is supported

  /// Add message to chat and save to conversation
  Future<void> _addMessage(String text, bool isUser, {bool skipConversationSave = false}) async {
    if (mounted) {
      setState(() {
        _messages.add(ChatMessage(
          text: text,
          isUser: isUser,
          timestamp: DateTime.now(),
        ));
      });
    }
    
    // Save message to conversation (skip for audio responses that are already processed)
    if (!skipConversationSave) {
      await _saveMessageToConversation(text, isUser);
    }
    
    _scrollToBottom();
  }

  /// Process audio input for modern chat mode (text response only)
  Future<void> _processModernAudioToChatText(Uint8List audioData) async {
    try {
      print('🧠 Processing modern audio input for chat text response...');
      
      // Get user email for conversation management
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Use audio-to-text service to get ONLY the transcription
      final voiceResponse = await _voiceService.audioToTextConversation(
        audioData: audioData,
        queryType: 'analytics',
      );
      
      print('📨 Received audio-to-text response from FastAPI');
      print('Response keys: ${voiceResponse.keys}');
      
      // Extract transcription only
      String transcription = 'Audio message';
      if (voiceResponse['transcribed_text'] != null) {
        transcription = voiceResponse['transcribed_text'].toString();
      } else if (voiceResponse['transcription'] != null) {
        transcription = voiceResponse['transcription'].toString();
      }
      
      print('✅ Transcription extracted: $transcription');
      
      // Now process the transcription like a regular text message
      // This will handle conversation management and get AI response
      await _processTranscriptionAsTextMessage(transcription);
      
      if (mounted) {
        setState(() {
          _isThinking = false;
        });
      }
      
      print('✅ Audio-to-text chat response completed');
      
    } catch (e) {
      print('❌ Error processing audio for chat: $e');
      await _addMessage('Sorry, I had trouble processing your audio message: ${e.toString()}. Please try again.', false, skipConversationSave: true);
      if (mounted) {
        setState(() {
          _isThinking = false;
        });
      }
    }
  }
  
  /// Process transcription as a regular text message
  Future<void> _processTranscriptionAsTextMessage(String transcription) async {
    try {
      if (!mounted) return;
      
      // Add user message to chat
      setState(() {
        _messages.add(ChatMessage(
          text: transcription,
          isUser: true,
          timestamp: DateTime.now(),
        ));
        _isThinking = true;
      });
      
      _scrollToBottom();
      
      // Process like a regular text message
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      final conversationService = ConversationService();
      final response = await conversationService.sendMessage(
        userEmail: userEmail,
        message: transcription,
        conversationId: _currentConversationId,
      );
      
      // Update conversation ID if new conversation was created
      if (_currentConversationId == null) {
        final conversationId = response['conversation_id'] as String?;
        if (conversationId != null) {
          _currentConversationId = conversationId;
          _isNewConversation = false;
          print('✅ Created new conversation from transcription: $conversationId');
        }
      }
      
      // Extract AI response
      String aiResponse = 'AI response received';
      if (response['response'] != null) {
        aiResponse = response['response'].toString();
      } else if (response['ai_response'] != null) {
        aiResponse = response['ai_response'].toString();
      } else if (response['message'] != null) {
        aiResponse = response['message'].toString();
      }
      
      // Add AI response to chat
      if (mounted) {
        setState(() {
          _messages.add(ChatMessage(
            text: aiResponse,
            isUser: false,
            timestamp: DateTime.now(),
          ));
          _isThinking = false;
        });
      }
      
      _scrollToBottom();
      print('✅ Transcription processed as text message');
      
    } catch (e) {
      print('❌ Error processing transcription as text: $e');
      if (mounted) {
        setState(() {
          _messages.add(ChatMessage(
            text: 'Sorry, I encountered an error processing your message: ${e.toString()}. Please try again.',
            isUser: false,
            timestamp: DateTime.now(),
          ));
          _isThinking = false;
        });
        _scrollToBottom();
      }
    }
  }

  /// Load current conversation from provider
  Future<void> _loadCurrentConversation() async {
    if (!mounted) return;
    final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
    final currentConversation = conversationProvider.currentConversation;
    
    if (currentConversation != null) {
      _currentConversationId = currentConversation.id;
      _isNewConversation = false;
      
      // Load messages from conversation
      if (mounted) {
        setState(() {
          _messages.clear();
          _messages.addAll(currentConversation.messages.map((msg) => ChatMessage(
            text: msg.text,
            isUser: msg.isUser,
            timestamp: msg.timestamp,
          )));
        });
      }
      
      _logger.i('✅ Loaded existing conversation: ${currentConversation.title}');
    } else {
      _logger.i('📝 Starting new conversation');
      _isNewConversation = true;
    }
  }
  
  /// Load all conversations from API
  Future<void> _loadAllConversations() async {
    try {
      if (!mounted) return;
      final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
      await conversationProvider.loadConversations();
      _logger.i('✅ Loaded all conversations from API');
    } catch (e) {
      _logger.e('❌ Failed to load conversations: $e');
    }
  }
  
  /// Create new conversation when first message is sent
  Future<void> _createNewConversation(String firstMessage) async {
    if (_currentConversationId != null) return;
    
    try {
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Send message using text-query endpoint (creates conversation automatically)
      final conversationService = ConversationService();
      final response = await conversationService.sendMessage(
        userEmail: userEmail,
        message: firstMessage,
        conversationId: null, // No conversation ID = new conversation
      );
      
      // Extract conversation ID from response
      final conversationId = response['conversation_id'] as String?;
      if (conversationId != null) {
        _currentConversationId = conversationId;
        _isNewConversation = false;
        _logger.i('✅ Created new conversation: $conversationId');
        
        // Refresh conversations list
        if (mounted) {
          final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
          await conversationProvider.loadConversations();
        }
      }
    } catch (e) {
      _logger.e('❌ Failed to create conversation: $e');
    }
  }
  
  /// Continue existing conversation with new message
  Future<void> _continueConversation(String message) async {
    if (_currentConversationId == null) return;
    
    try {
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Send message using text-query endpoint (continues conversation)
      final conversationService = ConversationService();
      final response = await conversationService.sendMessage(
        userEmail: userEmail,
        message: message,
        conversationId: _currentConversationId, // Include conversation ID to continue
      );
      
      _logger.i('✅ Continued conversation: $_currentConversationId');
      // The AI response should be handled by the API and loaded separately
    } catch (e) {
      _logger.e('❌ Failed to continue conversation: $e');
    }
  }
  
  /// Create new conversation and get AI response
  Future<void> _createNewConversationWithResponse(String userMessage) async {
    try {
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Send message using text-query endpoint (creates conversation automatically)
      final conversationService = ConversationService();
      final response = await conversationService.sendMessage(
        userEmail: userEmail,
        message: userMessage,
        conversationId: null, // No conversation ID = new conversation
      );

      // Extract conversation ID from response
      final conversationId = response['conversation_id'] as String?;
      if (conversationId != null) {
        _currentConversationId = conversationId;
        _isNewConversation = false;
        _logger.i('✅ Created new conversation: $conversationId');

        // Refresh conversations list
        if (mounted) {
          final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
          await conversationProvider.loadConversations();
        }
      }

      // Extract AI response from API response
      String aiResponse = 'AI response received';
      if (response['response'] != null) {
        aiResponse = response['response'].toString();
      } else if (response['ai_response'] != null) {
        aiResponse = response['ai_response'].toString();
      } else if (response['message'] != null) {
        aiResponse = response['message'].toString();
      }
      
      // Add AI response to chat
      await _addMessage(aiResponse, false);
      
      _logger.i('✅ Added AI response to chat');
    } catch (e) {
      _logger.e('❌ Failed to create conversation with response: $e');
      await _addMessage('Sorry, I encountered an error creating the conversation. Please try again.', false);
    }
  }
  
  /// Continue existing conversation and get AI response
  Future<void> _continueConversationWithResponse(String userMessage) async {
    try {
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Send message using text-query endpoint (continues conversation)
      final conversationService = ConversationService();
      final response = await conversationService.sendMessage(
        userEmail: userEmail,
        message: userMessage,
        conversationId: _currentConversationId, // Include conversation ID to continue
      );

      // Extract AI response from API response
      String aiResponse = 'AI response received';
      if (response['response'] != null) {
        aiResponse = response['response'].toString();
      } else if (response['ai_response'] != null) {
        aiResponse = response['ai_response'].toString();
      } else if (response['message'] != null) {
        aiResponse = response['message'].toString();
      }
      
      // Add AI response to chat
      await _addMessage(aiResponse, false);
      
      _logger.i('✅ Continued conversation and added AI response');
    } catch (e) {
      _logger.e('❌ Failed to continue conversation with response: $e');
      await _addMessage('Sorry, I encountered an error processing your message. Please try again.', false);
    }
  }
  
  /// Save message to current conversation
  Future<void> _saveMessageToConversation(String text, bool isUser) async {
    if (isUser) {
      // Process user message and get AI response
      if (_currentConversationId == null && _isNewConversation) {
        // Create new conversation with the user message
        await _createNewConversationWithResponse(text);
      } else if (_currentConversationId != null) {
        // Continue existing conversation
        await _continueConversationWithResponse(text);
      }
    }
    
    try {
      if (!mounted) return;
      final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
      await conversationProvider.addMessageToCurrentConversation(
        text: text,
        isUser: isUser,
        type: MessageType.text,
      );
    } catch (e) {
      _logger.e('❌ Failed to save message: $e');
    }
  }
  
  /// Generate conversation title from first message
  String _generateConversationTitle(String firstMessage) {
    if (firstMessage.length <= 30) {
      return firstMessage;
    }
    return '${firstMessage.substring(0, 30)}...';
  }

  /// Process simulated voice input for desktop/fallback
  // Simulated voice input method removed - only chat mode (audio-to-text) is supported

  /// Process simulated text input for desktop/fallback
  Future<void> _processSimulatedTextInput() async {
    try {
      print('🧠 Processing simulated text input...');
      
      // Add simulated user message
      await _addMessage('Audio message (simulation)', true);
      
      // Add simulated AI response
      await _addMessage('I received your audio message. Audio-to-text processing is fully available on mobile devices with microphone access.', false);
      
      if (mounted) {
        setState(() {
          _isThinking = false;
        });
      }
      
      print('✅ Simulated text conversation completed');
      
    } catch (e) {
      print('❌ Error in text simulation: $e');
      if (mounted) {
        setState(() {
          _isThinking = false;
        });
      }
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

  void _startNewChat() {
    if (mounted) {
      setState(() {
        _messages.clear();
        _currentConversationId = null;
        _isNewConversation = true;
      });
    }
    _logger.i('🆕 Started new chat - conversation will be created when first message is sent');
    Navigator.of(context).pop(); // Close drawer
  }

  void _loadConversation(String conversationId) async {
    try {
      if (!mounted) return;
      final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
      
      // First, load the basic conversation info
      await conversationProvider.selectConversation(conversationId);
      
      // Then load the actual messages from the API
      await _loadConversationMessages(conversationId);
      
    } catch (e) {
      _showError('Failed to load conversation: $e');
    }
    
    Navigator.of(context).pop(); // Close drawer
  }

  /// Load messages for a specific conversation
  Future<void> _loadConversationMessages(String conversationId) async {
    if (mounted) {
      setState(() {
        _loadingMessages = true;
      });
    }
    
    try {
      _logger.i('📨 Loading messages for conversation: $conversationId');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Load messages from API
      final conversationService = ConversationService();
      final messages = await conversationService.getConversationMessages(conversationId, userEmail);
      
      if (mounted) {
        setState(() {
          _currentConversationId = conversationId;
          _isNewConversation = false;
          _messages.clear();
          
          // Convert ConversationMessage to ChatMessage
          _messages.addAll(messages.map((msg) => ChatMessage(
            text: msg.text,
            isUser: msg.isUser,
            timestamp: msg.timestamp,
          )));
        });
      }
      
      _logger.i('✅ Loaded ${messages.length} messages for conversation: $conversationId');
      
    } catch (e) {
      _logger.e('❌ Failed to load conversation messages: $e');
      _showError('Failed to load conversation messages: $e');
    } finally {
      if (mounted) {
        setState(() {
          _loadingMessages = false;
        });
      }
    }
  }

  void _deleteConversation(String conversationId) {
    if (!mounted) return;
    final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
    conversationProvider.deleteConversation(conversationId);
    
    // If we're deleting the current conversation, start a new one
    if (_currentConversationId == conversationId) {
      _startNewChat();
    }
  }

  void _showEditTitleDialog(dynamic conversation) {
    final TextEditingController titleController = TextEditingController(text: conversation.title);
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF21262D),
        title: const Text(
          'Edit Conversation Title',
          style: TextStyle(color: Colors.white),
        ),
        content: TextField(
          controller: titleController,
          style: const TextStyle(color: Colors.white),
          decoration: InputDecoration(
            hintText: 'Enter new title...',
            hintStyle: TextStyle(color: Colors.white.withOpacity(0.5)),
            border: OutlineInputBorder(
              borderSide: BorderSide(color: Colors.white.withOpacity(0.3)),
              borderRadius: BorderRadius.circular(8),
            ),
            focusedBorder: OutlineInputBorder(
              borderSide: const BorderSide(color: Color(0xFF10A37F)),
              borderRadius: BorderRadius.circular(8),
            ),
            enabledBorder: OutlineInputBorder(
              borderSide: BorderSide(color: Colors.white.withOpacity(0.3)),
              borderRadius: BorderRadius.circular(8),
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () {
              titleController.dispose();
              Navigator.of(context).pop();
            },
            child: const Text(
              'Cancel',
              style: TextStyle(color: Colors.white70),
            ),
          ),
          ElevatedButton(
            onPressed: () async {
              final newTitle = titleController.text.trim();
              titleController.dispose(); // Dispose immediately after getting the value
              
              if (newTitle.isNotEmpty && newTitle != conversation.title) {
                Navigator.of(context).pop();
                
                // Add a small delay to ensure dialog is fully closed
                await Future.delayed(const Duration(milliseconds: 150));
                
                try {
                  if (mounted) {
                    final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
                    await conversationProvider.updateConversationTitle(conversation.id, newTitle);
                  }
                } catch (e) {
                  print('❌ Failed to update title: $e');
                }
              } else {
                Navigator.of(context).pop();
              }
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF10A37F),
            ),
            child: const Text(
              'Save',
              style: TextStyle(color: Colors.white),
            ),
          ),
        ],
      ),
    );
  }

  String _formatTimestamp(DateTime timestamp) {
    final now = DateTime.now();
    final difference = now.difference(timestamp);
    
    if (difference.inMinutes < 1) {
      return 'Just now';
    } else if (difference.inMinutes < 60) {
      return '${difference.inMinutes}m ago';
    } else if (difference.inHours < 24) {
      return '${difference.inHours}h ago';
    } else if (difference.inDays < 7) {
      return '${difference.inDays}d ago';
    } else {
      return '${timestamp.day}/${timestamp.month}/${timestamp.year}';
    }
  }

  void _handleLogout() {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          backgroundColor: const Color(0xFF21262D),
          title: const Text(
            'Logout',
            style: TextStyle(color: Colors.white),
          ),
          content: const Text(
            'Are you sure you want to logout?',
            style: TextStyle(color: Colors.white70),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text(
                'Cancel',
                style: TextStyle(color: Colors.white70),
              ),
            ),
            ElevatedButton(
              onPressed: () {
                Navigator.of(context).pop(); // Close dialog
                Navigator.of(context).pop(); // Close drawer
                // Clear all data and restart app
                _performLogout();
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF7C3AED),
              ),
              child: const Text(
                'Logout',
                style: TextStyle(color: Colors.white),
              ),
            ),
          ],
        );
      },
    );
  }

  void _performLogout() async {
    try {
      // Clear current conversation
      if (mounted) {
        setState(() {
          _messages.clear();
          _currentConversationId = null;
          _isNewConversation = true;
        });
      }
      
      // Clear conversation provider data
      if (mounted) {
        final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
        conversationProvider.clearAllConversations();
      }
      
      // Clear authentication tokens and logout from AuthService
      await AuthService().logout();
      
      // Navigate to login screen using the router helper
      if (mounted) {
        await AppRouter.logout(context);
      }
    } catch (e) {
      _showError('Logout failed: $e');
    }
  }

  Widget _buildChatSidebar() {
    return Drawer(
      backgroundColor: NovaColors.backgroundDark,
      width: MediaQuery.of(context).size.width * 0.85,
      child: Container(
        decoration: const BoxDecoration(
          gradient: NovaColors.backgroundGradient,
        ),
        child: SafeArea(
          child: Column(
            children: [
              // Enhanced Sidebar Header with NOVA branding
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  gradient: NovaColors.cardGlowGradient,
                  border: Border(
                    bottom: BorderSide(
                      color: NovaColors.accentCyan.withOpacity(0.2),
                      width: 1,
                    ),
                  ),
                  boxShadow: [
                    BoxShadow(
                      color: NovaColors.accentCyan.withOpacity(0.1),
                      blurRadius: 8,
                      offset: const Offset(0, 2),
                    ),
                  ],
                ),
                child: Row(
                  children: [
                    // NOVA TECH Logo with glow effect
                    Container(
                      width: 40,
                      height: 40,
                      decoration: BoxDecoration(
                        gradient: NovaColors.primaryGradient,
                        borderRadius: BorderRadius.circular(20),
                        border: Border.all(
                          color: NovaColors.accentCyan.withOpacity(0.3),
                          width: 1,
                        ),
                        boxShadow: [
                          BoxShadow(
                            color: NovaColors.accentCyan.withOpacity(0.4),
                            blurRadius: 12,
                            spreadRadius: 2,
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.psychology,
                        color: Colors.white,
                        size: 20,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'NOVA TECH',
                            style: NovaTextStyles.neonGlow.copyWith(
                              fontSize: 18,
                              fontWeight: FontWeight.w700,
                              letterSpacing: 1.2,
                            ),
                          ),
                          Text(
                            'Neural Interface',
                            style: TextStyle(
                              color: NovaColors.accentCyan.withOpacity(0.8),
                              fontSize: 12,
                              fontWeight: FontWeight.w500,
                              letterSpacing: 0.5,
                            ),
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      icon: Container(
                        width: 32,
                        height: 32,
                        decoration: BoxDecoration(
                          color: Colors.white.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(
                            color: Colors.white.withOpacity(0.2),
                            width: 1,
                          ),
                        ),
                        child: const Icon(
                          Icons.close,
                          color: Colors.white,
                          size: 16,
                        ),
                      ),
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ],
                ),
              ),
              
              // Enhanced New Chat Button with NOVA styling
              Container(
                margin: const EdgeInsets.all(16),
                child: SizedBox(
                  width: double.infinity,
                  child: Container(
                    decoration: BoxDecoration(
                      gradient: NovaColors.quantumGradient,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: NovaColors.accentGreen.withOpacity(0.3),
                        width: 1,
                      ),
                      boxShadow: [
                        BoxShadow(
                          color: NovaColors.accentGreen.withOpacity(0.2),
                          blurRadius: 8,
                          spreadRadius: 0,
                        ),
                      ],
                    ),
                    child: ElevatedButton.icon(
                      onPressed: _startNewChat,
                      icon: const Icon(Icons.add_circle_outline, color: Colors.white, size: 20),
                      label: Text(
                        'New Chat',
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          letterSpacing: 0.5,
                        ),
                      ),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.transparent,
                        shadowColor: Colors.transparent,
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              
              // Conversations List
              Expanded(
                child: Consumer<ConversationProvider>(
                  builder: (context, provider, child) {
                    if (provider.isLoading) {
                      return const Center(
                        child: CircularProgressIndicator(
                          valueColor: AlwaysStoppedAnimation<Color>(NovaColors.accentCyan),
                        ),
                      );
                    }
                    
                    if (provider.conversations.isEmpty) {
                      return Center(
                        child: Padding(
                          padding: const EdgeInsets.all(20),
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(
                                Icons.chat_bubble_outline,
                                size: 48,
                                color: Colors.white.withOpacity(0.3),
                              ),
                              const SizedBox(height: 16),
                              Text(
                                'No Neural Links Yet',
                                style: TextStyle(
                                  color: Colors.white.withOpacity(0.6),
                                  fontSize: 16,
                                  fontWeight: FontWeight.w500,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                'Start a conversation to begin',
                                style: TextStyle(
                                  color: Colors.white.withOpacity(0.4),
                                  fontSize: 14,
                                ),
                                textAlign: TextAlign.center,
                              ),
                            ],
                          ),
                        ),
                      );
                    }
                    
                    return ListView.builder(
                      padding: const EdgeInsets.symmetric(horizontal: 8),
                      itemCount: provider.conversations.length,
                      itemBuilder: (context, index) {
                        final conversation = provider.conversations[index];
                        final isCurrentConversation = _currentConversationId == conversation.id;
                        
                        return Container(
                          margin: const EdgeInsets.symmetric(vertical: 4),
                          decoration: BoxDecoration(
                            gradient: isCurrentConversation 
                                ? NovaColors.quantumGradient
                                : null,
                            color: isCurrentConversation 
                                ? null 
                                : Colors.white.withOpacity(0.05),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(
                              color: isCurrentConversation 
                                  ? NovaColors.accentGreen.withOpacity(0.4)
                                  : Colors.white.withOpacity(0.1),
                              width: 1,
                            ),
                          ),
                          child: ListTile(
                            contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                            leading: Container(
                              width: 40,
                              height: 40,
                              decoration: BoxDecoration(
                                gradient: isCurrentConversation 
                                    ? NovaColors.primaryGradient
                                    : LinearGradient(
                                        colors: [
                                          Colors.white.withOpacity(0.1),
                                          Colors.white.withOpacity(0.05),
                                        ],
                                      ),
                                borderRadius: BorderRadius.circular(20),
                                border: Border.all(
                                  color: isCurrentConversation 
                                      ? NovaColors.accentCyan.withOpacity(0.4)
                                      : Colors.white.withOpacity(0.2),
                                  width: 1,
                                ),
                              ),
                              child: Icon(
                                Icons.chat_bubble,
                                color: isCurrentConversation 
                                    ? Colors.white
                                    : Colors.white.withOpacity(0.6),
                                size: 20,
                              ),
                            ),
                            title: Text(
                              conversation.title,
                              style: TextStyle(
                                color: isCurrentConversation 
                                    ? Colors.white
                                    : Colors.white.withOpacity(0.9),
                                fontSize: 14,
                                fontWeight: isCurrentConversation 
                                    ? FontWeight.w600 
                                    : FontWeight.w500,
                              ),
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                            ),
                            subtitle: Text(
                              _formatTimestamp(conversation.timestamp),
                              style: TextStyle(
                                color: isCurrentConversation 
                                    ? Colors.white.withOpacity(0.8)
                                    : Colors.white.withOpacity(0.5),
                                fontSize: 12,
                              ),
                            ),
                            trailing: PopupMenuButton<String>(
                              icon: Icon(
                                Icons.more_vert,
                                color: Colors.white.withOpacity(0.6),
                                size: 20,
                              ),
                              color: NovaColors.surfaceDark,
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12),
                                side: BorderSide(
                                  color: Colors.white.withOpacity(0.1),
                                  width: 1,
                                ),
                              ),
                              onSelected: (value) {
                                if (value == 'delete') {
                                  _deleteConversation(conversation.id);
                                } else if (value == 'edit') {
                                  _showEditTitleDialog(conversation);
                                }
                              },
                              itemBuilder: (context) => [
                                PopupMenuItem(
                                  value: 'edit',
                                  child: Row(
                                    children: [
                                      Icon(Icons.edit, color: Colors.white.withOpacity(0.8), size: 18),
                                      const SizedBox(width: 12),
                                      Text(
                                        'Edit Title',
                                        style: TextStyle(color: Colors.white.withOpacity(0.9)),
                                      ),
                                    ],
                                  ),
                                ),
                                PopupMenuItem(
                                  value: 'delete',
                                  child: Row(
                                    children: [
                                      Icon(Icons.delete, color: Colors.red.withOpacity(0.8), size: 18),
                                      const SizedBox(width: 12),
                                      Text(
                                        'Delete',
                                        style: TextStyle(color: Colors.red.withOpacity(0.9)),
                                      ),
                                    ],
                                  ),
                                ),
                              ],
                            ),
                            onTap: () => _loadConversation(conversation.id),
                          ),
                        );
                      },
                    );
                  },
                ),
              ),
              
              // Logout Section
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  border: Border(
                    top: BorderSide(
                      color: Colors.white.withOpacity(0.1),
                      width: 1,
                    ),
                  ),
                ),
                child: SizedBox(
                  width: double.infinity,
                  child: ElevatedButton.icon(
                    onPressed: _handleLogout,
                    icon: const Icon(Icons.logout, color: Colors.white, size: 20),
                    label: Text(
                      'Disconnect Neural Link',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                        letterSpacing: 0.5,
                      ),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.red.withOpacity(0.2),
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      drawer: _buildChatSidebar(),
      appBar: AppBar(
        backgroundColor: NovaColors.surfaceDark,
        elevation: 0,
        flexibleSpace: Container(
          decoration: const BoxDecoration(
            gradient: NovaColors.cardGlowGradient,
          ),
        ),
        leading: Builder(
          builder: (context) => IconButton(
            icon: const Icon(Icons.menu, color: Colors.white),
            onPressed: () async {
              // Load conversations when sidebar is opened
              if (mounted) {
                final conversationProvider = Provider.of<ConversationProvider>(context, listen: false);
                await conversationProvider.loadConversations();
                Scaffold.of(context).openDrawer();
              }
            },
          ),
        ),
        title: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'NOVA TECH Assistant',
                    style: NovaTextStyles.neonGlow.copyWith(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Row(
                    children: [
                      Container(
                        width: 6,
                        height: 6,
                        decoration: BoxDecoration(
                          color: _isConnected ? NovaColors.accentGreen : NovaColors.errorRed,
                          shape: BoxShape.circle,
                          boxShadow: [
                            BoxShadow(
                              color: _isConnected ? NovaColors.accentGreen : NovaColors.errorRed,
                              blurRadius: 3,
                              spreadRadius: 0,
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(width: 6),
                      Text(
                        _isConnected ? 'Neural Link Active' : 'Neural Link Offline',
                        style: TextStyle(
                          color: Colors.white.withOpacity(0.7),
                          fontSize: 11,
                          fontWeight: FontWeight.w400,
                        ),
                      ),
                    ],
                  ),
                  if (_isConnected) ...[
                    Text(
                      '• Voice: $_currentVoice',
                      style: TextStyle(
                        color: NovaColors.accentCyan.withOpacity(0.8),
                        fontSize: 10,
                        fontWeight: FontWeight.w400,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
        actions: [
          // Call Button
          Container(
            margin: const EdgeInsets.only(right: 8),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.1),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: NovaColors.accentOrange.withOpacity(0.2),
                width: 1,
              ),
            ),
            child: IconButton(
              icon: const Icon(Icons.phone, color: Colors.white, size: 20),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const VoiceCallScreen()),
                );
              },
            ),
          ),
          // Settings Button
          Container(
            margin: const EdgeInsets.only(right: 8),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.1),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: NovaColors.accentGreen.withOpacity(0.2),
                width: 1,
              ),
            ),
            child: IconButton(
              icon: const Icon(Icons.settings, color: Colors.white, size: 20),
              onPressed: () async {
                final result = await Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const VoiceSettingsScreen()),
                );
                if (result == true || result == null) {
                  await _loadCurrentVoice();
                }
              },
            ),
          ),
        ],
      ),
      body: Column(
        children: [
          // Chat messages
          Expanded(
            child: _loadingMessages
                ? const Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        CircularProgressIndicator(
                          valueColor: AlwaysStoppedAnimation<Color>(Color(0xFF10A37F)),
                        ),
                        SizedBox(height: 16),
                        Text(
                          'Loading conversation...',
                          style: TextStyle(
                            color: Colors.white70,
                            fontSize: 14,
                          ),
                        ),
                      ],
                    ),
                  )
                : ListView.builder(
                    controller: _scrollController,
                    padding: const EdgeInsets.all(16),
                    itemCount: _messages.length + (_isThinking ? 1 : 0),
                    itemBuilder: (context, index) {
                      if (index == _messages.length && _isThinking) {
                        return _buildThinkingIndicator();
                      }
                      return _buildMessageBubble(_messages[index]);
                    },
                  ),
          ),
          // Input section
          _buildInputSection(),
        ],
      ),
    );
  }

  Widget _buildInputSection() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: NovaColors.cardGlowGradient,
        boxShadow: [
          BoxShadow(
            color: NovaColors.accentGreen.withOpacity(0.05),
            blurRadius: 8,
            offset: const Offset(0, -2),
          ),
        ],
      ),
      child: SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Voice Recording Indicator (when recording)
            if (_isRecording) ...[
              _buildVoiceRecordingIndicator(),
            ],
            // Main Input Row
            Row(
              children: [
                // Text Input
                Expanded(
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    decoration: BoxDecoration(
                      color: Colors.white.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(24),
                      border: Border.all(
                        color: _isRecording
                            ? NovaColors.accentGreen
                            : Colors.white.withOpacity(0.2),
                        width: 1,
                      ),
                      boxShadow: [
                        BoxShadow(
                          color: _isRecording
                              ? NovaColors.accentGreen.withOpacity(0.1)
                              : Colors.transparent,
                          blurRadius: 6,
                          spreadRadius: 0,
                        ),
                      ],
                    ),
                    child: TextField(
                      controller: _textController,
                      enabled: !_isRecording && !_isThinking,
                      maxLines: null,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                      ),
                      decoration: InputDecoration(
                        hintText: _isRecording
                            ? 'Recording... 🎤'
                            : _isThinking
                                ? 'AI is thinking...'
                                : 'Type your message...',
                        hintStyle: TextStyle(
                          color: _isRecording
                              ? NovaColors.accentGreen
                              : Colors.white.withOpacity(0.6),
                          fontSize: 16,
                        ),
                        border: InputBorder.none,
                        contentPadding: EdgeInsets.zero,
                      ),
                      onSubmitted: (_) => _sendTextMessage(),
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                // Show Send Button when text exists, Voice Button when no text
                if (_textController.text.trim().isNotEmpty && !_isRecording && !_isThinking)
                  _buildSendButton()
                else
                  _buildVoiceButton(),
              ],
            ),
            // Voice instructions when not recording and no messages
            if (!_isRecording && _messages.isEmpty) ...[
              const SizedBox(height: 12),
              _buildVoiceInstructions(),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildVoiceRecordingIndicator() {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [
            NovaColors.accentCyan.withOpacity(0.2),
            NovaColors.accentPurple.withOpacity(0.2),
          ],
        ),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: NovaColors.accentCyan.withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Row(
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
                    gradient: NovaColors.primaryGradient,
                    shape: BoxShape.circle,
                    boxShadow: [
                      BoxShadow(
                        color: NovaColors.accentCyan.withOpacity(0.4),
                        blurRadius: 8,
                        spreadRadius: 2,
                      ),
                    ],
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
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Recording...',
                  style: NovaTextStyles.neonGlow.copyWith(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Speak clearly for best results',
                  style: TextStyle(
                    color: Colors.white.withOpacity(0.7),
                    fontSize: 12,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildVoiceButton() {
    return GestureDetector(
      onTap: _toggleVoiceRecording,
      child: AnimatedBuilder(
        animation: _pulseAnimation,
        builder: (context, child) {
          return Transform.scale(
            scale: _isRecording ? _pulseAnimation.value : 1.0,
            child: Container(
              width: 56,
              height: 56,
              decoration: BoxDecoration(
                gradient: _isRecording 
                    ? NovaColors.primaryGradient 
                    : _isVoiceHealthy
                        ? NovaColors.quantumGradient
                        : LinearGradient(colors: [Colors.grey, Colors.grey.shade700]),
                shape: BoxShape.circle,
                border: Border.all(
                  color: _isRecording
                      ? NovaColors.accentCyan
                      : _isVoiceHealthy
                          ? NovaColors.accentGreen
                          : Colors.grey,
                  width: 2,
                ),
                boxShadow: [
                  BoxShadow(
                    color: _isRecording
                        ? NovaColors.accentCyan
                        : _isVoiceHealthy
                            ? NovaColors.accentGreen
                            : Colors.grey,
                    blurRadius: _isRecording ? 12 : 6,
                    spreadRadius: _isRecording ? 3 : 1,
                  ),
                ],
              ),
              child: Icon(
                _isRecording ? Icons.stop : Icons.mic,
                color: _isRecording
                    ? Colors.white
                    : _isVoiceHealthy
                        ? Colors.white
                        : Colors.grey.shade300,
                size: 24,
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildSendButton() {
    return GestureDetector(
      onTap: _sendTextMessage,
      child: Container(
        width: 48,
        height: 48,
        decoration: BoxDecoration(
          gradient: NovaColors.quantumGradient,
          shape: BoxShape.circle,
          boxShadow: [
            BoxShadow(
              color: NovaColors.accentGreen.withOpacity(0.3),
              blurRadius: 8,
              spreadRadius: 2,
            ),
          ],
        ),
        child: const Icon(
          Icons.send,
          color: Colors.white,
          size: 20,
        ),
      ),
    );
  }

  Widget _buildCallButton() {
    return GestureDetector(
      onTap: () {
        Navigator.push(
          context,
          MaterialPageRoute(builder: (context) => const VoiceCallScreen()),
        );
      },
      child: Container(
        width: 48,
        height: 48,
        decoration: BoxDecoration(
          gradient: NovaColors.energyGradient,
          shape: BoxShape.circle,
          border: Border.all(
            color: NovaColors.accentOrange.withOpacity(0.3),
            width: 2,
          ),
          boxShadow: [
            BoxShadow(
              color: NovaColors.accentOrange.withOpacity(0.3),
              blurRadius: 8,
              spreadRadius: 2,
            ),
          ],
        ),
        child: const Icon(
          Icons.phone,
          color: Colors.white,
          size: 20,
        ),
      ),
    );
  }

  Widget _buildSettingsButton() {
    return GestureDetector(
      onTap: () async {
        final result = await Navigator.push(
          context,
          MaterialPageRoute(builder: (context) => const VoiceSettingsScreen()),
        );
        if (result == true || result == null) {
          await _loadCurrentVoice();
        }
      },
      child: Container(
        width: 48,
        height: 48,
        decoration: BoxDecoration(
          gradient: NovaColors.primaryGradient,
          shape: BoxShape.circle,
          border: Border.all(
            color: NovaColors.accentCyan.withOpacity(0.3),
            width: 2,
          ),
          boxShadow: [
            BoxShadow(
              color: NovaColors.accentCyan.withOpacity(0.3),
              blurRadius: 8,
              spreadRadius: 2,
            ),
          ],
        ),
        child: const Icon(
          Icons.settings,
          color: Colors.white,
          size: 20,
        ),
      ),
    );
  }

  Widget _buildVoiceInstructions() {
    return Text(
      'Tap the microphone to start voice chat',
      style: TextStyle(
        color: Colors.white.withOpacity(0.6),
        fontSize: 14,
        fontWeight: FontWeight.w400,
      ),
      textAlign: TextAlign.center,
    );
  }

  Widget _buildThinkingIndicator() {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.1),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                color: NovaColors.accentCyan.withOpacity(0.3),
                width: 1,
              ),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                SizedBox(
                  width: 16,
                  height: 16,
                  child: CircularProgressIndicator(
                    valueColor: AlwaysStoppedAnimation<Color>(NovaColors.accentCyan),
                    strokeWidth: 2,
                  ),
                ),
                const SizedBox(width: 12),
                Text(
                  'AI is thinking...',
                  style: TextStyle(
                    color: NovaColors.accentCyan,
                    fontSize: 14,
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

  Widget _buildMessageBubble(ChatMessage message) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      child: Row(
        mainAxisAlignment: message.isUser 
            ? MainAxisAlignment.end 
            : MainAxisAlignment.start,
        children: [
          if (!message.isUser) ...[
            Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                gradient: NovaColors.primaryGradient,
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: NovaColors.accentCyan.withOpacity(0.3),
                    blurRadius: 6,
                    spreadRadius: 1,
                  ),
                ],
              ),
              child: const Icon(
                Icons.psychology,
                color: Colors.white,
                size: 18,
              ),
            ),
            const SizedBox(width: 12),
          ],
          Flexible(
            child: Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                gradient: message.isUser 
                    ? NovaColors.quantumGradient
                    : LinearGradient(
                        colors: [
                          Colors.white.withOpacity(0.15),
                          Colors.white.withOpacity(0.05),
                        ],
                      ),
                borderRadius: BorderRadius.circular(16),
                border: Border.all(
                  color: message.isUser 
                      ? NovaColors.accentGreen.withOpacity(0.3)
                      : Colors.white.withOpacity(0.2),
                  width: 1,
                ),
              ),
              child: Text(
                message.text,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 16,
                  height: 1.4,
                ),
              ),
            ),
          ),
          if (message.isUser) ...[
            const SizedBox(width: 12),
            Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                gradient: NovaColors.quantumGradient,
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: NovaColors.accentGreen.withOpacity(0.3),
                    blurRadius: 6,
                    spreadRadius: 1,
                  ),
                ],
              ),
              child: const Icon(
                Icons.person,
                color: Colors.white,
                size: 18,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
