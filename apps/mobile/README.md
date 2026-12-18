# 📱 NovaTech Business Intelligence Mobile App

> Part of the [NovaTech monorepo](../../README.md). Start the backend with `make up` from the repo root, then point the app at it with `--dart-define=API_HOST=<your-machine-ip>`.
> Voice-powered business intelligence assistant for e-commerce analytics and management

[![Flutter](https://img.shields.io/badge/Flutter-3.19-02569B?style=for-the-badge&logo=flutter)](https://flutter.dev/)
[![Dart](https://img.shields.io/badge/Dart-3.0+-0175C2?style=for-the-badge&logo=dart)](https://dart.dev/)
[![Android](https://img.shields.io/badge/Android-API_21+-3DDC84?style=for-the-badge&logo=android)](https://developer.android.com/)
[![iOS](https://img.shields.io/badge/iOS-12.0+-000000?style=for-the-badge&logo=ios)](https://developer.apple.com/ios/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

*🎓 University Graduation Project - Final Year Computer Science*

---

## ✨ Key Features

### 🎙️ **Voice Business Intelligence**
- 🗣️ **Speech-to-Speech Analytics** - Ask questions, get voice responses
- 📊 **Real-time Dashboards** - Sales, revenue, and customer metrics
- 📈 **Interactive Charts** - Visual data representation
- 🔍 **Voice Search** - Natural language business queries
- 🎯 **Smart Insights** - AI-powered business recommendations

### 📱 **Mobile-First Design**
- 🌟 **Modern UI/UX** - Clean, professional interface with Nova branding
- 🌙 **Dark/Light Themes** - Adaptive design system
- ⚡ **Smooth Animations** - Fluid transitions and micro-interactions
- 📱 **Responsive Layout** - Optimized for all screen sizes
- 🎨 **Futuristic Components** - Custom widgets with Nova aesthetic

### 🔊 **Advanced Audio Features**
- 🎤 **Voice Recording** - High-quality audio capture
- 🔊 **Audio Playback** - Crystal clear response playback
- 🎛️ **Audio Controls** - Volume, speed, and quality settings
- 📱 **Background Processing** - Continues voice processing in background
- 🔧 **Audio Debugging** - Comprehensive audio system diagnostics

### 🌐 **Business Management**
- 📊 **Analytics Dashboard** - Comprehensive business metrics
- 📋 **Order Management** - Track and manage orders on-the-go
- 👥 **Customer Insights** - Customer behavior and preferences
- 📈 **Sales Forecasting** - Predictive analytics for growth
- 💼 **Business Notifications** - Real-time alerts and updates

### 🔐 **Enterprise Security**
- 🛡️ **Secure Authentication** - JWT integration with backend
- 🔒 **Data Encryption** - End-to-end encrypted communications
- 👤 **User Profiles** - Personalized business settings
- 🚫 **Access Control** - Role-based permissions
- 📱 **Biometric Auth** - Fingerprint and face recognition

---

## 🏗️ App Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                NovaTech Flutter Mobile App                  │
├─────────────────────────────────────────────────────────────┤
│  🎙️ Voice Interface    📊 Dashboard    ⚙️ Settings        │
│  ├── Speech-to-Text    ├── Analytics   ├── Preferences      │
│  ├── Text-to-Speech    ├── Charts      ├── Audio Config     │
│  ├── Voice Commands    ├── Metrics     └── User Profile     │
│  └── Audio Controls    └── Reports                          │
│                               │                             │
│         📡 WebSocket & REST API Integration                 │
│                               │                             │
│  ┌─────────────────────────────┼─────────────────────────┐  │
│  │                             │                         │  │
│  🤖 FastAPI AI Service    🚀 Laravel Backend API         │
│  (Voice Processing)       (Business Data & Auth)          │
└─────────────────────────────────────────────────────────────┘
```

**Connected Services:**
- 🤖 **FastAPI AI Service** (`../fastapi-ecomm/`) - Voice processing and intelligence
- 🚀 **Laravel Backend** (`../backend/`) - Business data and authentication
- 🌐 **React Frontend** (`../final-project/`) - Shared user accounts

---

## 🚀 Quick Start

### Prerequisites
- **Flutter 3.19+** with Dart 3.0+
- **Android Studio / Xcode** for device development
- **Device/Emulator** with API 21+ (Android) or iOS 12.0+
- **Microphone permissions** for voice features

### 1. Environment Setup
```bash
# Verify Flutter installation
flutter doctor

# Clone and navigate to Flutter app
cd apps/mobile

# Get dependencies
flutter pub get

# Generate necessary files
flutter packages pub run build_runner build
```

### 2. Configuration
```bash
# Copy configuration template
cp lib/core/config/app_config.example.dart lib/core/config/app_config.dart

# Edit configuration file
nano lib/core/config/app_config.dart
```

**Configure API Endpoints:**
```dart
class AppConfig {
  // Backend Services
  static const String laravelBaseUrl = 'http://10.0.2.2:8000/api'; // Android emulator
  static const String fastApiBaseUrl = 'http://10.0.2.2:3001/api/v1';
  static const String websocketUrl = 'ws://10.0.2.2:3001/ws';
  
  // Audio Settings
  static const bool enableVoiceFeatures = true;
  static const int maxRecordingDuration = 60; // seconds
  static const String audioFormat = 'wav';
  
  // App Settings
  static const String appName = 'NovaTech Business AI';
  static const bool enableDebugMode = true;
}
```

### 3. Run the App
```bash
# Check connected devices
flutter devices

# Run on Android
flutter run -d android

# Run on iOS
flutter run -d ios

# Run in debug mode with hot reload
flutter run --debug
```

### 4. Build for Production
```bash
# Build Android APK
flutter build apk --release

# Build Android App Bundle
flutter build appbundle --release

# Build iOS (requires macOS & Xcode)
flutter build ios --release
```

---

## 🛠️ Tech Stack

### **Core Framework**
- 📱 **Flutter 3.19** - Google's UI toolkit for mobile development
- 🎯 **Dart 3.0+** - Modern language with null safety
- 🏗️ **Provider 6.0** - State management solution
- 🎨 **Material Design 3** - Google's design system

### **Audio & Voice Processing**
- 🎤 **Flutter Sound 9.2** - Professional audio recording
- 🔊 **AudioPlayers 5.2** - Cross-platform audio playback
- 🎛️ **Permission Handler** - Audio permissions management
- 📱 **Platform Channels** - Native audio integration

### **Networking & Integration**
- 🌐 **Dio 5.3** - HTTP client for REST APIs
- 🔌 **WebSocket Channel** - Real-time communication
- 📡 **HTTP 1.1** - Standard HTTP requests
- 🔐 **JWT Integration** - Secure authentication

### **Storage & Persistence**
- 💾 **Hive 2.2** - Lightweight, fast NoSQL database
- 🗂️ **Shared Preferences** - Simple key-value storage
- 📁 **Path Provider** - File system access
- 💽 **Local Storage** - Offline data caching

### **UI & Animation**
- ✨ **Flutter Animate** - Advanced animations
- 🎬 **Lottie** - Complex animations from After Effects
- ⚡ **Shimmer** - Loading placeholders
- 🎨 **Custom Widgets** - Nova-branded components

### **Development & Quality**
- 🧪 **Flutter Test** - Unit and widget testing
- 🔍 **Mockito** - Mocking for tests
- 📋 **Flutter Lints** - Code quality rules
- 🛠️ **Build Runner** - Code generation

---

## 📁 Project Structure

```
lib/
├── app/                          # App configuration
│   ├── app.dart                 # Main app widget
│   ├── router/                  # Navigation routing
│   └── theme/                   # App theming
├── core/                        # Core functionality
│   ├── config/                  # App configuration
│   ├── constants/               # App constants
│   └── utils/                   # Utility functions
├── data/                        # Data layer
│   ├── models/                  # Data models
│   ├── repositories/            # Data repositories
│   └── services/                # API services
├── presentation/                # UI layer
│   ├── providers/               # State management
│   ├── screens/                 # App screens
│   └── widgets/                 # Reusable widgets
└── main.dart                    # App entry point

Key Screens:
├── auth/                        # Authentication
│   ├── login_screen.dart       # Login interface
│   └── onboarding_screen.dart  # App introduction
├── main/                        # Main interface
│   └── main_screen.dart        # Primary dashboard
├── voice/                       # Voice features
│   ├── voice_chat_screen.dart  # Voice conversations
│   ├── voice_call_screen.dart  # Voice calls
│   └── voice_settings_screen.dart # Audio settings
├── conversations/               # Chat management
├── notifications/               # Push notifications
└── settings/                    # App preferences
```

---

## 🎙️ Voice Features

### **Speech Recognition**
```dart
// Voice input processing
class VoiceService {
  Future<String> startRecording() async {
    // Initialize audio recording
    await _recorder.startRecorder();
    return 'Recording started...';
  }
  
  Future<String> processVoiceQuery(String audioPath) async {
    // Send to FastAPI for processing
    final response = await dio.post('/voice/query', 
      data: FormData.fromMap({
        'audio_file': await MultipartFile.fromFile(audioPath),
      })
    );
    return response.data['transcription'];
  }
}
```

### **Text-to-Speech**
```dart
// Voice response playback
class AudioPlayerService {
  Future<void> playVoiceResponse(String audioUrl) async {
    await _audioPlayer.play(UrlSource(audioUrl));
    _notifyListeners('audio_playing');
  }
  
  Future<void> setPlaybackSpeed(double speed) async {
    await _audioPlayer.setPlaybackRate(speed);
  }
}
```

---

## 📊 Business Intelligence Features

### **Analytics Dashboard**
- 📈 **Revenue Tracking** - Real-time sales monitoring
- 📊 **Customer Metrics** - User engagement analytics
- 📋 **Order Analytics** - Purchase patterns and trends
- 🎯 **Performance KPIs** - Key business indicators

### **Voice Commands**
```
"Show me today's sales"
"How many orders this week?"
"Top selling products"
"Customer satisfaction ratings"
"Revenue compared to last month"
```

### **Smart Notifications**
- 🔔 **Sales Alerts** - Important sales milestones
- 📱 **Order Updates** - New orders and status changes  
- 📊 **Performance Reports** - Daily/weekly summaries
- ⚠️ **System Alerts** - Critical business notifications

---

## 🧪 Testing & Development

### **Development Commands**
```bash
# Run with hot reload
flutter run --debug

# Run tests
flutter test

# Build for testing
flutter build apk --debug

# Analyze code quality
flutter analyze

# Format code
dart format .

# Generate build files
flutter packages pub run build_runner build
```

### **Testing Strategy**
```bash
# Unit tests
flutter test test/unit/

# Widget tests  
flutter test test/widget/

# Integration tests
flutter test test/integration/

# Test with coverage
flutter test --coverage
```

---

## 📱 Platform Support

### **Android**
- **Minimum SDK**: API 21 (Android 5.0)
- **Target SDK**: API 34 (Android 14)
- **Permissions**: Microphone, Internet, Storage
- **Features**: Voice input, Background processing

### **iOS**
- **Minimum Version**: iOS 12.0
- **Target Version**: iOS 17.0
- **Permissions**: Microphone, Network, Background App Refresh
- **Features**: Siri Shortcuts, Background Audio

---

## 🔧 Configuration

### **Audio Settings**
```dart
// Audio configuration
class AudioConfig {
  static const int sampleRate = 44100;
  static const int channels = 1;
  static const String codec = 'aacMP4';
  static const int bitRate = 128000;
}
```

### **Network Configuration**
```dart
// API client setup
class ApiClient {
  static final dio = Dio(BaseOptions(
    baseUrl: AppConfig.laravelBaseUrl,
    connectTimeout: Duration(seconds: 30),
    receiveTimeout: Duration(seconds: 30),
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
  ));
}
```

---

## 📚 Integration & Ecosystem

This Flutter app completes the **NovaTech E-Commerce Ecosystem**:

### **🤖 FastAPI AI Service Integration** (`../fastapi-ecomm/`)
- **Voice Processing**: Speech-to-text and text-to-speech
- **Business Analytics**: AI-powered insights and reports
- **WebSocket Communication**: Real-time data updates
- **Conversation Memory**: Context-aware interactions

### **🚀 Laravel Backend Integration** (`../backend/`)
- **Authentication**: Shared JWT tokens with web frontend
- **Business Data**: Orders, customers, products, analytics
- **Real-time Sync**: Live dashboard updates
- **User Management**: Profile and preferences

### **🌐 React Frontend Compatibility** (`../final-project/`)
- **Shared Authentication**: Same user accounts
- **Data Synchronization**: Consistent business metrics
- **Complementary Features**: Web admin + Mobile intelligence

---

## 🤝 Contributing

This is a university graduation project showcasing modern Flutter development.

### **Development Standards**
- **Dart Style Guide** - Official Dart conventions
- **Flutter Best Practices** - Widget lifecycle and state management
- **Provider Pattern** - Predictable state management
- **Clean Architecture** - Separation of concerns
- **Null Safety** - Full null safety implementation

### **Code Quality**
```bash
# Format code
dart format .

# Analyze code
flutter analyze

# Run linter
dart run custom_lint

# Check dependencies
flutter pub deps
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../../LICENSE) file for details.

---

## 👨‍🎓 Academic Achievement

**NovaTech Business Intelligence Mobile App**  
*Final Year Computer Science Project*  
*University Graduation Project - 2024*

**Technical Implementation:**
- ✅ **Cross-platform Mobile Development** - Flutter for iOS and Android
- ✅ **Voice Processing Integration** - Advanced audio recording and playback
- ✅ **Real-time Business Intelligence** - WebSocket-powered analytics
- ✅ **Modern UI/UX Design** - Material Design 3 with custom theming
- ✅ **Enterprise Mobile Architecture** - Scalable, maintainable codebase
- ✅ **Multi-service Integration** - Seamless connection with backend services

**🎯 Demonstrates expertise in mobile development, voice processing, business intelligence, and cross-platform Flutter development.**

---

**📱 Transforming business intelligence through voice-powered mobile technology!**