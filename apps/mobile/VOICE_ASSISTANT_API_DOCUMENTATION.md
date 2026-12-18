# Voice Assistant API Documentation for Flutter Integration

## Overview

This document provides comprehensive documentation for integrating the Voice Assistant API endpoints with Flutter mobile applications. The FastAPI AI service provides powerful speech-to-speech business intelligence capabilities designed for business owners and managers.

**Base URL**: `http://localhost:8001/api/v1/voice`

## System Architecture

### Voice Processing Pipeline
1. **Audio Input** → Flutter app records user's voice query
2. **Upload & Transcription** → FastAPI converts speech to text using OpenAI Whisper
3. **Business Intelligence Analysis** → AI analyzes query and accesses business data
4. **Response Generation** → AI creates comprehensive business insights
5. **Speech Synthesis** → Convert AI response to natural speech using OpenAI TTS
6. **Audio Output** → Stream audio response back to Flutter app

### Supported Features
- **Speech-to-Speech Processing**: Complete voice query workflow
- **Business Intelligence**: Sales analytics, inventory insights, customer data
- **Voice Customization**: Multiple TTS voices with user preferences
- **Audio Format Support**: WAV, MP3, M4A, OGG, WebM
- **Real-time Processing**: < 5 seconds for typical business queries

---

## Core Voice Assistant Endpoints

### 1. Process Complete Voice Query

**Endpoint**: `POST /query`

**Purpose**: Complete speech-to-speech processing for business intelligence queries

#### Request Format
```
Content-Type: multipart/form-data

Parameters:
- audio_file: UploadFile (required) - Audio file containing voice query
- voice_preference: string (optional, default: "alloy") - Preferred TTS voice for response
```

#### Flutter Implementation Example
```dart
import 'dart:io';
import 'package:http/http.dart' as http;
import 'package:path/path.dart' as path;

Future<Map<String, dynamic>> processVoiceQuery({
  required File audioFile,
  String voicePreference = 'alloy'
}) async {
  var request = http.MultipartRequest(
    'POST', 
    Uri.parse('http://localhost:8001/api/v1/voice/query')
  );
  
  request.files.add(await http.MultipartFile.fromPath(
    'audio_file',
    audioFile.path,
    filename: path.basename(audioFile.path),
  ));
  
  request.fields['voice_preference'] = voicePreference;
  
  var response = await request.send();
  if (response.statusCode == 200) {
    var responseData = await response.stream.bytesToString();
    return jsonDecode(responseData);
  } else {
    throw Exception('Failed to process voice query: ${response.statusCode}');
  }
}
```

#### Response Format
```json
{
  "query_id": "voice_123",
  "user_id": "demo_user",
  "audio_format": "wav",
  "audio_duration": 5.2,
  "transcribed_text": "What are today's sales numbers?",
  "transcription_confidence": 0.95,
  "query_type": "sales_trends",
  "extracted_parameters": {
    "time_frame": "today",
    "metric": "sales",
    "confidence": 0.9
  },
  "response_text": "Today's sales are performing exceptionally well. You've generated $2,450 in revenue from 18 orders, which represents a 15% increase compared to yesterday. Your average order value is $136, and electronics category is leading with 60% of total sales.",
  "response_audio": "base64_encoded_mp3_audio_data",
  "processing_time": 3.8,
  "tokens_used": 150,
  "created_at": "2023-12-01T10:30:00Z",
  "processed_at": "2023-12-01T10:30:03Z"
}
```

#### Error Responses
```json
{
  "detail": "Invalid file type. Please upload an audio file."
}
```

---

### 2. Audio Transcription Only

**Endpoint**: `POST /transcribe`

**Purpose**: Convert speech to text without AI processing

#### Request Format
```
Content-Type: multipart/form-data

Parameters:
- audio_file: UploadFile (required) - Audio file to transcribe
```

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> transcribeAudio(File audioFile) async {
  var request = http.MultipartRequest(
    'POST', 
    Uri.parse('http://localhost:8001/api/v1/voice/transcribe')
  );
  
  request.files.add(await http.MultipartFile.fromPath(
    'audio_file',
    audioFile.path,
  ));
  
  var response = await request.send();
  if (response.statusCode == 200) {
    return jsonDecode(await response.stream.bytesToString());
  }
  throw Exception('Transcription failed');
}
```

#### Response Format
```json
{
  "transcription": {
    "text": "Show me this month's inventory report",
    "confidence": 0.92,
    "language": "en",
    "duration": 3.5
  },
  "audio_info": {
    "duration_seconds": 3.5,
    "sample_rate": 16000,
    "channels": 1,
    "format": "wav",
    "size_bytes": 112000,
    "bit_depth": 16
  },
  "user_id": "demo_user"
}
```

---

### 3. Text-to-Speech Synthesis

**Endpoint**: `POST /synthesize`

**Purpose**: Convert text to speech audio

#### Request Format
```
Content-Type: application/x-www-form-urlencoded

Parameters:
- text: string (required, max 4000 chars) - Text to convert to speech
- voice: string (optional, default: "alloy") - Voice model to use
```

#### Flutter Implementation
```dart
Future<Uint8List> synthesizeSpeech({
  required String text,
  String voice = 'alloy'
}) async {
  var response = await http.post(
    Uri.parse('http://localhost:8001/api/v1/voice/synthesize'),
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
    body: {
      'text': text,
      'voice': voice,
    },
  );
  
  if (response.statusCode == 200) {
    return response.bodyBytes; // MP3 audio data
  }
  throw Exception('Speech synthesis failed');
}

// Play audio using audioplayers package
Future<void> playAudioFromBytes(Uint8List audioBytes) async {
  final player = AudioPlayer();
  await player.play(BytesSource(audioBytes));
}
```

#### Response
- **Content-Type**: `audio/mpeg`
- **Body**: MP3 audio file binary data
- **Headers**: 
  - `Content-Disposition: attachment; filename=speech.mp3`
  - `Content-Length: [audio_size_bytes]`

---

### 4. Available Voices

**Endpoint**: `GET /voices`

**Purpose**: Get list of available TTS voices and recommendations

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getAvailableVoices() async {
  var response = await http.get(
    Uri.parse('http://localhost:8001/api/v1/voice/voices'),
  );
  
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get voices');
}
```

#### Response Format
```json
{
  "voices": [
    {"id": "alloy", "name": "Alloy", "description": "Neutral, professional"},
    {"id": "echo", "name": "Echo", "description": "Warm, friendly"},
    {"id": "fable", "name": "Fable", "description": "Expressive, storytelling"},
    {"id": "onyx", "name": "Onyx", "description": "Deep, authoritative"},
    {"id": "nova", "name": "Nova", "description": "Energetic, dynamic"},
    {"id": "shimmer", "name": "Shimmer", "description": "Bright, clear"}
  ],
  "default_voice": "alloy",
  "recommended_voices": {
    "business": "onyx",
    "friendly": "nova", 
    "professional": "alloy"
  }
}
```

---

### 5. Voice Query History

**Endpoint**: `GET /history`

**Purpose**: Retrieve user's voice query history with pagination

#### Request Parameters
```
Query Parameters:
- limit: int (optional, default: 20, max: 100) - Number of queries to return
- offset: int (optional, default: 0) - Offset for pagination
```

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getVoiceHistory({
  int limit = 20,
  int offset = 0
}) async {
  var uri = Uri.parse('http://localhost:8001/api/v1/voice/history').replace(
    queryParameters: {
      'limit': limit.toString(),
      'offset': offset.toString(),
    },
  );
  
  var response = await http.get(uri);
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get voice history');
}
```

#### Response Format
```json
{
  "voice_queries": [
    {
      "query_id": "voice_123",
      "user_id": "demo_user",
      "transcribed_text": "What are today's sales?",
      "query_type": "sales_trends",
      "response_text": "Today's sales are $2,450...",
      "processing_time": 3.8,
      "created_at": "2023-12-01T10:30:00Z"
    }
  ],
  "total_queries": 45,
  "limit": 20,
  "offset": 0,
  "has_more": true
}
```

---

### 6. Audio Validation

**Endpoint**: `POST /validate-audio`

**Purpose**: Validate audio file format and quality before processing

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> validateAudio(File audioFile) async {
  var request = http.MultipartRequest(
    'POST', 
    Uri.parse('http://localhost:8001/api/v1/voice/validate-audio')
  );
  
  request.files.add(await http.MultipartFile.fromPath(
    'audio_file',
    audioFile.path,
  ));
  
  var response = await request.send();
  return jsonDecode(await response.stream.bytesToString());
}
```

#### Response Format
```json
{
  "valid": true,
  "audio_info": {
    "duration_seconds": 5.2,
    "sample_rate": 44100,
    "channels": 2,
    "format": "wav",
    "size_bytes": 459200,
    "bit_depth": 16
  },
  "quality_checks": {
    "format_valid": true,
    "size_ok": true,
    "duration_ok": true,
    "sample_rate_ok": true,
    "not_empty": true
  },
  "recommendations": []
}
```

---

### 7. Voice Assistant Statistics

**Endpoint**: `GET /stats`

**Purpose**: Get usage statistics and performance metrics

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getVoiceStats() async {
  var response = await http.get(
    Uri.parse('http://localhost:8001/api/v1/voice/stats'),
  );
  
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get statistics');
}
```

#### Response Format
```json
{
  "user_id": "demo_user",
  "total_voice_queries": 145,
  "recent_queries_30d": 23,
  "avg_processing_time_seconds": 3.2,
  "query_type_distribution": {
    "sales_trends": 45,
    "inventory_analysis": 32,
    "customer_insights": 28,
    "performance_metrics": 25,
    "forecasting": 15
  },
  "supported_formats": ["audio/wav", "audio/mp3", "audio/m4a"],
  "max_audio_duration": 300,
  "last_updated": "2023-12-01T10:30:00Z"
}
```

---

### 8. User Voice Settings

**Endpoint**: `GET /settings`

**Purpose**: Get user's voice assistant preferences

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getVoiceSettings() async {
  var response = await http.get(
    Uri.parse('http://localhost:8001/api/v1/voice/settings'),
  );
  
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get settings');
}
```

#### Response Format
```json
{
  "user_id": "demo_user",
  "preferred_voice": "alloy",
  "speech_speed": 1.0,
  "auto_play_responses": true,
  "voice_input_timeout": 5,
  "background_noise_reduction": true,
  "response_language": "en",
  "voice_activation_enabled": false,
  "created_at": "2023-11-01T00:00:00Z",
  "updated_at": "2023-12-01T10:30:00Z"
}
```

**Endpoint**: `PUT /settings`

**Purpose**: Update user's voice assistant preferences

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> updateVoiceSettings({
  String preferredVoice = 'alloy',
  double speechSpeed = 1.0,
  bool autoPlayResponses = true,
  int voiceInputTimeout = 5,
  bool backgroundNoiseReduction = true,
  String responseLanguage = 'en',
  bool voiceActivationEnabled = false,
}) async {
  var response = await http.put(
    Uri.parse('http://localhost:8001/api/v1/voice/settings'),
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
    body: {
      'preferred_voice': preferredVoice,
      'speech_speed': speechSpeed.toString(),
      'auto_play_responses': autoPlayResponses.toString(),
      'voice_input_timeout': voiceInputTimeout.toString(),
      'background_noise_reduction': backgroundNoiseReduction.toString(),
      'response_language': responseLanguage,
      'voice_activation_enabled': voiceActivationEnabled.toString(),
    },
  );
  
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to update settings');
}
```

---

### 9. Health Check

**Endpoint**: `GET /health`

**Purpose**: Check voice assistant service health and capabilities

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> checkVoiceHealth() async {
  var response = await http.get(
    Uri.parse('http://localhost:8001/api/v1/voice/health'),
  );
  
  return jsonDecode(response.body);
}
```

#### Response Format
```json
{
  "status": "healthy",
  "services": {
    "voice_assistant": "operational",
    "speech_synthesis": "working",
    "openai_whisper": "available",
    "openai_tts": "available"
  },
  "capabilities": [
    "speech_to_text",
    "text_to_speech",
    "business_query_analysis",
    "voice_business_intelligence"
  ],
  "supported_formats": ["audio/wav", "audio/mp3", "audio/m4a"],
  "max_audio_duration": 300,
  "timestamp": "2023-12-01T10:30:00Z"
}
```

---

### 10. Test Voice Settings

**Endpoint**: `POST /test-voice`

**Purpose**: Test voice settings with sample text

#### Flutter Implementation
```dart
Future<Uint8List> testVoice({
  String text = 'Hello, this is a voice test.',
  String voice = 'alloy'
}) async {
  var response = await http.post(
    Uri.parse('http://localhost:8001/api/v1/voice/test-voice'),
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
    body: {
      'text': text,
      'voice': voice,
    },
  );
  
  if (response.statusCode == 200) {
    return response.bodyBytes; // MP3 audio data
  }
  throw Exception('Voice test failed');
}
```

---

## Voice Call Processing Endpoints

### 11. Upload Voice Call

**Endpoint**: `POST /api/v1/voice-calls/upload`

**Purpose**: Upload and analyze complete voice calls for business insights

#### Request Format
```
Content-Type: multipart/form-data

Parameters:
- audio_file: UploadFile (required) - Voice call recording
- call_type: string (optional, default: "business_query") - Type of call
- description: string (optional, max 500 chars) - Call description
```

#### Call Types
```
- "business_query": Business analytics and data queries
- "customer_support": Customer service and support calls  
- "team_meeting": Team meetings and collaboration
- "voice_memo": Personal voice memos and notes
- "emergency": Emergency or urgent business matters
- "general": General business conversations
```

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> uploadVoiceCall({
  required File audioFile,
  String callType = 'business_query',
  String? description,
}) async {
  var request = http.MultipartRequest(
    'POST', 
    Uri.parse('http://localhost:8001/api/v1/voice-calls/upload')
  );
  
  request.files.add(await http.MultipartFile.fromPath(
    'audio_file',
    audioFile.path,
  ));
  
  request.fields['call_type'] = callType;
  if (description != null) {
    request.fields['description'] = description;
  }
  
  var response = await request.send();
  if (response.statusCode == 200) {
    return jsonDecode(await response.stream.bytesToString());
  }
  throw Exception('Voice call upload failed');
}
```

#### Response Format
```json
{
  "call_id": "call_abc123",
  "status": "completed",
  "processing_time": 15.7,
  "audio_duration": 180.5,
  "segments_count": 12,
  "analysis_summary": "Business planning discussion covering Q4 revenue projections, inventory optimization, and customer retention strategies. Key decision points identified around pricing adjustments and marketing budget allocation.",
  "key_topics": [
    "Q4 revenue projections",
    "inventory optimization", 
    "customer retention",
    "pricing strategy",
    "marketing budget"
  ],
  "action_items": [
    "Review pricing strategy for electronics category",
    "Prepare inventory forecast for Q1 2024",
    "Schedule customer retention campaign meeting"
  ],
  "business_insights": [
    "Electronics showing 15% growth potential",
    "Inventory turnover could improve by 20%",
    "Customer retention rate at 68%, target 75%"
  ],
  "priority_level": "medium",
  "follow_up_actions": [
    {
      "action": "Review pricing analysis",
      "due_date": "2023-12-15",
      "assigned_to": "owner",
      "priority": "high"
    }
  ]
}
```

---

### 12. Voice Call History

**Endpoint**: `GET /api/v1/voice-calls/history`

#### Query Parameters
```
- limit: int (1-100, default: 10) - Number of calls to return
- call_type: string (optional) - Filter by call type
- status: string (optional) - Filter by status
- days: int (1-365, default: 30) - Date range filter
```

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getCallHistory({
  int limit = 10,
  String? callType,
  String? status,
  int days = 30,
}) async {
  var queryParams = <String, String>{
    'limit': limit.toString(),
    'days': days.toString(),
  };
  
  if (callType != null) queryParams['call_type'] = callType;
  if (status != null) queryParams['status'] = status;
  
  var uri = Uri.parse('http://localhost:8001/api/v1/voice-calls/history')
      .replace(queryParameters: queryParams);
  
  var response = await http.get(uri);
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get call history');
}
```

---

### 13. Call Analytics

**Endpoint**: `GET /api/v1/voice-calls/analytics`

#### Flutter Implementation
```dart
Future<Map<String, dynamic>> getCallAnalytics({int days = 30}) async {
  var uri = Uri.parse('http://localhost:8001/api/v1/voice-calls/analytics')
      .replace(queryParameters: {'days': days.toString()});
  
  var response = await http.get(uri);
  if (response.statusCode == 200) {
    return jsonDecode(response.body);
  }
  throw Exception('Failed to get analytics');
}
```

#### Response Format
```json
{
  "total_calls": 45,
  "total_duration": 2700.5,
  "average_duration": 60.0,
  "sentiment_distribution": {
    "positive": 28,
    "neutral": 15,
    "negative": 2
  },
  "call_types": {
    "business_query": 25,
    "team_meeting": 12,
    "customer_support": 5,
    "voice_memo": 3
  },
  "priority_distribution": {
    "low": 15,
    "medium": 20,
    "high": 8,
    "urgent": 2
  },
  "analysis_period_days": 30
}
```

---

## Flutter Integration Guidelines

### 1. Audio Recording Setup

```dart
import 'package:record/record.dart';

class VoiceRecorderService {
  final Record _record = Record();
  
  Future<bool> hasPermissions() async {
    return await _record.hasPermission();
  }
  
  Future<void> startRecording(String filePath) async {
    if (await hasPermissions()) {
      await _record.start(
        path: filePath,
        encoder: AudioEncoder.wav,
        bitRate: 128000,
        samplingRate: 16000,
      );
    }
  }
  
  Future<String?> stopRecording() async {
    return await _record.stop();
  }
}
```

### 2. Audio Playback Setup

```dart
import 'package:audioplayers/audioplayers.dart';

class AudioPlayerService {
  final AudioPlayer _player = AudioPlayer();
  
  Future<void> playFromBytes(Uint8List audioBytes) async {
    await _player.play(BytesSource(audioBytes));
  }
  
  Future<void> playFromUrl(String url) async {
    await _player.play(UrlSource(url));
  }
  
  Future<void> stop() async {
    await _player.stop();
  }
}
```

### 3. Complete Voice Assistant Service

```dart
class VoiceAssistantService {
  static const String baseUrl = 'http://localhost:8001/api/v1/voice';
  
  final VoiceRecorderService _recorder = VoiceRecorderService();
  final AudioPlayerService _player = AudioPlayerService();
  
  Future<void> processVoiceQuery() async {
    try {
      // 1. Record audio
      String audioPath = await _getAudioPath();
      await _recorder.startRecording(audioPath);
      
      // Wait for user to finish speaking
      await Future.delayed(Duration(seconds: 5));
      
      await _recorder.stopRecording();
      
      // 2. Process with API
      File audioFile = File(audioPath);
      var result = await processVoiceQuery(audioFile: audioFile);
      
      // 3. Play response
      if (result['response_audio'] != null) {
        Uint8List audioBytes = base64Decode(result['response_audio']);
        await _player.playFromBytes(audioBytes);
      }
      
    } catch (e) {
      print('Voice processing error: $e');
    }
  }
  
  String _getAudioPath() {
    // Implementation to get temporary file path
    return '/path/to/temp/audio.wav';
  }
}
```

### 4. Error Handling

```dart
class VoiceApiException implements Exception {
  final String message;
  final int statusCode;
  
  VoiceApiException(this.message, this.statusCode);
  
  @override
  String toString() => 'VoiceApiException: $message (Status: $statusCode)';
}

Future<T> handleVoiceApiCall<T>(Future<T> Function() apiCall) async {
  try {
    return await apiCall();
  } on http.ClientException catch (e) {
    throw VoiceApiException('Network error: ${e.message}', 0);
  } catch (e) {
    throw VoiceApiException('Unexpected error: $e', 500);
  }
}
```

### 5. State Management (Provider Example)

```dart
class VoiceAssistantProvider extends ChangeNotifier {
  bool _isRecording = false;
  bool _isProcessing = false;
  String? _lastTranscription;
  String? _lastResponse;
  
  bool get isRecording => _isRecording;
  bool get isProcessing => _isProcessing;
  String? get lastTranscription => _lastTranscription;
  String? get lastResponse => _lastResponse;
  
  Future<void> startVoiceQuery() async {
    _isRecording = true;
    notifyListeners();
    
    try {
      // Implementation
      _isRecording = false;
      _isProcessing = true;
      notifyListeners();
      
      // Process query
      // Update _lastTranscription and _lastResponse
      
    } finally {
      _isProcessing = false;
      notifyListeners();
    }
  }
}
```

## Technical Requirements

### Dependencies
```yaml
dependencies:
  http: ^1.1.0
  record: ^4.4.4
  audioplayers: ^5.2.1
  permission_handler: ^11.0.1
  path_provider: ^2.1.1
```

### Permissions (Android)
```xml
<!-- android/app/src/main/AndroidManifest.xml -->
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" />
```

### Permissions (iOS)
```xml
<!-- ios/Runner/Info.plist -->
<key>NSMicrophoneUsageDescription</key>
<string>This app needs microphone access for voice queries</string>
```

## Best Practices

### 1. Audio Quality
- Use WAV format for best transcription accuracy
- Minimum sample rate: 16kHz  
- Maximum file size: 25MB
- Maximum duration: 5 minutes

### 2. User Experience
- Show visual feedback during recording
- Display transcription to confirm accuracy
- Provide audio playback controls
- Handle network timeouts gracefully

### 3. Performance
- Implement audio compression for large files
- Cache voice settings locally
- Use background processing for long operations
- Implement retry logic for failed requests

### 4. Security
- Validate audio files before upload
- Implement request timeouts
- Handle authentication tokens properly
- Sanitize user inputs

This documentation provides everything needed to integrate the Voice Assistant API with Flutter applications. The system supports comprehensive business intelligence queries through natural speech interaction, making it perfect for business owners who need quick access to their data and insights.