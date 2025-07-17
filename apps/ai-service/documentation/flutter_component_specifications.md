# Flutter Component Specifications

## Overview

This document provides detailed specifications for all Flutter components based on our implemented FastAPI backend and available Laravel API endpoints. All 69+ Laravel endpoints are available, making the app fully functional.

## 🏗️ **Architecture Overview**

### **State Management**
- **Provider Pattern** for state management
- **Repository Pattern** for data access
- **Service Layer** for business logic
- **WebSocket Manager** for real-time updates

### **Data Flow**
```
Flutter UI → Repository → Service → FastAPI → Laravel API
                ↓
           State Updates → UI Refresh
```

## 📱 **Screen Components**

### **1. Dashboard Screen**
**File**: `lib/screens/dashboard_screen.dart`

#### **Components:**
```dart
class DashboardScreen extends StatefulWidget {
  @override
  _DashboardScreenState createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  // Dashboard state management
}
```

#### **Widgets:**
- **BusinessOverviewCard**: Sales, orders, customers summary
- **NotificationSummaryCard**: Recent notifications overview
- **VoiceQuickActions**: Voice recording buttons
- **BusinessHoursIndicator**: Open/closed status
- **AIInsightsWidget**: Key business insights

#### **Data Sources:**
- `GET /api/admin/dashboard/stats` - Business overview
- `GET /api/admin/orders/stats` - Order statistics
- `GET /api/admin/products/stats` - Product statistics
- `GET /api/admin/users/stats` - Customer statistics
- `GET /api/v1/memory/current` - AI insights
- `GET /api/v1/business-hours/current` - Business hours status

### **2. Voice Interface Screen**
**File**: `lib/screens/voice_interface_screen.dart`

#### **Components:**
```dart
class VoiceInterfaceScreen extends StatefulWidget {
  @override
  _VoiceInterfaceScreenState createState() => _VoiceInterfaceScreenState();
}
```

#### **Widgets:**
- **VoiceRecordingButton**: Record voice queries
- **VoiceCallUpload**: Upload phone recordings
- **TranscriptionDisplay**: Real-time transcription
- **AIResponseDisplay**: AI responses and insights
- **VoiceHistoryList**: Previous voice interactions

#### **Services:**
- **VoiceRecordingService**: Audio recording management
- **VoiceUploadService**: File upload handling
- **TranscriptionService**: Real-time transcription

#### **Data Sources:**
- `POST /api/v1/voice-calls/upload` - Voice call upload
- `GET /api/v1/voice-calls/history` - Voice call history
- `POST /api/v1/voice-calls/analyze` - Voice analysis
- `GET /api/v1/voice-calls/search` - Voice search

### **3. Chat Screen**
**File**: `lib/screens/chat_screen.dart`

#### **Components:**
```dart
class ChatScreen extends StatefulWidget {
  @override
  _ChatScreenState createState() => _ChatScreenState();
}
```

#### **Widgets:**
- **ChatMessageList**: Conversation history
- **MessageInput**: Text input with send button
- **TypingIndicator**: AI typing status
- **BusinessDataDisplay**: Formatted business data
- **RecommendationCards**: AI recommendations

#### **Services:**
- **ChatService**: Message handling
- **WebSocketService**: Real-time communication

#### **Data Sources:**
- `GET /api/v1/chat/history` - Chat history
- `POST /api/v1/chat/message` - Send message
- `WebSocket /ws/chat` - Real-time chat

### **4. Notifications Screen**
**File**: `lib/screens/notifications_screen.dart`

#### **Components:**
```dart
class NotificationsScreen extends StatefulWidget {
  @override
  _NotificationsScreenState createState() => _NotificationsScreenState();
}
```

#### **Widgets:**
- **NotificationTabs**: 9 notification types
- **NotificationCard**: Individual notification display
- **NotificationFilter**: Filter by type/priority
- **NotificationActions**: Mark read/delete actions
- **UnreadCounter**: Notification count badge

#### **Notification Types (9 Tabs):**
1. **Active Alerts** - Urgent notifications
2. **Sales Alerts** - Sales performance
3. **Inventory Alerts** - Stock warnings
4. **Customer Alerts** - Customer service
5. **Order Alerts** - Order status updates
6. **System Alerts** - Technical issues
7. **Reports** - Daily/weekly summaries
8. **Reminders** - Follow-up actions
9. **All Notifications** - Complete history

#### **Data Sources:**
- `GET /api/v1/business-hours/notifications` - All notifications
- `POST /api/v1/business-hours/notifications` - Create notification
- `PATCH /api/v1/business-hours/notifications/{id}` - Update notification
- `DELETE /api/v1/business-hours/notifications/{id}` - Delete notification

### **5. Analytics Screen**
**File**: `lib/screens/analytics_screen.dart`

#### **Components:**
```dart
class AnalyticsScreen extends StatefulWidget {
  @override
  _AnalyticsScreenState createState() => _AnalyticsScreenState();
}
```

#### **Widgets:**
- **BusinessMetricsChart**: Sales/revenue charts
- **VoiceAnalyticsChart**: Voice call analytics
- **PerformanceTrends**: Trend analysis
- **ExportButton**: Report export
- **DateRangePicker**: Time period selection

#### **Data Sources:**
- `GET /api/admin/orders` - Order analytics
- `GET /api/admin/products` - Product performance
- `GET /api/admin/users` - Customer analytics
- `GET /api/v1/voice-calls/analytics` - Voice analytics
- `GET /api/v1/memory/analytics` - AI performance

### **6. Settings Screen**
**File**: `lib/screens/settings_screen.dart`

#### **Components:**
```dart
class SettingsScreen extends StatefulWidget {
  @override
  _SettingsScreenState createState() => _SettingsScreenState();
}
```

#### **Widgets:**
- **BusinessHoursSettings**: Weekly schedule
- **NotificationPreferences**: Notification settings
- **AIPersonalitySettings**: AI communication style
- **MemoryOptimization**: Memory management
- **ProfileSettings**: User profile

#### **Data Sources:**
- `GET /api/auth/user` - User profile
- `PUT /api/auth/profile` - Update profile
- `PUT /api/auth/password` - Change password
- `GET /api/v1/business-hours/settings` - Business hours
- `PUT /api/v1/business-hours/settings` - Update business hours

## 🎨 **Component Specifications**

### **VoiceRecordingButton**
```dart
class VoiceRecordingButton extends StatefulWidget {
  final Function(String) onRecordingComplete;
  final bool isEnabled;
  
  @override
  _VoiceRecordingButtonState createState() => _VoiceRecordingButtonState();
}

class _VoiceRecordingButtonState extends State<VoiceRecordingButton> 
    with SingleTickerProviderStateMixin {
  
  bool _isRecording = false;
  late AnimationController _animationController;
  late Animation<double> _scaleAnimation;
  
  @override
  void initState() {
    super.initState();
    _animationController = AnimationController(
      duration: Duration(milliseconds: 150),
      vsync: this,
    );
    _scaleAnimation = Tween<double>(begin: 1.0, end: 1.2).animate(
      CurvedAnimation(parent: _animationController, curve: Curves.easeInOut),
    );
  }
  
  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _scaleAnimation,
      builder: (context, child) {
        return Transform.scale(
          scale: _scaleAnimation.value,
          child: GestureDetector(
            onTapDown: _startRecording,
            onTapUp: _stopRecording,
            onTapCancel: _stopRecording,
            child: Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: _isRecording ? Colors.red : Colors.blue,
                boxShadow: [
                  BoxShadow(
                    color: Colors.black26,
                    blurRadius: 8,
                    offset: Offset(0, 2),
                  ),
                ],
              ),
              child: Icon(
                _isRecording ? Icons.mic : Icons.mic_none,
                color: Colors.white,
                size: 32,
              ),
            ),
          ),
        );
      },
    );
  }
}
```

### **NotificationCard**
```dart
class NotificationCard extends StatelessWidget {
  final NotificationModel notification;
  final VoidCallback onTap;
  final VoidCallback onMarkRead;
  final VoidCallback onDelete;
  
  const NotificationCard({
    Key? key,
    required this.notification,
    required this.onTap,
    required this.onMarkRead,
    required this.onDelete,
  }) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: ListTile(
        leading: _buildPriorityIcon(),
        title: Text(
          notification.title,
          style: TextStyle(
            fontWeight: notification.isRead ? FontWeight.normal : FontWeight.bold,
          ),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(notification.message),
            SizedBox(height: 4),
            Text(
              _formatTimestamp(notification.timestamp),
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
          ],
        ),
        trailing: PopupMenuButton<String>(
          onSelected: (value) {
            switch (value) {
              case 'mark_read':
                onMarkRead();
                break;
              case 'delete':
                onDelete();
                break;
            }
          },
          itemBuilder: (context) => [
            PopupMenuItem(
              value: 'mark_read',
              child: Text(notification.isRead ? 'Mark Unread' : 'Mark Read'),
            ),
            PopupMenuItem(
              value: 'delete',
              child: Text('Delete'),
            ),
          ],
        ),
        onTap: onTap,
      ),
    );
  }
  
  Widget _buildPriorityIcon() {
    Color color;
    IconData icon;
    
    switch (notification.priority) {
      case 'critical':
        color = Colors.red;
        icon = Icons.error;
        break;
      case 'urgent':
        color = Colors.orange;
        icon = Icons.warning;
        break;
      case 'high':
        color = Colors.yellow;
        icon = Icons.priority_high;
        break;
      case 'medium':
        color = Colors.blue;
        icon = Icons.info;
        break;
      default:
        color = Colors.grey;
        icon = Icons.notifications;
    }
    
    return CircleAvatar(
      backgroundColor: color,
      child: Icon(icon, color: Colors.white, size: 18),
    );
  }
}
```

### **BusinessMetricsChart**
```dart
class BusinessMetricsChart extends StatelessWidget {
  final List<ChartData> data;
  final String title;
  final ChartType chartType;
  
  const BusinessMetricsChart({
    Key? key,
    required this.data,
    required this.title,
    required this.chartType,
  }) : super(key: key);
  
  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            SizedBox(height: 16),
            Container(
              height: 200,
              child: _buildChart(),
            ),
          ],
        ),
      ),
    );
  }
  
  Widget _buildChart() {
    switch (chartType) {
      case ChartType.line:
        return LineChart(
          LineChartData(
            gridData: FlGridData(show: true),
            titlesData: FlTitlesData(show: true),
            borderData: FlBorderData(show: true),
            lineBarsData: [
              LineChartBarData(
                spots: data.map((point) => FlSpot(point.x, point.y)).toList(),
                isCurved: true,
                colors: [Colors.blue],
                barWidth: 3,
                belowBarData: BarAreaData(show: true, colors: [Colors.blue.withOpacity(0.3)]),
              ),
            ],
          ),
        );
      case ChartType.bar:
        return BarChart(
          BarChartData(
            alignment: BarChartAlignment.spaceAround,
            maxY: data.map((d) => d.y).reduce((a, b) => a > b ? a : b) * 1.2,
            barTouchData: BarTouchData(enabled: true),
            titlesData: FlTitlesData(show: true),
            borderData: FlBorderData(show: false),
            barGroups: data.asMap().entries.map((entry) {
              return BarChartGroupData(
                x: entry.key,
                barRods: [
                  BarChartRodData(
                    y: entry.value.y,
                    colors: [Colors.blue],
                    width: 20,
                  ),
                ],
              );
            }).toList(),
          ),
        );
      default:
        return Container();
    }
  }
}
```

## 🔧 **Services**

### **VoiceService**
```dart
class VoiceService {
  final ApiClient _apiClient;
  final AudioRecorder _audioRecorder;
  
  VoiceService(this._apiClient, this._audioRecorder);
  
  Future<String> startRecording() async {
    final permission = await Permission.microphone.request();
    if (!permission.isGranted) {
      throw Exception('Microphone permission denied');
    }
    
    final path = await _audioRecorder.start();
    return path;
  }
  
  Future<void> stopRecording() async {
    await _audioRecorder.stop();
  }
  
  Future<VoiceCallResponse> uploadVoiceCall(String filePath) async {
    final bytes = await File(filePath).readAsBytes();
    
    final response = await _apiClient.post(
      '/api/v1/voice-calls/upload',
      data: {
        'audio_data': base64Encode(bytes),
        'audio_format': 'wav',
        'call_type': 'business_query',
      },
    );
    
    return VoiceCallResponse.fromJson(response.data);
  }
  
  Future<List<VoiceCallRecord>> getVoiceHistory() async {
    final response = await _apiClient.get('/api/v1/voice-calls/history');
    return (response.data as List)
        .map((item) => VoiceCallRecord.fromJson(item))
        .toList();
  }
}
```

### **NotificationService**
```dart
class NotificationService {
  final ApiClient _apiClient;
  final FlutterLocalNotificationsPlugin _localNotifications;
  
  NotificationService(this._apiClient, this._localNotifications);
  
  Future<void> initializeNotifications() async {
    const androidInitialize = AndroidInitializationSettings('@mipmap/ic_launcher');
    const iosInitialize = IOSInitializationSettings();
    const initializationSettings = InitializationSettings(
      android: androidInitialize,
      iOS: iosInitialize,
    );
    
    await _localNotifications.initialize(initializationSettings);
  }
  
  Future<List<NotificationModel>> getNotifications({
    String? type,
    int? limit,
    int? offset,
  }) async {
    final response = await _apiClient.get(
      '/api/v1/business-hours/notifications',
      queryParameters: {
        if (type != null) 'type': type,
        if (limit != null) 'limit': limit,
        if (offset != null) 'offset': offset,
      },
    );
    
    return (response.data as List)
        .map((item) => NotificationModel.fromJson(item))
        .toList();
  }
  
  Future<void> markAsRead(String notificationId) async {
    await _apiClient.patch(
      '/api/v1/business-hours/notifications/$notificationId',
      data: {'is_read': true},
    );
  }
  
  Future<void> deleteNotification(String notificationId) async {
    await _apiClient.delete(
      '/api/v1/business-hours/notifications/$notificationId',
    );
  }
  
  Future<void> showLocalNotification(NotificationModel notification) async {
    const androidDetails = AndroidNotificationDetails(
      'business_alerts',
      'Business Alerts',
      'Important business notifications',
      importance: Importance.high,
      priority: Priority.high,
    );
    
    const iosDetails = IOSNotificationDetails();
    
    const notificationDetails = NotificationDetails(
      android: androidDetails,
      iOS: iosDetails,
    );
    
    await _localNotifications.show(
      notification.id.hashCode,
      notification.title,
      notification.message,
      notificationDetails,
    );
  }
}
```

### **ChatService**
```dart
class ChatService {
  final ApiClient _apiClient;
  final WebSocketService _webSocketService;
  
  ChatService(this._apiClient, this._webSocketService);
  
  Future<List<ChatMessage>> getChatHistory({
    int? limit,
    int? offset,
  }) async {
    final response = await _apiClient.get(
      '/api/v1/chat/history',
      queryParameters: {
        if (limit != null) 'limit': limit,
        if (offset != null) 'offset': offset,
      },
    );
    
    return (response.data as List)
        .map((item) => ChatMessage.fromJson(item))
        .toList();
  }
  
  Future<ChatMessage> sendMessage(String content) async {
    final response = await _apiClient.post(
      '/api/v1/chat/message',
      data: {'content': content},
    );
    
    return ChatMessage.fromJson(response.data);
  }
  
  Stream<ChatMessage> getChatStream() {
    return _webSocketService.connect('/ws/chat')
        .map((data) => ChatMessage.fromJson(data));
  }
}
```

## 🎯 **Navigation Structure**

### **Main Navigation**
```dart
class MainNavigator extends StatefulWidget {
  @override
  _MainNavigatorState createState() => _MainNavigatorState();
}

class _MainNavigatorState extends State<MainNavigator> {
  int _selectedIndex = 0;
  
  final List<Widget> _screens = [
    DashboardScreen(),
    VoiceInterfaceScreen(),
    ChatScreen(),
    NotificationsScreen(),
    AnalyticsScreen(),
    SettingsScreen(),
  ];
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _screens[_selectedIndex],
      bottomNavigationBar: BottomNavigationBar(
        type: BottomNavigationBarType.fixed,
        currentIndex: _selectedIndex,
        onTap: (index) => setState(() => _selectedIndex = index),
        items: [
          BottomNavigationBarItem(
            icon: Icon(Icons.dashboard),
            label: 'Dashboard',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.mic),
            label: 'Voice',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.chat),
            label: 'Chat',
          ),
          BottomNavigationBarItem(
            icon: Stack(
              children: [
                Icon(Icons.notifications),
                if (_hasUnreadNotifications)
                  Positioned(
                    right: 0,
                    top: 0,
                    child: Container(
                      padding: EdgeInsets.all(2),
                      decoration: BoxDecoration(
                        color: Colors.red,
                        borderRadius: BorderRadius.circular(8),
                      ),
                      constraints: BoxConstraints(
                        minWidth: 12,
                        minHeight: 12,
                      ),
                      child: Text(
                        '$_unreadCount',
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 8,
                        ),
                        textAlign: TextAlign.center,
                      ),
                    ),
                  ),
              ],
            ),
            label: 'Notifications',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.analytics),
            label: 'Analytics',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.settings),
            label: 'Settings',
          ),
        ],
      ),
    );
  }
}
```

## 📊 **Data Models**

### **NotificationModel**
```dart
class NotificationModel {
  final String id;
  final String type;
  final String title;
  final String message;
  final String priority;
  final bool isRead;
  final DateTime timestamp;
  final DateTime? scheduledFor;
  final Map<String, dynamic>? metadata;
  
  NotificationModel({
    required this.id,
    required this.type,
    required this.title,
    required this.message,
    required this.priority,
    required this.isRead,
    required this.timestamp,
    this.scheduledFor,
    this.metadata,
  });
  
  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    return NotificationModel(
      id: json['id'],
      type: json['type'],
      title: json['title'],
      message: json['message'],
      priority: json['priority'],
      isRead: json['is_read'],
      timestamp: DateTime.parse(json['timestamp']),
      scheduledFor: json['scheduled_for'] != null 
          ? DateTime.parse(json['scheduled_for']) 
          : null,
      metadata: json['metadata'],
    );
  }
}
```

### **VoiceCallRecord**
```dart
class VoiceCallRecord {
  final String id;
  final String audioFormat;
  final double duration;
  final String transcription;
  final String? summary;
  final String? sentiment;
  final List<String> topics;
  final DateTime timestamp;
  final Map<String, dynamic>? analysis;
  
  VoiceCallRecord({
    required this.id,
    required this.audioFormat,
    required this.duration,
    required this.transcription,
    this.summary,
    this.sentiment,
    required this.topics,
    required this.timestamp,
    this.analysis,
  });
  
  factory VoiceCallRecord.fromJson(Map<String, dynamic> json) {
    return VoiceCallRecord(
      id: json['id'],
      audioFormat: json['audio_format'],
      duration: json['duration'].toDouble(),
      transcription: json['transcription'],
      summary: json['summary'],
      sentiment: json['sentiment'],
      topics: List<String>.from(json['topics']),
      timestamp: DateTime.parse(json['timestamp']),
      analysis: json['analysis'],
    );
  }
}
```

### **ChatMessage**
```dart
class ChatMessage {
  final String id;
  final String role;
  final String content;
  final DateTime timestamp;
  final List<String>? recommendations;
  final Map<String, dynamic>? businessData;
  
  ChatMessage({
    required this.id,
    required this.role,
    required this.content,
    required this.timestamp,
    this.recommendations,
    this.businessData,
  });
  
  factory ChatMessage.fromJson(Map<String, dynamic> json) {
    return ChatMessage(
      id: json['id'],
      role: json['role'],
      content: json['content'],
      timestamp: DateTime.parse(json['timestamp']),
      recommendations: json['recommendations'] != null 
          ? List<String>.from(json['recommendations'])
          : null,
      businessData: json['business_data'],
    );
  }
}
```

## 🔐 **Authentication**

### **AuthService**
```dart
class AuthService {
  final ApiClient _apiClient;
  final SecureStorage _secureStorage;
  
  AuthService(this._apiClient, this._secureStorage);
  
  Future<AuthResponse> login(String email, String password) async {
    final response = await _apiClient.post(
      '/api/auth/login',
      data: {
        'email': email,
        'password': password,
      },
    );
    
    final authResponse = AuthResponse.fromJson(response.data);
    
    await _secureStorage.write(
      key: 'auth_token',
      value: authResponse.token,
    );
    
    return authResponse;
  }
  
  Future<void> logout() async {
    await _apiClient.post('/api/auth/logout');
    await _secureStorage.delete(key: 'auth_token');
  }
  
  Future<String?> getStoredToken() async {
    return await _secureStorage.read(key: 'auth_token');
  }
  
  Future<User> getCurrentUser() async {
    final response = await _apiClient.get('/api/auth/user');
    return User.fromJson(response.data);
  }
}
```

## 📱 **Complete App Structure**

### **Dependencies (pubspec.yaml)**
```yaml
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
  
  # Storage
  flutter_secure_storage: ^9.0.0
  shared_preferences: ^2.2.2
  
  # Notifications
  flutter_local_notifications: ^16.3.0
  
  # Charts
  fl_chart: ^0.65.0
  
  # UI Components
  flutter_slidable: ^3.0.0
  pull_to_refresh: ^2.0.0
  
  # Permissions
  permission_handler: ^11.1.0
  
  # Utilities
  intl: ^0.18.1
  path_provider: ^2.1.1
```

This comprehensive Flutter component specification provides:

1. **Complete Screen Components** with detailed widget structures
2. **Service Layer** for API integration and business logic
3. **Data Models** for all entities
4. **Navigation Structure** with bottom navigation
5. **Authentication System** with secure token storage
6. **Real-time Features** with WebSocket support
7. **Voice Processing** with recording and upload
8. **Notification System** with local notifications
9. **Charts and Analytics** with interactive displays
10. **Complete Dependencies** for full functionality

All features are backed by existing Laravel API endpoints and implemented FastAPI services, making this a fully functional business intelligence mobile application.