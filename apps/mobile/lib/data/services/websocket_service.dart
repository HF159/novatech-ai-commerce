import 'dart:async';
import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:web_socket_channel/io.dart';
import 'package:logger/logger.dart';
import '../../core/constants/api_endpoints.dart';
import '../../core/constants/app_constants.dart';

class WebSocketService {
  WebSocketChannel? _channel;
  StreamSubscription? _subscription;
  final StreamController<Map<String, dynamic>> _messageController = 
      StreamController.broadcast();
  final StreamController<WebSocketConnectionState> _connectionController = 
      StreamController.broadcast();

  final Logger _logger = Logger();
  Timer? _reconnectTimer;
  Timer? _heartbeatTimer;
  
  String? _currentUserId;
  bool _isConnecting = false;
  int _reconnectAttempts = 0;
  static const int _maxReconnectAttempts = 5;
  static const Duration _heartbeatInterval = Duration(seconds: 30);

  // Streams
  Stream<Map<String, dynamic>> get messageStream => _messageController.stream;
  Stream<WebSocketConnectionState> get connectionStateStream => 
      _connectionController.stream;

  // Current state
  WebSocketConnectionState _connectionState = WebSocketConnectionState.disconnected;
  WebSocketConnectionState get connectionState => _connectionState;
  bool get isConnected => _connectionState == WebSocketConnectionState.connected;

  Future<void> connect(String userId) async {
    if (_isConnecting || isConnected) return;

    _currentUserId = userId;
    _isConnecting = true;
    _updateConnectionState(WebSocketConnectionState.connecting);

    try {
      final uri = Uri.parse('${ApiEndpoints.webSocketBase}/conversation/$userId');
      _logger.i('Connecting to WebSocket: $uri');
      
      _channel = IOWebSocketChannel.connect(
        uri,
        protocols: ['chat'],
        connectTimeout: const Duration(seconds: 10),
      );

      _subscription = _channel!.stream.listen(
        _onMessage,
        onError: _onError,
        onDone: _onDone,
        cancelOnError: false,
      );

      // Send connection handshake
      _sendMessage({
        'type': 'connection',
        'action': 'connect',
        'user_id': userId,
        'timestamp': DateTime.now().toIso8601String(),
      });

      _updateConnectionState(WebSocketConnectionState.connected);
      _isConnecting = false;
      _reconnectAttempts = 0;
      
      // Start heartbeat
      _startHeartbeat();
      
      _logger.i('WebSocket connected successfully');
    } catch (e) {
      _logger.e('Failed to connect WebSocket: $e');
      _isConnecting = false;
      _updateConnectionState(WebSocketConnectionState.error);
      _scheduleReconnect();
    }
  }

  void _onMessage(dynamic data) {
    try {
      final message = json.decode(data) as Map<String, dynamic>;
      _logger.d('WebSocket message received: ${message['type']}');
      
      // Handle special message types
      switch (message['type']) {
        case 'connection_ack':
          _logger.i('WebSocket connection acknowledged');
          break;
        case 'heartbeat_response':
          _logger.d('Heartbeat response received');
          break;
        case 'error':
          _logger.e('WebSocket error: ${message['message']}');
          break;
        default:
          // Forward to message stream
          _messageController.add(message);
      }
    } catch (e) {
      _logger.e('Failed to parse WebSocket message: $e');
    }
  }

  void _onError(error) {
    _logger.e('WebSocket error: $error');
    _updateConnectionState(WebSocketConnectionState.error);
    _scheduleReconnect();
  }

  void _onDone() {
    _logger.w('WebSocket connection closed');
    _updateConnectionState(WebSocketConnectionState.disconnected);
    _heartbeatTimer?.cancel();
    _scheduleReconnect();
  }

  void _updateConnectionState(WebSocketConnectionState state) {
    if (_connectionState != state) {
      _connectionState = state;
      _connectionController.add(state);
    }
  }

  void _startHeartbeat() {
    _heartbeatTimer?.cancel();
    _heartbeatTimer = Timer.periodic(_heartbeatInterval, (timer) {
      if (isConnected) {
        _sendMessage({
          'type': 'heartbeat',
          'timestamp': DateTime.now().toIso8601String(),
        });
      } else {
        timer.cancel();
      }
    });
  }

  void _scheduleReconnect() {
    if (_reconnectAttempts >= _maxReconnectAttempts) {
      _logger.w('Max reconnection attempts reached');
      _updateConnectionState(WebSocketConnectionState.failed);
      return;
    }

    _reconnectTimer?.cancel();
    
    final delay = Duration(
      seconds: AppConstants.webSocketReconnectDelay.inSeconds * 
                (_reconnectAttempts + 1),
    );
    
    _logger.i('Scheduling WebSocket reconnect in ${delay.inSeconds} seconds');
    
    _reconnectTimer = Timer(delay, () {
      _reconnectAttempts++;
      _logger.i('Attempting WebSocket reconnect (${_reconnectAttempts}/$_maxReconnectAttempts)');
      
      if (_currentUserId != null) {
        disconnect();
        connect(_currentUserId!);
      }
    });
  }

  void sendMessage(Map<String, dynamic> message) {
    if (!isConnected) {
      _logger.w('Cannot send message: WebSocket not connected');
      return;
    }

    _sendMessage({
      ...message,
      'timestamp': DateTime.now().toIso8601String(),
    });
  }

  void _sendMessage(Map<String, dynamic> message) {
    try {
      final jsonMessage = json.encode(message);
      _channel?.sink.add(jsonMessage);
      _logger.d('WebSocket message sent: ${message['type']}');
    } catch (e) {
      _logger.e('Failed to send WebSocket message: $e');
    }
  }

  // Conversation-specific methods
  void sendConversationUpdate({
    required String conversationId,
    required String action,
    Map<String, dynamic>? data,
  }) {
    sendMessage({
      'type': 'conversation_update',
      'conversation_id': conversationId,
      'action': action,
      'data': data,
    });
  }

  void sendTypingIndicator({
    required String conversationId,
    required bool isTyping,
  }) {
    sendMessage({
      'type': 'typing_indicator',
      'conversation_id': conversationId,
      'is_typing': isTyping,
    });
  }

  void sendVoiceStatus({
    required String conversationId,
    required String status,
    Map<String, dynamic>? data,
  }) {
    sendMessage({
      'type': 'voice_status',
      'conversation_id': conversationId,
      'status': status,
      'data': data,
    });
  }

  // Voice recording updates
  void sendVoiceRecordingStarted(String conversationId) {
    sendVoiceStatus(
      conversationId: conversationId,
      status: 'recording_started',
    );
  }

  void sendVoiceRecordingStopped(String conversationId) {
    sendVoiceStatus(
      conversationId: conversationId,
      status: 'recording_stopped',
    );
  }

  void sendVoiceProcessingUpdate({
    required String conversationId,
    required String phase,
    double? progress,
  }) {
    sendVoiceStatus(
      conversationId: conversationId,
      status: 'processing',
      data: {
        'phase': phase,
        'progress': progress,
      },
    );
  }

  // Notification methods
  void subscribeToNotifications() {
    sendMessage({
      'type': 'subscribe',
      'channel': 'notifications',
    });
  }

  void unsubscribeFromNotifications() {
    sendMessage({
      'type': 'unsubscribe',
      'channel': 'notifications',
    });
  }

  // Connection management
  Future<void> reconnect() async {
    if (_currentUserId != null) {
      disconnect();
      await Future.delayed(const Duration(milliseconds: 500));
      await connect(_currentUserId!);
    }
  }

  void forceReconnect() {
    _reconnectAttempts = 0;
    reconnect();
  }

  Future<void> disconnect() async {
    _logger.i('Disconnecting WebSocket');
    
    _reconnectTimer?.cancel();
    _heartbeatTimer?.cancel();
    
    if (isConnected) {
      // Send disconnect message
      _sendMessage({
        'type': 'connection',
        'action': 'disconnect',
        'user_id': _currentUserId,
      });
    }

    await _subscription?.cancel();
    await _channel?.sink.close();
    
    _channel = null;
    _subscription = null;
    _currentUserId = null;
    _isConnecting = false;
    _reconnectAttempts = 0;
    
    _updateConnectionState(WebSocketConnectionState.disconnected);
  }

  void dispose() {
    disconnect();
    _messageController.close();
    _connectionController.close();
  }

  // Helper methods for specific message types
  bool isConversationMessage(Map<String, dynamic> message) {
    return message['type'] == 'conversation_update' ||
           message['type'] == 'conversation_status' ||
           message['type'] == 'conversation_complete' ||
           message['type'] == 'conversation_error';
  }

  bool isVoiceMessage(Map<String, dynamic> message) {
    return message['type'] == 'voice_status' ||
           message['type'] == 'ai_thinking' ||
           message['type'] == 'voice_response_ready';
  }

  bool isNotificationMessage(Map<String, dynamic> message) {
    return message['type'] == 'notification' ||
           message['type'] == 'notification_update';
  }

  String? getConversationId(Map<String, dynamic> message) {
    return message['conversation_id'] as String?;
  }

  String? getMessageType(Map<String, dynamic> message) {
    return message['type'] as String?;
  }

  Map<String, dynamic>? getMessageData(Map<String, dynamic> message) {
    return message['data'] as Map<String, dynamic>?;
  }
}

enum WebSocketConnectionState {
  disconnected,
  connecting,
  connected,
  error,
  failed,
}