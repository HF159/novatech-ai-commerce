/// Model for representing available voice options from the API
class VoiceModel {
  final String id;
  final String name;
  final String description;

  const VoiceModel({
    required this.id,
    required this.name,
    required this.description,
  });

  factory VoiceModel.fromJson(Map<String, dynamic> json) {
    return VoiceModel(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'description': description,
    };
  }

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is VoiceModel &&
          runtimeType == other.runtimeType &&
          id == other.id;

  @override
  int get hashCode => id.hashCode;

  @override
  String toString() => 'VoiceModel(id: $id, name: $name, description: $description)';
}

/// Response model for the voices API endpoint
class VoicesResponse {
  final List<VoiceModel> voices;
  final String defaultVoice;
  final Map<String, String> recommendedVoices;

  const VoicesResponse({
    required this.voices,
    required this.defaultVoice,
    required this.recommendedVoices,
  });

  factory VoicesResponse.fromJson(Map<String, dynamic> json) {
    final voicesJson = json['voices'] as List<dynamic>;
    final voices = voicesJson
        .map((voiceJson) => VoiceModel.fromJson(voiceJson as Map<String, dynamic>))
        .toList();

    final recommendedJson = json['recommended_voices'] as Map<String, dynamic>;
    final recommendedVoices = recommendedJson.map(
      (key, value) => MapEntry(key, value as String),
    );

    return VoicesResponse(
      voices: voices,
      defaultVoice: json['default_voice'] as String,
      recommendedVoices: recommendedVoices,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'voices': voices.map((v) => v.toJson()).toList(),
      'default_voice': defaultVoice,
      'recommended_voices': recommendedVoices,
    };
  }

  /// Get voice by ID
  VoiceModel? getVoiceById(String id) {
    try {
      return voices.firstWhere((voice) => voice.id == id);
    } catch (e) {
      return null;
    }
  }

  /// Get recommended voice for a specific category
  VoiceModel? getRecommendedVoice(String category) {
    final voiceId = recommendedVoices[category];
    return voiceId != null ? getVoiceById(voiceId) : null;
  }

  @override
  String toString() => 'VoicesResponse(voices: ${voices.length}, defaultVoice: $defaultVoice)';
}