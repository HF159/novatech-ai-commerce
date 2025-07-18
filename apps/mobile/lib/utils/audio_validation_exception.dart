/// Exception thrown when audio validation fails before API calls
class AudioValidationException implements Exception {
  final String userMessage;
  final String technicalDetails;
  final AudioValidationErrorType errorType;
  final List<String> suggestions;

  AudioValidationException({
    required this.userMessage,
    required this.technicalDetails,
    required this.errorType,
    this.suggestions = const [],
  });

  @override
  String toString() => 'AudioValidationException: $userMessage';

  /// Get user-friendly error message for display in UI
  String get displayMessage => userMessage;

  /// Get technical details for logging
  String get details => technicalDetails;

  /// Get suggestions for fixing the issue
  String get suggestionsText => suggestions.isNotEmpty 
    ? 'Try these solutions:\n${suggestions.map((s) => '• $s').join('\n')}'
    : '';
}

/// Types of audio validation errors
enum AudioValidationErrorType {
  emptyFile,
  tooSmall,
  invalidFormat,
  noAudioContent,
  permissionDenied,
  recordingTooShort,
  systemError,
}

/// Audio validation result with detailed information
class AudioValidationResult {
  final bool isValid;
  final AudioValidationException? error;
  final Map<String, dynamic> details;

  AudioValidationResult({
    required this.isValid,
    this.error,
    this.details = const {},
  });

  /// Create a successful validation result
  factory AudioValidationResult.success({Map<String, dynamic> details = const {}}) {
    return AudioValidationResult(
      isValid: true,
      details: details,
    );
  }

  /// Create a failed validation result
  factory AudioValidationResult.failure({
    required AudioValidationException error,
    Map<String, dynamic> details = const {},
  }) {
    return AudioValidationResult(
      isValid: false,
      error: error,
      details: details,
    );
  }
}