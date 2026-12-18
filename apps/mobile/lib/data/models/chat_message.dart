class ChatMessage {
  final String id;
  final String text;
  final bool isUser;
  final DateTime timestamp;
  final bool isVoice;
  final bool isError;
  final String? audioUrl;
  final String? audioData;

  ChatMessage({
    String? id,
    required this.text,
    required this.isUser,
    required this.timestamp,
    this.isVoice = false,
    this.isError = false,
    this.audioUrl,
    this.audioData,
  }) : id = id ?? DateTime.now().millisecondsSinceEpoch.toString();

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'text': text,
      'isUser': isUser,
      'timestamp': timestamp.toIso8601String(),
      'isVoice': isVoice,
      'isError': isError,
      'audioUrl': audioUrl,
      'audioData': audioData,
    };
  }

  factory ChatMessage.fromJson(Map<String, dynamic> json) {
    return ChatMessage(
      id: json['id'],
      text: json['text'],
      isUser: json['isUser'],
      timestamp: DateTime.parse(json['timestamp']),
      isVoice: json['isVoice'] ?? false,
      isError: json['isError'] ?? false,
      audioUrl: json['audioUrl'],
      audioData: json['audioData'],
    );
  }

  ChatMessage copyWith({
    String? id,
    String? text,
    bool? isUser,
    DateTime? timestamp,
    bool? isVoice,
    bool? isError,
    String? audioUrl,
    String? audioData,
  }) {
    return ChatMessage(
      id: id ?? this.id,
      text: text ?? this.text,
      isUser: isUser ?? this.isUser,
      timestamp: timestamp ?? this.timestamp,
      isVoice: isVoice ?? this.isVoice,
      isError: isError ?? this.isError,
      audioUrl: audioUrl ?? this.audioUrl,
      audioData: audioData ?? this.audioData,
    );
  }

  @override
  bool operator ==(Object other) {
    if (identical(this, other)) return true;
    return other is ChatMessage && other.id == id;
  }

  @override
  int get hashCode => id.hashCode;

  @override
  String toString() {
    return 'ChatMessage{id: $id, text: $text, isUser: $isUser, timestamp: $timestamp, isVoice: $isVoice, isError: $isError}';
  }
}