import 'package:flutter/foundation.dart';
import 'package:logger/logger.dart';
import 'dart:async';
import '../../data/services/api_service.dart';
import '../../data/services/websocket_service.dart';
import '../../data/services/real_audio_service.dart';
import '../../data/services/storage_service.dart';
import '../../data/services/conversation_service.dart';
import '../../data/services/auth_service.dart';
import '../../data/models/conversation_model.dart';
import '../../data/models/conversation_model_simple.dart';
import '../../core/utils/service_locator.dart';

class ConversationProvider extends ChangeNotifier {
  final ApiService _apiService;
  final WebSocketService _webSocketService;
  final RealAudioService _audioService;
  late final StorageService _storageService;
  final ConversationService _conversationService;
  final Logger _logger = Logger();

  ConversationProvider({
    required ApiService apiService,
    required WebSocketService webSocketService,
    required RealAudioService audioService,
  })  : _apiService = apiService,
        _webSocketService = webSocketService,
        _audioService = audioService,
        _conversationService = ConversationService() {
    _storageService = ServiceLocator.get<StorageService>();
    _initialize();
  }

  List<ConversationSimple> _conversations = [];
  List<Conversation> _fullConversations = [];
  Conversation? _currentConversation;
  bool _isLoading = false;
  bool _isCreating = false;
  String? _errorMessage;
  String? _searchQuery;
  bool _disposed = false;

  // Getters
  List<ConversationSimple> get conversations {
    if (_searchQuery != null && _searchQuery!.isNotEmpty) {
      return _conversations.where((conv) =>
          conv.title.toLowerCase().contains(_searchQuery!.toLowerCase()) ||
          conv.preview.toLowerCase().contains(_searchQuery!.toLowerCase())).toList();
    }
    return _conversations;
  }

  List<Conversation> get fullConversations => _fullConversations;
  Conversation? get currentConversation => _currentConversation;
  bool get isLoading => _isLoading;
  bool get isCreating => _isCreating;
  bool get hasError => _errorMessage != null;
  String? get errorMessage => _errorMessage;
  bool get hasConversations => _conversations.isNotEmpty;

  // Initialize provider
  Future<void> _initialize() async {
    try {
      _logger.i('🔄 Initializing conversation provider...');
      await _conversationService.initialize();
      await loadConversations();
      _logger.i('✅ Conversation provider initialized successfully');
    } catch (e) {
      _setError('Failed to initialize: $e');
      _logger.e('❌ Failed to initialize conversation provider: $e');
    }
  }

  // Refresh conversations from API
  Future<void> refreshConversations() async {
    await loadConversations();
  }

  // Load conversations from API
  Future<void> loadConversations() async {
    _setLoading(true);
    _clearError();

    try {
      _logger.i('📋 Loading conversations...');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Load full conversations
      _fullConversations = await _conversationService.getConversationsFromAPI(userEmail: userEmail);
      
      _logger.i('📡 Retrieved ${_fullConversations.length} conversations from API');
      
      if (_fullConversations.isEmpty) {
        _logger.i('📝 No conversations from API, loading from local storage');
        _fullConversations = await _conversationService.getAllConversations();
      }
      
      // Convert to simple format for backwards compatibility
      _conversations = _fullConversations.map((conv) => ConversationSimple.fromConversation(conv)).toList();
      
      _logger.i('🔄 Converted to ${_conversations.length} simple conversations');
      for (final conv in _conversations) {
        _logger.i('  - ${conv.title} (${conv.messageCount} messages)');
      }
      
      await _saveConversationsToCache();
      _logger.i('✅ Loaded ${_conversations.length} conversations');
      
    } catch (e) {
      _setError('Failed to load conversations: $e');
      _logger.e('❌ Failed to load conversations: $e');
      // Fallback to mock data
      _conversations = _generateMockConversations();
    } finally {
      _setLoading(false);
    }
  }

  // Search conversations
  void searchConversations(String query) {
    _searchQuery = query;
    notifyListeners();
  }

  // Clear search
  void clearSearch() {
    _searchQuery = null;
    notifyListeners();
  }

  // Delete conversation
  Future<void> deleteConversation(String conversationId) async {
    try {
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      await _conversationService.deleteConversation(conversationId, userEmail);
      
      // Remove from local lists
      _conversations.removeWhere((conv) => conv.id == conversationId);
      _fullConversations.removeWhere((conv) => conv.id == conversationId);
      
      // Clear current conversation if it was deleted
      if (_currentConversation?.id == conversationId) {
        _currentConversation = null;
      }
      
      await _saveConversationsToCache();
      _logger.i('🗑️ Deleted conversation: $conversationId');
      notifyListeners();
    } catch (e) {
      _setError('Failed to delete conversation: $e');
      _logger.e('❌ Failed to delete conversation: $e');
    }
  }

  // Clear all conversations
  Future<void> clearAllConversations() async {
    try {
      _conversations.clear();
      await _saveConversationsToCache();
      notifyListeners();
      
      // TODO: Call API to clear all conversations
      // await _apiService.clearAllConversations();
    } catch (e) {
      _setError('Failed to clear conversations: $e');
    }
  }

  // Share conversation
  Future<void> shareConversation(String conversationId) async {
    try {
      final conversation = _conversations.firstWhere((conv) => conv.id == conversationId);
      
      // TODO: Implement actual sharing logic
      debugPrint('Sharing conversation: ${conversation.title}');
      
    } catch (e) {
      _setError('Failed to share conversation: $e');
    }
  }

  // Export conversations
  Future<void> exportConversations() async {
    try {
      // TODO: Implement actual export logic
      debugPrint('Exporting ${_conversations.length} conversations');
      
    } catch (e) {
      _setError('Failed to export conversations: $e');
    }
  }

  // Get conversation count for this week
  int getConversationsThisWeek() {
    final now = DateTime.now();
    final weekStart = now.subtract(Duration(days: now.weekday - 1));
    
    return _conversations.where((conv) =>
        conv.timestamp.isAfter(weekStart)).length;
  }

  // Get average conversation length
  double getAverageConversationLength() {
    if (_conversations.isEmpty) return 0.0;
    
    final totalMinutes = _conversations.fold<int>(
      0, (sum, conv) => sum + conv.duration.inMinutes);
    
    return totalMinutes / _conversations.length;
  }

  // Create new conversation
  Future<Conversation?> createConversation({
    String? title,
    ConversationType type = ConversationType.textChat,
    String? firstMessage,
  }) async {
    _isCreating = true;
    _clearError();
    notifyListeners();

    try {
      _logger.i('➕ Creating new conversation...');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      final conversation = await _conversationService.createConversation(
        userEmail: userEmail,
        title: title,
        type: type,
        firstMessage: firstMessage,
      );
      
      // Add to lists
      _fullConversations.insert(0, conversation);
      _conversations.insert(0, ConversationSimple.fromConversation(conversation));
      
      _currentConversation = conversation;
      await _saveConversationsToCache();
      
      // Refresh conversations from API to ensure sync
      await loadConversations();
      
      _logger.i('✅ Created conversation: ${conversation.id}');
      
      return conversation;
    } catch (e) {
      _setError('Failed to create conversation: $e');
      _logger.e('❌ Failed to create conversation: $e');
      return null;
    } finally {
      _isCreating = false;
      notifyListeners();
    }
  }

  // Select conversation
  Future<void> selectConversation(String conversationId) async {
    try {
      _logger.i('🔄 Selecting conversation: $conversationId');
      
      // Find in full conversations first
      Conversation? conversation = _fullConversations.cast<Conversation?>().firstWhere(
        (c) => c?.id == conversationId,
        orElse: () => null,
      );
      
      // If not found, try to load from service
      if (conversation == null) {
        conversation = await _conversationService.getConversation(conversationId);
      }
      
      if (conversation != null) {
        _currentConversation = conversation;
        _clearError();
        _logger.i('✅ Selected conversation: ${conversation.title}');
        notifyListeners();
      } else {
        throw Exception('Conversation not found');
      }
    } catch (e) {
      _setError('Failed to select conversation: $e');
      _logger.e('❌ Failed to select conversation: $e');
    }
  }

  // Continue conversation with API
  Future<Map<String, dynamic>?> continueConversation({
    required String conversationId,
    required String message,
    bool isVoiceInput = false,
    List<int>? audioData,
  }) async {
    try {
      _logger.i('🔄 Continuing conversation with API...');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      final response = await _conversationService.continueConversation(
        conversationId: conversationId,
        message: message,
        userEmail: userEmail,
        isVoiceInput: isVoiceInput,
        audioData: audioData != null ? Uint8List.fromList(audioData) : null,
      );
      
      // Refresh conversation
      await _refreshConversation(conversationId);
      
      _logger.i('✅ Continued conversation successfully');
      return response;
    } catch (e) {
      _setError('Failed to continue conversation: $e');
      _logger.e('❌ Failed to continue conversation: $e');
      return null;
    }
  }

  // Add new conversation (backwards compatibility)
  void addConversation(ConversationSimple conversation) {
    _conversations.insert(0, conversation);
    _saveConversationsToCache();
    notifyListeners();
  }

  // Update conversation
  void updateConversation(ConversationSimple updatedConversation) {
    final index = _conversations.indexWhere((conv) => conv.id == updatedConversation.id);
    if (index != -1) {
      _conversations[index] = updatedConversation;
      _saveConversationsToCache();
      notifyListeners();
    }
  }

  // Update conversation title
  Future<void> updateConversationTitle(String conversationId, String newTitle) async {
    try {
      _logger.i('✏️ Updating conversation title: $conversationId');
      
      // Get user email from auth service
      final authService = AuthService();
      final userEmail = authService.currentUser?['email'] as String?;
      
      if (userEmail == null) {
        throw Exception('User email not found');
      }
      
      // Update title via API
      await _conversationService.updateConversationTitle(conversationId, newTitle, userEmail);
      
      // Update local conversations list
      final index = _conversations.indexWhere((conv) => conv.id == conversationId);
      if (index != -1) {
        final updatedConversation = _conversations[index].copyWith(title: newTitle);
        _conversations[index] = updatedConversation;
      }
      
      // Update full conversations list
      final fullIndex = _fullConversations.indexWhere((conv) => conv.id == conversationId);
      if (fullIndex != -1) {
        final updatedFullConversation = _fullConversations[fullIndex].copyWith(title: newTitle);
        _fullConversations[fullIndex] = updatedFullConversation;
      }
      
      // Update current conversation if it's the one being edited
      if (_currentConversation?.id == conversationId) {
        _currentConversation = _currentConversation!.copyWith(title: newTitle);
      }
      
      await _saveConversationsToCache();
      _logger.i('✅ Updated conversation title successfully');
      
      // Notify listeners safely after async operation
      scheduleMicrotask(() {
        if (!_disposed) {
          notifyListeners();
        }
      });
    } catch (e) {
      _setError('Failed to update conversation title: $e');
      _logger.e('❌ Failed to update conversation title: $e');
    }
  }

  // Private methods
  void _setLoading(bool loading) {
    _isLoading = loading;
    notifyListeners();
  }

  void _setError(String error) {
    _errorMessage = error;
    _isLoading = false;
    notifyListeners();
    debugPrint('ConversationProvider Error: $error');
  }

  void _clearError() {
    _errorMessage = null;
  }

  // Cache management
  Future<void> _loadConversationsFromCache() async {
    try {
      final cachedData = await _storageService.getString('cached_conversations');
      if (cachedData != null) {
        // TODO: Implement JSON deserialization when models are complete
        debugPrint('Loaded conversations from cache');
      }
    } catch (e) {
      debugPrint('Failed to load conversations from cache: $e');
    }
  }

  Future<void> _saveConversationsToCache() async {
    try {
      // TODO: Implement JSON serialization when models are complete
      await _storageService.setString('cached_conversations', 'mock_data');
      debugPrint('Saved conversations to cache');
    } catch (e) {
      debugPrint('Failed to save conversations to cache: $e');
    }
  }

  // Generate mock data for testing
  List<ConversationSimple> _generateMockConversations() {
    final now = DateTime.now();
    
    return [
      ConversationSimple(
        id: 'conv_001',
        title: 'Q4 Sales Performance Analysis',
        preview: 'Analyzed quarterly sales data showing 15% growth in enterprise segment...',
        timestamp: now.subtract(const Duration(hours: 2)),
        duration: const Duration(minutes: 8, seconds: 32),
        messageCount: 12,
        status: ConversationStatus.completed,
        topics: ['Sales Analytics', 'Revenue Tracking', 'Q4 Performance'],
      ),
      ConversationSimple(
        id: 'conv_002',
        title: 'Customer Acquisition Trends',
        preview: 'Discussed customer acquisition costs and conversion rates across different channels...',
        timestamp: now.subtract(const Duration(hours: 6)),
        duration: const Duration(minutes: 5, seconds: 45),
        messageCount: 8,
        status: ConversationStatus.completed,
        topics: ['Customer Insights', 'Marketing Analytics'],
      ),
      ConversationSimple(
        id: 'conv_003',
        title: 'Market Competition Research',
        preview: 'Deep dive into competitor analysis and market positioning strategies...',
        timestamp: now.subtract(const Duration(days: 1)),
        duration: const Duration(minutes: 12, seconds: 18),
        messageCount: 16,
        status: ConversationStatus.completed,
        topics: ['Competitive Analysis', 'Market Research'],
      ),
      ConversationSimple(
        id: 'conv_004',
        title: 'Financial Forecast Review',
        preview: 'Reviewed 2024 financial projections and budget allocations...',
        timestamp: now.subtract(const Duration(days: 2)),
        duration: const Duration(minutes: 15, seconds: 22),
        messageCount: 20,
        status: ConversationStatus.completed,
        topics: ['Financial Planning', 'Budget Analysis', 'Forecasting'],
      ),
      ConversationSimple(
        id: 'conv_005',
        title: 'Product Launch Strategy',
        preview: 'Planned go-to-market strategy for new product line launch...',
        timestamp: now.subtract(const Duration(days: 3)),
        duration: const Duration(minutes: 9, seconds: 55),
        messageCount: 14,
        status: ConversationStatus.completed,
        topics: ['Product Strategy', 'Launch Planning', 'Market Analysis'],
      ),
    ];
  }

  // Refresh specific conversation
  Future<void> _refreshConversation(String conversationId) async {
    try {
      final updated = await _conversationService.getConversation(conversationId);
      if (updated != null) {
        // Update in full conversations
        final index = _fullConversations.indexWhere((c) => c.id == conversationId);
        if (index != -1) {
          _fullConversations[index] = updated;
        }
        
        // Update in simple conversations
        final simpleIndex = _conversations.indexWhere((c) => c.id == conversationId);
        if (simpleIndex != -1) {
          _conversations[simpleIndex] = ConversationSimple.fromConversation(updated);
        }
        
        // Update current conversation
        if (_currentConversation?.id == conversationId) {
          _currentConversation = updated;
        }
        
        notifyListeners();
      }
    } catch (e) {
      _logger.e('❌ Failed to refresh conversation: $e');
    }
  }

  // Clear current conversation
  void clearCurrentConversation() {
    _currentConversation = null;
    notifyListeners();
  }

  // Add message to current conversation
  Future<void> addMessageToCurrentConversation({
    required String text,
    required bool isUser,
    MessageType type = MessageType.text,
  }) async {
    if (_currentConversation == null) {
      _logger.w('⚠️ No current conversation to add message to');
      return;
    }

    try {
      await _conversationService.addMessageToConversation(
        conversationId: _currentConversation!.id,
        text: text,
        isUser: isUser,
        type: type,
      );

      // Refresh the conversation to get the updated messages
      await _refreshConversation(_currentConversation!.id);
      
      _logger.i('✅ Added message to current conversation');
    } catch (e) {
      _setError('Failed to add message: $e');
      _logger.e('❌ Failed to add message to current conversation: $e');
    }
  }

  // Get conversation statistics
  Future<Map<String, dynamic>> getStatistics() async {
    try {
      return await _conversationService.getConversationStats();
    } catch (e) {
      _logger.e('❌ Failed to get statistics: $e');
      return {};
    }
  }

  @override
  void dispose() {
    _disposed = true;
    _conversationService.dispose();
    super.dispose();
  }
}