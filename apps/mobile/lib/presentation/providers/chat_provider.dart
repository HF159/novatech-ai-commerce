import 'dart:typed_data';
import 'package:flutter/foundation.dart';
import 'package:logger/logger.dart';
import '../../data/services/api_service.dart';
import '../../data/models/conversation_model_simple.dart';
import '../../data/models/chat_message.dart';

class ChatProvider with ChangeNotifier {
  final ApiService _apiService;
  final Logger _logger = Logger();

  List<ChatMessage> _messages = [];
  bool _isThinking = false;
  bool _isListening = false;
  bool _isConnected = false;
  String? _currentConversationId;
  String? _error;

  ChatProvider(this._apiService) {
    _checkConnection();
  }

  // Getters
  List<ChatMessage> get messages => _messages;
  bool get isThinking => _isThinking;
  bool get isListening => _isListening;
  bool get isConnected => _isConnected;
  String? get currentConversationId => _currentConversationId;
  String? get error => _error;

  // Initialize conversation
  Future<void> initializeConversation() async {
    try {
      _setError(null);
      _currentConversationId = 'conv_${DateTime.now().millisecondsSinceEpoch}';
      _addWelcomeMessage();
      _logger.i('Conversation initialized: $_currentConversationId');
    } catch (e) {
      _setError('Failed to initialize conversation: $e');
      _logger.e('Conversation initialization error: $e');
    }
  }

  // Check backend connection
  Future<void> _checkConnection() async {
    try {
      _isConnected = await _apiService.checkHealth();
      notifyListeners();
      _logger.i('Backend connection status: $_isConnected');
    } catch (e) {
      _isConnected = false;
      _logger.w('Backend health check failed: $e');
      notifyListeners();
    }
  }

  // Send text message to AI
  Future<void> sendTextMessage(String text) async {
    if (text.trim().isEmpty) return;

    try {
      _setError(null);
      
      // Add user message locally
      final userMessage = ChatMessage(
        text: text,
        isUser: true,
        timestamp: DateTime.now(),
      );
      _addMessage(userMessage);
      
      // Set thinking state
      _setThinking(true);

      // Check if we have a conversation ID
      if (_currentConversationId == null) {
        await initializeConversation();
      }

      // Send to FastAPI backend
      final response = await _apiService.sendTextMessage(
        conversationId: _currentConversationId!,
        message: text,
      );

      // Process AI response
      if (response['response'] != null) {
        final aiMessage = ChatMessage(
          text: response['response'] as String,
          isUser: false,
          timestamp: DateTime.now(),
        );
        _addMessage(aiMessage);
      } else {
        throw Exception('No response received from AI');
      }

    } catch (e) {
      _logger.e('Error sending text message: $e');
      _setError('Failed to send message: ${_getErrorMessage(e)}');
      
      // Add error message to chat
      final errorMessage = ChatMessage(
        text: 'Sorry, I encountered an error processing your message. Please try again.',
        isUser: false,
        timestamp: DateTime.now(),
        isError: true,
      );
      _addMessage(errorMessage);
    } finally {
      _setThinking(false);
    }
  }

  // Send voice message to AI
  Future<void> sendVoiceMessage(Uint8List audioData) async {
    try {
      _setError(null);
      _setListening(false);
      _setThinking(true);

      // Check if we have a conversation ID
      if (_currentConversationId == null) {
        await initializeConversation();
      }

      // Send to FastAPI backend
      final response = await _apiService.sendVoiceMessage(
        conversationId: _currentConversationId!,
        audioData: audioData,
      );

      // Add transcribed user message
      if (response['transcription'] != null) {
        final userMessage = ChatMessage(
          text: response['transcription'] as String,
          isUser: true,
          timestamp: DateTime.now(),
          isVoice: true,
        );
        _addMessage(userMessage);
      }

      // Add AI response
      if (response['response'] != null) {
        final aiMessage = ChatMessage(
          text: response['response'] as String,
          isUser: false,
          timestamp: DateTime.now(),
        );
        _addMessage(aiMessage);
      }

    } catch (e) {
      _logger.e('Error sending voice message: $e');
      _setError('Failed to process voice message: ${_getErrorMessage(e)}');
      
      // Add error message to chat
      final errorMessage = ChatMessage(
        text: 'Sorry, I couldn\'t process your voice message. Please try again or use text input.',
        isUser: false,
        timestamp: DateTime.now(),
        isError: true,
      );
      _addMessage(errorMessage);
    } finally {
      _setListening(false);
      _setThinking(false);
    }
  }

  // Transcribe audio only (for voice input)
  Future<String?> transcribeAudio(Uint8List audioData) async {
    try {
      _setError(null);
      final transcription = await _apiService.transcribeAudio(audioData);
      _logger.i('Audio transcribed successfully');
      return transcription;
    } catch (e) {
      _logger.e('Error transcribing audio: $e');
      _setError('Failed to transcribe audio: ${_getErrorMessage(e)}');
      return null;
    }
  }

  // Synthesize speech from text
  Future<Uint8List?> synthesizeAudio(String text) async {
    try {
      _setError(null);
      final audioData = await _apiService.synthesizeAudio(text);
      _logger.i('Audio synthesized successfully');
      return audioData;
    } catch (e) {
      _logger.e('Error synthesizing audio: $e');
      _setError('Failed to synthesize audio: ${_getErrorMessage(e)}');
      return null;
    }
  }

  // Clear conversation
  void clearConversation() {
    _messages.clear();
    _currentConversationId = null;
    _setError(null);
    _setThinking(false);
    _setListening(false);
    _addWelcomeMessage();
    _logger.i('Conversation cleared');
  }

  // Retry last message
  Future<void> retryLastMessage() async {
    if (_messages.isEmpty) return;
    
    final lastUserMessage = _messages.lastWhere(
      (msg) => msg.isUser,
      orElse: () => _messages.last,
    );
    
    if (lastUserMessage.isUser) {
      if (lastUserMessage.isVoice) {
        // Would need to store audio data to retry voice message
        _setError('Cannot retry voice messages. Please speak again.');
      } else {
        await sendTextMessage(lastUserMessage.text);
      }
    }
  }

  // Private helper methods
  void _addMessage(ChatMessage message) {
    _messages.add(message);
    notifyListeners();
  }

  void _addWelcomeMessage() {
    final welcomeMessage = ChatMessage(
      text: "Hello! I'm Nova, your AI business intelligence assistant. I can help you analyze your business data, answer questions about sales, customers, and provide insights. You can speak to me using the voice button or type your questions. How can I help you today?",
      isUser: false,
      timestamp: DateTime.now(),
    );
    _addMessage(welcomeMessage);
  }

  void _setThinking(bool thinking) {
    _isThinking = thinking;
    notifyListeners();
  }

  void _setListening(bool listening) {
    _isListening = listening;
    notifyListeners();
  }

  void _setError(String? error) {
    _error = error;
    notifyListeners();
  }

  String _getErrorMessage(dynamic error) {
    if (error is ApiException) {
      return error.message;
    }
    return error.toString();
  }

  @override
  void dispose() {
    _messages.clear();
    super.dispose();
  }
}

