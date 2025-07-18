# Nova TECH Flutter Development Plan
## ChatGPT-Style Voice Business Intelligence App

---

## 📋 **Executive Summary**

This document provides a comprehensive development plan for building the **Nova TECH** Flutter mobile application - a ChatGPT/Claude-style voice-first business intelligence platform. The app will feature a dark blue Nova TECH theme and provide real-time voice interaction with AI-powered business analytics.

### **Project Overview**
- **App Name**: Nova TECH Business Intelligence
- **Platform**: Flutter (iOS & Android)
- **Style**: ChatGPT-inspired dark blue theme
- **Core Feature**: Voice-first AI business assistant
- **Backend**: FastAPI service (already implemented)
- **Target**: Production-ready business intelligence mobile app

---

## 🎨 **Nova TECH Design System**

### **Color Palette**
```dart
class NovaColors {
  // Primary Nova TECH Blue Palette
  static const Color primaryBlue = Color(0xFF1E3A8A);      // Deep Nova blue
  static const Color primaryBlueDark = Color(0xFF1E293B);  // Darker shade
  static const Color primaryBlueLight = Color(0xFF3B82F6); // Lighter accent
  
  // Supporting Colors
  static const Color backgroundDark = Color(0xFF0F172A);    // Almost black
  static const Color surfaceDark = Color(0xFF1E293B);       // Card/surface
  static const Color surfaceLight = Color(0xFF334155);      // Elevated surface
  
  // Accent Colors
  static const Color accentCyan = Color(0xFF06B6D4);        // Cyan accent
  static const Color accentBlue = Color(0xFF0EA5E9);        // Light blue
  static const Color accentPurple = Color(0xFF8B5CF6);      // Purple accent
  
  // Status Colors
  static const Color successGreen = Color(0xFF10B981);      // Success states
  static const Color warningAmber = Color(0xFF F59E0B);     // Warning states
  static const Color errorRed = Color(0xFFEF4444);          // Error states
  
  // Text Colors
  static const Color textPrimary = Color(0xFFF8FAFC);       // Primary text
  static const Color textSecondary = Color(0xFFCBD5E1);     // Secondary text
  static const Color textMuted = Color(0xFF64748B);         // Muted text
  
  // Voice Interface Colors
  static const Color voiceActive = Color(0xFF06B6D4);       // Recording state
  static const Color voiceThinking = Color(0xFF8B5CF6);     // AI thinking
  static const Color voiceReady = Color(0xFF10B981);        // Ready state
}
```

### **Typography System**
```dart
class NovaTextStyles {
  static const String fontFamily = 'Inter'; // Modern, clean font
  
  // Headings
  static const TextStyle heading1 = TextStyle(
    fontSize: 32,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: -0.5,
  );
  
  static const TextStyle heading2 = TextStyle(
    fontSize: 24,
    fontWeight: FontWeight.w600,
    color: NovaColors.textPrimary,
    letterSpacing: -0.25,
  );
  
  // Body Text
  static const TextStyle bodyLarge = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w400,
    color: NovaColors.textPrimary,
    height: 1.5,
  );
  
  static const TextStyle bodyMedium = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w400,
    color: NovaColors.textSecondary,
    height: 1.4,
  );
  
  // Voice Interface
  static const TextStyle voiceStatus = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.w500,
    color: NovaColors.accentCyan,
    letterSpacing: 0.5,
  );
}
```

### **Component Styling**
```dart
class NovaTheme {
  static ThemeData get darkTheme => ThemeData(
    brightness: Brightness.dark,
    primaryColor: NovaColors.primaryBlue,
    scaffoldBackgroundColor: NovaColors.backgroundDark,
    fontFamily: 'Inter',
    
    // App Bar Theme
    appBarTheme: AppBarTheme(
      backgroundColor: NovaColors.surfaceDark,
      elevation: 0,
      titleTextStyle: NovaTextStyles.heading2,
      iconTheme: IconThemeData(color: NovaColors.textPrimary),
    ),
    
    // Card Theme
    cardTheme: CardTheme(
      color: NovaColors.surfaceDark,
      elevation: 8,
      shadowColor: Colors.black26,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
    ),
    
    // Button Themes
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: NovaColors.primaryBlue,
        foregroundColor: NovaColors.textPrimary,
        elevation: 4,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        padding: EdgeInsets.symmetric(horizontal: 24, vertical: 12),
      ),
    ),
  );
}
```

---

## 🏗️ **App Architecture**

### **Folder Structure**
```
lib/
├── main.dart                           # App entry point
├── app/
│   ├── app.dart                        # Main app widget
│   ├── router/
│   │   ├── app_router.dart             # Navigation routing
│   │   └── route_names.dart            # Route constants
│   └── theme/
│       ├── nova_theme.dart             # Nova TECH theme
│       ├── nova_colors.dart            # Color palette
│       └── nova_text_styles.dart       # Typography
├── core/
│   ├── constants/
│   │   ├── app_constants.dart          # App-wide constants
│   │   ├── api_endpoints.dart          # FastAPI endpoints
│   │   └── storage_keys.dart           # Local storage keys
│   ├── utils/
│   │   ├── audio_utils.dart            # Audio processing utilities
│   │   ├── date_utils.dart             # Date formatting
│   │   └── validation_utils.dart       # Input validation
│   ├── exceptions/
│   │   ├── app_exceptions.dart         # Custom exceptions
│   │   └── network_exceptions.dart     # Network error handling
│   └── extensions/
│       ├── string_extensions.dart      # String helpers
│       └── datetime_extensions.dart    # DateTime helpers
├── data/
│   ├── models/
│   │   ├── conversation_model.dart     # Conversation data model
│   │   ├── notification_model.dart     # Notification model
│   │   ├── user_model.dart             # User profile model
│   │   └── business_analytics_model.dart # Business data model
│   ├── services/
│   │   ├── api_service.dart            # HTTP API client
│   │   ├── websocket_service.dart      # WebSocket manager
│   │   ├── audio_service.dart          # Audio recording/playback
│   │   ├── storage_service.dart        # Local storage (Hive)
│   │   └── notification_service.dart   # Push notifications
│   └── repositories/
│       ├── conversation_repository.dart # Conversation data layer
│       ├── notification_repository.dart # Notification data layer
│       └── user_repository.dart        # User data layer
├── presentation/
│   ├── providers/
│   │   ├── conversation_provider.dart  # Conversation state management
│   │   ├── notification_provider.dart  # Notification state
│   │   ├── audio_provider.dart         # Audio state management
│   │   ├── theme_provider.dart         # Theme state
│   │   └── auth_provider.dart          # Authentication state
│   ├── widgets/
│   │   ├── common/
│   │   │   ├── nova_button.dart        # Custom buttons
│   │   │   ├── nova_card.dart          # Custom cards
│   │   │   ├── nova_app_bar.dart       # Custom app bar
│   │   │   └── loading_indicator.dart  # Loading states
│   │   ├── voice/
│   │   │   ├── voice_button.dart       # Central voice button
│   │   │   ├── voice_visualizer.dart   # Audio waveform
│   │   │   ├── ai_thinking_indicator.dart # AI thinking animation
│   │   │   └── voice_status_overlay.dart # Status overlay
│   │   ├── chat/
│   │   │   ├── message_bubble.dart     # Chat message bubble
│   │   │   ├── conversation_list.dart  # Chat history list
│   │   │   └── typing_indicator.dart   # AI typing animation
│   │   └── notifications/
│   │       ├── notification_card.dart  # Notification item
│   │       ├── notification_badge.dart # Unread badge
│   │       └── category_filter.dart    # Category filtering
│   └── screens/
│       ├── splash/
│       │   └── splash_screen.dart      # App startup screen
│       ├── auth/
│       │   ├── login_screen.dart       # Authentication
│       │   └── onboarding_screen.dart  # First-time setup
│       ├── main/
│       │   ├── main_screen.dart        # Bottom navigation
│       │   └── bottom_nav_bar.dart     # Navigation bar
│       ├── voice/
│       │   ├── voice_chat_screen.dart  # Main voice interface
│       │   └── voice_settings_screen.dart # Voice preferences
│       ├── conversations/
│       │   ├── conversation_list_screen.dart # Chat history
│       │   ├── conversation_detail_screen.dart # Chat details
│       │   └── conversation_search_screen.dart # Search chats
│       ├── notifications/
│       │   ├── notifications_screen.dart # Notification center
│       │   ├── notification_detail_screen.dart # Notification details
│       │   └── notification_settings_screen.dart # Notification prefs
│       └── settings/
│           ├── settings_screen.dart    # Main settings
│           ├── profile_screen.dart     # User profile
│           ├── preferences_screen.dart # App preferences
│           └── about_screen.dart       # About Nova TECH
```

---

## 🎤 **Core Voice Interface**

### **1. Central Voice Button Component**

#### **VoiceButton Widget**
```dart
class VoiceButton extends StatefulWidget {
  final VoidCallback? onTap;
  final VoidCallback? onLongPressStart;
  final VoidCallback? onLongPressEnd;
  final VoiceState currentState;
  
  const VoiceButton({
    Key? key,
    this.onTap,
    this.onLongPressStart,
    this.onLongPressEnd,
    required this.currentState,
  }) : super(key: key);

  @override
  _VoiceButtonState createState() => _VoiceButtonState();
}

class _VoiceButtonState extends State<VoiceButton> 
    with TickerProviderStateMixin {
  late AnimationController _pulseController;
  late AnimationController _scaleController;
  late Animation<double> _pulseAnimation;
  late Animation<double> _scaleAnimation;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTapDown: (_) => _handleTapDown(),
      onTapUp: (_) => _handleTapUp(),
      onTapCancel: () => _handleTapCancel(),
      child: AnimatedBuilder(
        animation: Listenable.merge([_pulseController, _scaleController]),
        builder: (context, child) {
          return Transform.scale(
            scale: _scaleAnimation.value,
            child: Container(
              width: 120,
              height: 120,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: _getGradientForState(),
                boxShadow: _getShadowForState(),
              ),
              child: Stack(
                alignment: Alignment.center,
                children: [
                  // Pulsing Ring
                  if (widget.currentState == VoiceState.listening ||
                      widget.currentState == VoiceState.thinking)
                    _buildPulsingRing(),
                  
                  // Voice Icon
                  _buildVoiceIcon(),
                  
                  // State Indicator
                  if (widget.currentState == VoiceState.thinking)
                    _buildThinkingIndicator(),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  Gradient _getGradientForState() {
    switch (widget.currentState) {
      case VoiceState.idle:
        return LinearGradient(
          colors: [NovaColors.primaryBlue, NovaColors.primaryBlueDark],
        );
      case VoiceState.listening:
        return LinearGradient(
          colors: [NovaColors.voiceActive, NovaColors.accentCyan],
        );
      case VoiceState.thinking:
        return LinearGradient(
          colors: [NovaColors.voiceThinking, NovaColors.accentPurple],
        );
      case VoiceState.ready:
        return LinearGradient(
          colors: [NovaColors.voiceReady, NovaColors.successGreen],
        );
      case VoiceState.error:
        return LinearGradient(
          colors: [NovaColors.errorRed, Colors.red.shade700],
        );
    }
  }
}

enum VoiceState {
  idle,       // Ready to start
  listening,  // Recording audio
  thinking,   // AI processing
  ready,      // Response ready
  error,      // Error state
}
```

#### **Voice Status Overlay**
```dart
class VoiceStatusOverlay extends StatelessWidget {
  final VoiceState state;
  final String? statusText;
  final double? progress;
  final String? thinkingPhase;

  Widget build(BuildContext context) {
    return AnimatedContainer(
      duration: Duration(milliseconds: 300),
      padding: EdgeInsets.symmetric(horizontal: 24, vertical: 16),
      decoration: BoxDecoration(
        color: NovaColors.surfaceDark.withOpacity(0.95),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: _getBorderColor(), width: 2),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Status Icon and Text
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              _buildStatusIcon(),
              SizedBox(width: 12),
              Text(
                statusText ?? _getDefaultStatusText(),
                style: NovaTextStyles.voiceStatus,
              ),
            ],
          ),
          
          // Progress Bar (for thinking state)
          if (state == VoiceState.thinking && progress != null) ...[
            SizedBox(height: 12),
            LinearProgressIndicator(
              value: progress,
              backgroundColor: NovaColors.surfaceLight,
              valueColor: AlwaysStoppedAnimation(NovaColors.voiceThinking),
            ),
          ],
          
          // Thinking Phase Details
          if (state == VoiceState.thinking && thinkingPhase != null) ...[
            SizedBox(height: 8),
            Text(
              thinkingPhase!,
              style: NovaTextStyles.bodyMedium.copyWith(
                color: NovaColors.textMuted,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
```

### **2. Audio Waveform Visualizer**
```dart
class VoiceVisualizer extends StatefulWidget {
  final List<double> audioLevels;
  final bool isRecording;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 60,
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: List.generate(20, (index) {
          return AnimatedContainer(
            duration: Duration(milliseconds: 100),
            margin: EdgeInsets.symmetric(horizontal: 2),
            width: 3,
            height: _getBarHeight(index),
            decoration: BoxDecoration(
              color: color.withOpacity(_getBarOpacity(index)),
              borderRadius: BorderRadius.circular(2),
            ),
          );
        }),
      ),
    );
  }

  double _getBarHeight(int index) {
    if (!isRecording) return 4;
    
    // Use audio levels if available, otherwise simulate
    if (audioLevels.isNotEmpty && index < audioLevels.length) {
      return 4 + (audioLevels[index] * 40);
    }
    
    // Simulate audio visualization
    return 4 + (math.sin(DateTime.now().millisecondsSinceEpoch / 100 + index) * 20).abs();
  }
}
```

---

## 🔄 **Real-time WebSocket Integration**

### **WebSocket Service**
```dart
class WebSocketService {
  IOWebSocketChannel? _channel;
  StreamSubscription? _subscription;
  final StreamController<Map<String, dynamic>> _messageController = 
      StreamController.broadcast();

  Stream<Map<String, dynamic>> get messageStream => _messageController.stream;
  
  Future<void> connect(String userId) async {
    try {
      final uri = Uri.parse('${ApiEndpoints.webSocketBase}/conversation/$userId');
      _channel = IOWebSocketChannel.connect(uri);
      
      _subscription = _channel!.stream.listen(
        (data) {
          final message = json.decode(data);
          _messageController.add(message);
        },
        onError: (error) {
          print('WebSocket error: $error');
          _handleConnectionError();
        },
        onDone: () {
          print('WebSocket connection closed');
          _handleConnectionClosed();
        },
      );
      
      print('WebSocket connected to conversation updates');
    } catch (e) {
      print('Failed to connect WebSocket: $e');
      rethrow;
    }
  }

  void sendMessage(Map<String, dynamic> message) {
    if (_channel != null) {
      _channel!.sink.add(json.encode(message));
    }
  }

  Future<void> disconnect() async {
    await _subscription?.cancel();
    await _channel?.sink.close();
    _channel = null;
    _subscription = null;
  }
}
```

### **Conversation Provider (State Management)**
```dart
class ConversationProvider extends ChangeNotifier {
  final WebSocketService _webSocketService;
  final AudioService _audioService;
  final ApiService _apiService;
  
  VoiceState _currentState = VoiceState.idle;
  String? _currentConversationId;
  double _thinkingProgress = 0.0;
  String? _thinkingPhase;
  List<ConversationMessage> _messages = [];
  
  ConversationProvider(this._webSocketService, this._audioService, this._apiService) {
    _initializeWebSocket();
  }

  // Getters
  VoiceState get currentState => _currentState;
  double get thinkingProgress => _thinkingProgress;
  String? get thinkingPhase => _thinkingPhase;
  List<ConversationMessage> get messages => _messages;

  void _initializeWebSocket() {
    _webSocketService.messageStream.listen((message) {
      _handleWebSocketMessage(message);
    });
  }

  void _handleWebSocketMessage(Map<String, dynamic> message) {
    final type = message['type'] as String;
    
    switch (type) {
      case 'conversation_status':
        _updateConversationStatus(message);
        break;
      case 'ai_thinking':
        _updateAIThinking(message);
        break;
      case 'conversation_complete':
        _handleConversationComplete(message);
        break;
      case 'conversation_error':
        _handleConversationError(message);
        break;
    }
  }

  Future<void> startVoiceConversation() async {
    try {
      _updateState(VoiceState.listening);
      
      // Start audio recording
      await _audioService.startRecording();
      
      // Generate conversation ID
      _currentConversationId = DateTime.now().millisecondsSinceEpoch.toString();
      
      notifyListeners();
    } catch (e) {
      _updateState(VoiceState.error);
      throw e;
    }
  }

  Future<void> stopVoiceConversation() async {
    try {
      _updateState(VoiceState.thinking);
      
      // Stop recording and get audio data
      final audioData = await _audioService.stopRecording();
      
      // Send to FastAPI for processing
      await _sendVoiceMessage(audioData);
      
    } catch (e) {
      _updateState(VoiceState.error);
      throw e;
    }
  }

  Future<void> _sendVoiceMessage(Uint8List audioData) async {
    try {
      final response = await _apiService.sendVoiceMessage(
        conversationId: _currentConversationId!,
        audioData: audioData,
        enableRealTimeUpdates: true,
      );
      
      // Response will be handled via WebSocket
      // Add message to local state
      _addMessage(ConversationMessage(
        id: response.conversationId,
        text: response.transcribedText,
        isUser: true,
        timestamp: DateTime.now(),
        hasAudio: true,
      ));
      
    } catch (e) {
      _updateState(VoiceState.error);
      rethrow;
    }
  }

  void _updateAIThinking(Map<String, dynamic> message) {
    final data = message['data'];
    _thinkingProgress = data['progress']?.toDouble() ?? 0.0;
    _thinkingPhase = data['current_action'];
    
    notifyListeners();
  }

  void _handleConversationComplete(Map<String, dynamic> message) {
    final data = message['data'];
    
    // Add AI response message
    _addMessage(ConversationMessage(
      id: data['conversation_id'],
      text: data['response_text'],
      isUser: false,
      timestamp: DateTime.now(),
      hasAudio: data['voice_response_audio'] != null,
      audioData: data['voice_response_audio'],
    ));
    
    _updateState(VoiceState.ready);
    
    // Auto-play voice response if available
    if (data['voice_response_audio'] != null) {
      _playVoiceResponse(data['voice_response_audio']);
    }
  }

  void _updateState(VoiceState newState) {
    _currentState = newState;
    notifyListeners();
  }
}
```

---

## 💬 **Chat History & Sessions**

### **Conversation List Screen**
```dart
class ConversationListScreen extends StatefulWidget {
  @override
  _ConversationListScreenState createState() => _ConversationListScreenState();
}

class _ConversationListScreenState extends State<ConversationListScreen> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      appBar: NovaAppBar(
        title: 'Nova TECH Conversations',
        actions: [
          IconButton(
            icon: Icon(Icons.search, color: NovaColors.textPrimary),
            onPressed: () => _navigateToSearch(),
          ),
        ],
      ),
      body: Consumer<ConversationProvider>(
        builder: (context, provider, child) {
          if (provider.conversations.isEmpty) {
            return _buildEmptyState();
          }
          
          return ListView.builder(
            padding: EdgeInsets.all(16),
            itemCount: provider.conversations.length,
            itemBuilder: (context, index) {
              final conversation = provider.conversations[index];
              return ConversationCard(
                conversation: conversation,
                onTap: () => _openConversation(conversation),
                onLongPress: () => _showConversationOptions(conversation),
              );
            },
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _startNewConversation(),
        backgroundColor: NovaColors.primaryBlue,
        child: Icon(Icons.add, color: NovaColors.textPrimary),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            Icons.chat_bubble_outline,
            size: 80,
            color: NovaColors.textMuted,
          ),
          SizedBox(height: 24),
          Text(
            'No conversations yet',
            style: NovaTextStyles.heading2.copyWith(
              color: NovaColors.textMuted,
            ),
          ),
          SizedBox(height: 16),
          Text(
            'Tap the voice button to start your first\nbusiness intelligence conversation',
            style: NovaTextStyles.bodyMedium,
            textAlign: TextAlign.center,
          ),
          SizedBox(height: 32),
          ElevatedButton.icon(
            onPressed: () => _startNewConversation(),
            icon: Icon(Icons.mic),
            label: Text('Start Voice Chat'),
          ),
        ],
      ),
    );
  }
}
```

### **Conversation Card Widget**
```dart
class ConversationCard extends StatelessWidget {
  final Conversation conversation;
  final VoidCallback? onTap;
  final VoidCallback? onLongPress;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: onTap,
        onLongPress: onLongPress,
        borderRadius: BorderRadius.circular(16),
        child: Padding(
          padding: EdgeInsets.all(16),
          child: Row(
            children: [
              // Conversation Icon
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: _getConversationColor(),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Icon(
                  _getConversationIcon(),
                  color: NovaColors.textPrimary,
                ),
              ),
              
              SizedBox(width: 16),
              
              // Conversation Details
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Title and Timestamp
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            conversation.title,
                            style: NovaTextStyles.bodyLarge.copyWith(
                              fontWeight: FontWeight.w600,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                        Text(
                          _formatTimestamp(conversation.lastMessageAt),
                          style: NovaTextStyles.bodyMedium.copyWith(
                            color: NovaColors.textMuted,
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                    
                    SizedBox(height: 4),
                    
                    // Preview and Message Count
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            conversation.preview,
                            style: NovaTextStyles.bodyMedium.copyWith(
                              color: NovaColors.textMuted,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                        if (conversation.unreadCount > 0) ...[
                          SizedBox(width: 8),
                          Container(
                            padding: EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                            decoration: BoxDecoration(
                              color: NovaColors.primaryBlue,
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: Text(
                              '${conversation.unreadCount}',
                              style: TextStyle(
                                color: NovaColors.textPrimary,
                                fontSize: 12,
                                fontWeight: FontWeight.w500,
                              ),
                            ),
                          ),
                        ],
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
```

---

## 🔔 **Notifications System**

### **Notifications Screen**
```dart
class NotificationsScreen extends StatefulWidget {
  @override
  _NotificationsScreenState createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> 
    with TickerProviderStateMixin {
  late TabController _tabController;
  NotificationCategory? _selectedCategory;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      appBar: NovaAppBar(
        title: 'Nova TECH Alerts',
        actions: [
          IconButton(
            icon: Icon(Icons.filter_list, color: NovaColors.textPrimary),
            onPressed: () => _showFilterDialog(),
          ),
          IconButton(
            icon: Icon(Icons.mark_email_read, color: NovaColors.textPrimary),
            onPressed: () => _markAllAsRead(),
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          indicatorColor: NovaColors.primaryBlue,
          labelColor: NovaColors.textPrimary,
          unselectedLabelColor: NovaColors.textMuted,
          tabs: [
            Tab(text: 'All'),
            Tab(text: 'Business'),
            Tab(text: 'AI Insights'),
          ],
        ),
      ),
      body: TabBarView(
        controller: _tabController,
        children: [
          _buildNotificationsList(null),
          _buildNotificationsList(NotificationCategory.businessAlerts),
          _buildNotificationsList(NotificationCategory.aiInsights),
        ],
      ),
    );
  }

  Widget _buildNotificationsList(NotificationCategory? category) {
    return Consumer<NotificationProvider>(
      builder: (context, provider, child) {
        final notifications = provider.getNotificationsByCategory(category);
        
        if (notifications.isEmpty) {
          return _buildEmptyState(category);
        }
        
        return ListView.builder(
          padding: EdgeInsets.all(16),
          itemCount: notifications.length,
          itemBuilder: (context, index) {
            final notification = notifications[index];
            return NotificationCard(
              notification: notification,
              onTap: () => _handleNotificationTap(notification),
              onDismiss: () => _dismissNotification(notification),
            );
          },
        );
      },
    );
  }
}
```

### **Notification Card Widget**
```dart
class NotificationCard extends StatelessWidget {
  final AppNotification notification;
  final VoidCallback? onTap;
  final VoidCallback? onDismiss;

  @override
  Widget build(BuildContext context) {
    return Dismissible(
      key: Key(notification.id),
      direction: DismissDirection.endToStart,
      onDismissed: (_) => onDismiss?.call(),
      background: Container(
        alignment: Alignment.centerRight,
        padding: EdgeInsets.only(right: 20),
        color: NovaColors.errorRed,
        child: Icon(Icons.delete, color: NovaColors.textPrimary),
      ),
      child: Card(
        margin: EdgeInsets.only(bottom: 12),
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(16),
          child: Container(
            padding: EdgeInsets.all(16),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(16),
              border: notification.isUnread
                  ? Border.all(color: NovaColors.primaryBlue, width: 2)
                  : null,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Header Row
                Row(
                  children: [
                    // Category Icon
                    Container(
                      width: 32,
                      height: 32,
                      decoration: BoxDecoration(
                        color: _getCategoryColor(notification.category),
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: Icon(
                        _getCategoryIcon(notification.category),
                        color: NovaColors.textPrimary,
                        size: 16,
                      ),
                    ),
                    
                    SizedBox(width: 12),
                    
                    // Title and Priority
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Expanded(
                                child: Text(
                                  notification.title,
                                  style: NovaTextStyles.bodyLarge.copyWith(
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                              ),
                              if (notification.priority == NotificationPriority.urgent)
                                Icon(Icons.priority_high, 
                                     color: NovaColors.errorRed, size: 16),
                            ],
                          ),
                          
                          Text(
                            _formatTimestamp(notification.createdAt),
                            style: NovaTextStyles.bodyMedium.copyWith(
                              color: NovaColors.textMuted,
                              fontSize: 12,
                            ),
                          ),
                        ],
                      ),
                    ),
                    
                    // Unread Indicator
                    if (notification.isUnread)
                      Container(
                        width: 8,
                        height: 8,
                        decoration: BoxDecoration(
                          color: NovaColors.primaryBlue,
                          shape: BoxShape.circle,
                        ),
                      ),
                  ],
                ),
                
                SizedBox(height: 12),
                
                // Message Content
                Text(
                  notification.message,
                  style: NovaTextStyles.bodyMedium,
                ),
                
                // Actions
                if (notification.actions.isNotEmpty) ...[
                  SizedBox(height: 16),
                  Wrap(
                    spacing: 8,
                    children: notification.actions.map((action) {
                      return OutlinedButton(
                        onPressed: () => _handleAction(action),
                        style: OutlinedButton.styleFrom(
                          side: BorderSide(color: NovaColors.primaryBlue),
                          foregroundColor: NovaColors.primaryBlue,
                        ),
                        child: Text(action.label),
                      );
                    }).toList(),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
```

---

## ⚙️ **Settings & Preferences**

### **Settings Screen**
```dart
class SettingsScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      appBar: NovaAppBar(title: 'Nova TECH Settings'),
      body: ListView(
        padding: EdgeInsets.all(16),
        children: [
          // Profile Section
          _buildProfileSection(context),
          
          SizedBox(height: 24),
          
          // Voice Settings
          _buildSettingsSection(
            context,
            title: 'Voice Assistant',
            icon: Icons.mic,
            children: [
              SettingsTile(
                title: 'Voice Preferences',
                subtitle: 'Change voice, speed, and language',
                leading: Icon(Icons.record_voice_over),
                onTap: () => _navigateToVoiceSettings(context),
              ),
              SettingsTile(
                title: 'Audio Quality',
                subtitle: 'High quality audio processing',
                leading: Icon(Icons.high_quality),
                trailing: Consumer<SettingsProvider>(
                  builder: (context, provider, child) {
                    return Switch(
                      value: provider.highQualityAudio,
                      onChanged: provider.setHighQualityAudio,
                      activeColor: NovaColors.primaryBlue,
                    );
                  },
                ),
              ),
            ],
          ),
          
          SizedBox(height: 24),
          
          // Notification Settings
          _buildSettingsSection(
            context,
            title: 'Notifications',
            icon: Icons.notifications,
            children: [
              SettingsTile(
                title: 'Notification Preferences',
                subtitle: 'Manage alerts and sounds',
                leading: Icon(Icons.tune),
                onTap: () => _navigateToNotificationSettings(context),
              ),
              SettingsTile(
                title: 'Push Notifications',
                subtitle: 'Receive business alerts',
                leading: Icon(Icons.push_pin),
                trailing: Consumer<SettingsProvider>(
                  builder: (context, provider, child) {
                    return Switch(
                      value: provider.pushNotificationsEnabled,
                      onChanged: provider.setPushNotifications,
                      activeColor: NovaColors.primaryBlue,
                    );
                  },
                ),
              ),
            ],
          ),
          
          SizedBox(height: 24),
          
          // App Settings
          _buildSettingsSection(
            context,
            title: 'App Preferences',
            icon: Icons.settings,
            children: [
              SettingsTile(
                title: 'Theme',
                subtitle: 'Nova TECH Dark Theme',
                leading: Icon(Icons.palette),
                trailing: Icon(Icons.check, color: NovaColors.successGreen),
              ),
              SettingsTile(
                title: 'Data Usage',
                subtitle: 'Manage offline and sync settings',
                leading: Icon(Icons.data_usage),
                onTap: () => _navigateToDataSettings(context),
              ),
            ],
          ),
          
          SizedBox(height: 24),
          
          // About Section
          _buildSettingsSection(
            context,
            title: 'About',
            icon: Icons.info,
            children: [
              SettingsTile(
                title: 'Nova TECH Business AI',
                subtitle: 'Version 1.0.0',
                leading: Icon(Icons.business),
                onTap: () => _showAboutDialog(context),
              ),
              SettingsTile(
                title: 'Help & Support',
                subtitle: 'Get help with the app',
                leading: Icon(Icons.help),
                onTap: () => _navigateToHelp(context),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildProfileSection(BuildContext context) {
    return Consumer<AuthProvider>(
      builder: (context, authProvider, child) {
        return Card(
          child: Padding(
            padding: EdgeInsets.all(20),
            child: Row(
              children: [
                // Profile Avatar
                CircleAvatar(
                  radius: 30,
                  backgroundColor: NovaColors.primaryBlue,
                  child: Text(
                    authProvider.user?.name?.substring(0, 1).toUpperCase() ?? 'U',
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: NovaColors.textPrimary,
                    ),
                  ),
                ),
                
                SizedBox(width: 16),
                
                // Profile Info
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        authProvider.user?.name ?? 'Business Owner',
                        style: NovaTextStyles.heading2,
                      ),
                      SizedBox(height: 4),
                      Text(
                        authProvider.user?.email ?? 'owner@novatech.com',
                        style: NovaTextStyles.bodyMedium.copyWith(
                          color: NovaColors.textMuted,
                        ),
                      ),
                    ],
                  ),
                ),
                
                // Edit Button
                IconButton(
                  onPressed: () => _navigateToProfile(context),
                  icon: Icon(Icons.edit, color: NovaColors.primaryBlue),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
```

---

## 📊 **State Management with Provider**

### **Main Providers Setup**
```dart
class ProviderSetup {
  static List<ChangeNotifierProvider> getProviders() {
    return [
      // Core Services
      ChangeNotifierProvider<AuthProvider>(
        create: (context) => AuthProvider(
          apiService: GetIt.instance<ApiService>(),
          storageService: GetIt.instance<StorageService>(),
        ),
      ),
      
      // Conversation Management
      ChangeNotifierProvider<ConversationProvider>(
        create: (context) => ConversationProvider(
          webSocketService: GetIt.instance<WebSocketService>(),
          audioService: GetIt.instance<AudioService>(),
          apiService: GetIt.instance<ApiService>(),
        ),
      ),
      
      // Notification Management
      ChangeNotifierProvider<NotificationProvider>(
        create: (context) => NotificationProvider(
          apiService: GetIt.instance<ApiService>(),
          storageService: GetIt.instance<StorageService>(),
        ),
      ),
      
      // Audio Management
      ChangeNotifierProvider<AudioProvider>(
        create: (context) => AudioProvider(
          audioService: GetIt.instance<AudioService>(),
        ),
      ),
      
      // Settings Management
      ChangeNotifierProvider<SettingsProvider>(
        create: (context) => SettingsProvider(
          storageService: GetIt.instance<StorageService>(),
        ),
      ),
      
      // Theme Management
      ChangeNotifierProvider<ThemeProvider>(
        create: (context) => ThemeProvider(),
      ),
    ];
  }
}
```

### **Audio Provider (Voice Interface State)**
```dart
class AudioProvider extends ChangeNotifier {
  final AudioService _audioService;
  
  bool _isRecording = false;
  bool _isPlaying = false;
  Duration _recordingDuration = Duration.zero;
  List<double> _audioLevels = [];
  String? _currentPlayingMessageId;
  
  AudioProvider(this._audioService) {
    _initializeAudioService();
  }

  // Getters
  bool get isRecording => _isRecording;
  bool get isPlaying => _isPlaying;
  Duration get recordingDuration => _recordingDuration;
  List<double> get audioLevels => _audioLevels;
  String? get currentPlayingMessageId => _currentPlayingMessageId;

  Future<void> startRecording() async {
    try {
      await _audioService.startRecording();
      _isRecording = true;
      _recordingDuration = Duration.zero;
      _startRecordingTimer();
      notifyListeners();
    } catch (e) {
      print('Failed to start recording: $e');
      rethrow;
    }
  }

  Future<Uint8List> stopRecording() async {
    try {
      final audioData = await _audioService.stopRecording();
      _isRecording = false;
      _stopRecordingTimer();
      notifyListeners();
      return audioData;
    } catch (e) {
      _isRecording = false;
      _stopRecordingTimer();
      notifyListeners();
      rethrow;
    }
  }

  Future<void> playAudio(String messageId, Uint8List audioData) async {
    try {
      // Stop any currently playing audio
      if (_isPlaying) {
        await _audioService.stopPlayback();
      }
      
      _isPlaying = true;
      _currentPlayingMessageId = messageId;
      notifyListeners();
      
      await _audioService.playAudio(audioData);
      
      _isPlaying = false;
      _currentPlayingMessageId = null;
      notifyListeners();
    } catch (e) {
      _isPlaying = false;
      _currentPlayingMessageId = null;
      notifyListeners();
      print('Failed to play audio: $e');
    }
  }

  void _startRecordingTimer() {
    Timer.periodic(Duration(milliseconds: 100), (timer) {
      if (!_isRecording) {
        timer.cancel();
        return;
      }
      
      _recordingDuration = _recordingDuration + Duration(milliseconds: 100);
      
      // Update audio levels for visualization
      _updateAudioLevels();
      
      notifyListeners();
    });
  }

  void _updateAudioLevels() {
    // Get audio levels from service or simulate
    final levels = _audioService.getCurrentAudioLevels();
    if (levels.isNotEmpty) {
      _audioLevels = levels;
    } else {
      // Simulate audio levels for visualization
      _audioLevels = List.generate(20, (index) => 
          math.Random().nextDouble() * 0.8 + 0.1);
    }
  }
}
```

---

## 🏗️ **Development Timeline**

### **Week 1: Foundation & Setup**
**Days 1-2: Project Setup**
- ✅ Create Flutter project with proper folder structure
- ✅ Set up dependency injection (GetIt)
- ✅ Configure Nova TECH theme and design system
- ✅ Set up Provider state management
- ✅ Configure navigation routing

**Days 3-4: Core Services**
- ✅ Implement API service for FastAPI integration
- ✅ Set up WebSocket service for real-time communication
- ✅ Implement local storage with Hive
- ✅ Set up audio recording/playback service
- ✅ Configure push notification service

**Days 5-7: Basic UI Framework**
- ✅ Create Nova TECH theme implementation
- ✅ Build reusable Nova components (buttons, cards, app bar)
- ✅ Implement bottom navigation structure
- ✅ Create basic screen layouts
- ✅ Set up splash screen and onboarding

### **Week 2: Voice Interface**
**Days 8-10: Voice Button & Recording**
- 🎯 Implement central voice button with animations
- 🎯 Build audio visualizer component
- 🎯 Create voice status overlay
- 🎯 Implement tap-to-talk functionality
- 🎯 Add audio level visualization

**Days 11-12: WebSocket Integration**
- 🎯 Connect to FastAPI WebSocket endpoints
- 🎯 Implement real-time status updates
- 🎯 Handle conversation state management
- 🎯 Add error handling and reconnection logic

**Days 13-14: AI Thinking States**
- 🎯 Implement AI thinking progress indicators
- 🎯 Add thinking sound effects (like ChatGPT)
- 🎯 Create function call tracking display
- 🎯 Build phase-based progress visualization

### **Week 3: Chat & Conversations**
**Days 15-17: Chat History**
- 🎯 Build conversation list screen
- 🎯 Implement message bubble components
- 🎯 Create audio message playback
- 🎯 Add conversation search functionality
- 🎯 Implement conversation management (delete, archive)

**Days 18-19: Session Management**
- 🎯 Implement conversation sessions
- 🎯 Add automatic conversation titles
- 🎯 Build conversation metadata tracking
- 🎯 Create session timeout handling

**Days 20-21: Voice Response Playback**
- 🎯 Implement automatic voice response playback
- 🎯 Add audio controls (pause, replay, speed)
- 🎯 Create voice response visualization
- 🎯 Handle multiple audio formats

### **Week 4: Notifications & Settings**
**Days 22-24: Notification System**
- 🎯 Build notifications list screen
- 🎯 Implement notification categories
- 🎯 Create interactive notification cards
- 🎯 Add notification filtering and search
- 🎯 Implement notification actions

**Days 25-26: Settings Screens**
- 🎯 Build main settings screen
- 🎯 Create voice preferences screen
- 🎯 Implement notification settings
- 🎯 Add user profile management
- 🎯 Create data usage settings

**Days 27-28: Polish & Testing**
- 🎯 Implement error handling throughout
- 🎯 Add loading states and animations
- 🎯 Test voice interface flow
- 🎯 Test real-time WebSocket communication
- 🎯 Performance optimization and testing

---

## 🚀 **Production Deployment**

### **1. Environment Configuration**
```dart
// config/environment.dart
class Environment {
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:8001',
  );
  
  static const String webSocketUrl = String.fromEnvironment(
    'WEBSOCKET_URL',
    defaultValue: 'ws://localhost:8001',
  );
  
  static const bool isProduction = bool.fromEnvironment(
    'PRODUCTION',
    defaultValue: false,
  );
  
  static const String appName = 'Nova TECH Business AI';
  static const String version = '1.0.0';
}
```

### **2. Build Configuration**
```yaml
# android/app/build.gradle
android {
    defaultConfig {
        applicationId "com.novatech.business.ai"
        minSdkVersion 21
        targetSdkVersion 33
        versionCode 1
        versionName "1.0.0"
    }
    
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled true
            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'
        }
    }
}
```

### **3. Performance Optimization**
```dart
// main.dart
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize services
  await ServiceLocator.initialize();
  
  // Configure app for production
  if (kReleaseMode) {
    // Disable debug prints
    debugPrint = (String? message, {int? wrapWidth}) {};
    
    // Configure error reporting
    FlutterError.onError = (FlutterErrorDetails details) {
      // Send to crash reporting service
      FirebaseCrashlytics.instance.recordFlutterError(details);
    };
  }
  
  runApp(NovaApp());
}
```

### **4. Security Considerations**
```dart
// security/app_security.dart
class AppSecurity {
  static void configureNetworkSecurity() {
    // Certificate pinning for production
    HttpOverrides.global = CustomHttpOverrides();
  }
  
  static void configureStorageSecurity() {
    // Encrypt sensitive data in local storage
    Hive.registerAdapter(EncryptedBoxAdapter());
  }
  
  static bool validateApiResponse(Map<String, dynamic> response) {
    // Validate API responses for security
    return response.containsKey('data') && 
           response.containsKey('timestamp');
  }
}
```

---

## 📊 **Key Performance Indicators**

### **Technical KPIs**
- **Voice Response Time**: < 3 seconds end-to-end
- **WebSocket Connection**: 99.9% uptime
- **Audio Quality**: 44.1kHz sampling rate
- **App Launch Time**: < 2 seconds cold start
- **Memory Usage**: < 150MB average
- **Battery Efficiency**: Minimal impact during voice recording

### **User Experience KPIs**
- **Voice Recognition Accuracy**: > 95%
- **AI Response Relevance**: > 90%
- **User Session Length**: Target 5+ minutes
- **Daily Active Usage**: Track conversation frequency
- **Feature Adoption**: Monitor voice vs text usage

### **Business Intelligence KPIs**
- **Query Processing Time**: < 5 seconds
- **Data Accuracy**: 99%+ business metrics accuracy
- **Insight Relevance**: User feedback > 4.5/5
- **Action Item Completion**: Track user follow-through

---

## 🔧 **Development Dependencies**

### **pubspec.yaml**
```yaml
name: nova_tech_business_ai
description: ChatGPT-style voice business intelligence app
version: 1.0.0+1

environment:
  sdk: ">=2.19.0 <4.0.0"
  flutter: ">=3.7.0"

dependencies:
  flutter:
    sdk: flutter
  
  # State Management
  provider: ^6.0.5
  
  # Networking
  dio: ^5.3.2
  web_socket_channel: ^2.4.0
  
  # Audio
  record: ^4.4.4
  audioplayers: ^5.2.1
  permission_handler: ^11.0.1
  
  # Storage
  hive: ^2.2.3
  hive_flutter: ^1.1.0
  shared_preferences: ^2.2.2
  
  # UI & Design
  flutter_animate: ^4.2.0
  lottie: ^2.7.0
  shimmer: ^3.0.0
  
  # Utilities
  get_it: ^7.6.4
  logger: ^2.0.2
  intl: ^0.18.1
  uuid: ^4.1.0
  
  # Firebase (for push notifications)
  firebase_core: ^2.17.0
  firebase_messaging: ^14.7.3
  firebase_crashlytics: ^3.4.3
  
  # Platform Integration
  package_info_plus: ^4.2.0
  device_info_plus: ^9.1.0

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^3.0.1
  hive_generator: ^2.0.1
  build_runner: ^2.4.7
  mockito: ^5.4.2
```

---

## 🎯 **Success Criteria**

### **Phase 1: MVP (Week 1-2)**
✅ **Core voice interface functional**
- Voice button with recording capability
- Real-time status updates via WebSocket
- Basic AI response playback

✅ **Essential screens implemented**
- Voice chat screen with Nova TECH theme
- Basic settings screen
- Simple conversation history

### **Phase 2: Feature Complete (Week 3-4)**
✅ **Full ChatGPT-style experience**
- Complete voice-to-voice conversation flow
- AI thinking states with sound effects
- Comprehensive chat history with search

✅ **Production-ready features**
- Complete notification system
- User preferences and settings
- Error handling and offline support

### **Phase 3: Production Launch**
✅ **Performance optimized**
- Smooth animations and transitions
- Efficient audio processing
- Minimal battery impact

✅ **Quality assurance**
- Comprehensive testing on multiple devices
- User acceptance testing
- Security review and compliance

---

## 📞 **Support & Maintenance**

### **Monitoring & Analytics**
- Implement Crashlytics for error tracking
- Add custom analytics for voice usage patterns
- Monitor WebSocket connection stability
- Track user engagement with AI features

### **Update Strategy**
- Weekly minor updates for improvements
- Monthly feature updates
- Quarterly major version releases
- Hot-fix capability for critical issues

### **User Feedback Loop**
- In-app feedback mechanism
- Voice interaction quality rating
- Feature request submission
- AI response accuracy reporting

---

**This comprehensive development plan provides everything needed to build a production-ready ChatGPT-style voice business intelligence app with Nova TECH branding. The implementation focuses on real-time voice interaction, professional dark blue design, and seamless integration with the existing FastAPI backend.**

**🚀 Ready for implementation with complete technical specifications, design guidelines, and production deployment strategy.**