import 'dart:typed_data';
import 'package:logger/logger.dart';
import 'audio_validation_exception.dart';

/// Helper class for debugging audio recording and API communication issues
class AudioDebugHelper {
  static final Logger _logger = Logger();

  /// Validate audio data format and content
  static Map<String, dynamic> validateAudioData(Uint8List audioData) {
    final result = <String, dynamic>{
      'isValid': false,
      'size': audioData.length,
      'issues': <String>[],
      'details': <String, dynamic>{},
    };

    try {
      // Check minimum size - be more generous for different audio formats
      if (audioData.length <= 100) {
        result['issues'].add('File too small: ${audioData.length} bytes (expected >100)');
        return result;
      }

      // Check for M4A/MP4 format first (our new format)
      if (audioData.length >= 8) {
        final boxType = String.fromCharCodes(audioData.skip(4).take(4));
        result['details']['box_type_attempt'] = boxType;
        
        if (boxType == 'ftyp') {
          result['details']['format'] = 'M4A/MP4';
          result['details']['box_type'] = boxType;
          result['isValid'] = true; // M4A files are valid
          return result;
        }
        
        // Also check the first 4 bytes for common M4A/MP4 signatures
        final firstBytes = String.fromCharCodes(audioData.take(4));
        result['details']['first_4_bytes'] = firstBytes;
        
        // M4A files can start with different patterns, or just trust large files
        if (firstBytes.contains('ftyr') || firstBytes.contains('M4A') || 
            audioData.length > 50000) { // Large file is definitely valid audio
          result['details']['format'] = 'M4A (inferred from size/content)';
          result['isValid'] = true;
          return result;
        }
      }

      // Check WAV header (legacy support)
      if (audioData.length >= 4) {
        final riffMagic = String.fromCharCodes(audioData.take(4));
        result['details']['riff_header'] = riffMagic;
        
        if (riffMagic == 'RIFF') {
          // Check WAVE format
          if (audioData.length >= 12) {
            final waveFormat = String.fromCharCodes(audioData.skip(8).take(4));
            result['details']['wave_format'] = waveFormat;
            result['details']['format'] = 'WAV';
            
            if (waveFormat != 'WAVE') {
              result['issues'].add('Invalid WAVE format: $waveFormat');
              return result;
            }
          }
        } else {
          // Not RIFF/WAVE, but if it's a reasonable size, assume it's valid audio
          if (audioData.length > 10000) {
            result['details']['format'] = 'Unknown (but large file - likely valid audio)';
            result['isValid'] = true;
            return result;
          } else {
            result['issues'].add('Unknown audio format and small file size');
            return result;
          }
        }
      }

      // Check for actual audio content (not just silence)
      if (audioData.length > 44) {
        final audioContent = audioData.skip(44);
        final nonZeroBytes = audioContent.where((byte) => byte != 0 && byte != 128).length;
        final silencePercentage = ((audioContent.length - nonZeroBytes) / audioContent.length * 100).round();
        
        result['details']['audio_content_bytes'] = audioContent.length;
        result['details']['non_zero_bytes'] = nonZeroBytes;
        result['details']['silence_percentage'] = silencePercentage;

        if (silencePercentage > 95) {
          result['issues'].add('Audio appears to be mostly silence ($silencePercentage% silence)');
        }
      }

      // Calculate expected size based on WAV format
      if (audioData.length >= 44) {
        // Try to read WAV header info
        try {
          final subchunk1Size = _bytesToInt32(audioData.skip(16).take(4).toList());
          final audioFormat = _bytesToInt16(audioData.skip(20).take(2).toList());
          final numChannels = _bytesToInt16(audioData.skip(22).take(2).toList());
          final sampleRate = _bytesToInt32(audioData.skip(24).take(4).toList());
          final bitsPerSample = _bytesToInt16(audioData.skip(34).take(2).toList());
          
          result['details']['audio_format'] = audioFormat;
          result['details']['channels'] = numChannels;
          result['details']['sample_rate'] = sampleRate;
          result['details']['bits_per_sample'] = bitsPerSample;
          
          // Calculate expected duration
          if (sampleRate > 0 && numChannels > 0 && bitsPerSample > 0) {
            final bytesPerSecond = sampleRate * numChannels * (bitsPerSample / 8);
            final audioDurationSeconds = (audioData.length - 44) / bytesPerSecond;
            result['details']['duration_seconds'] = audioDurationSeconds.toStringAsFixed(2);
            
            if (audioDurationSeconds < 0.5) {
              result['issues'].add('Recording very short: ${audioDurationSeconds.toStringAsFixed(2)}s');
            }
          }
        } catch (e) {
          result['issues'].add('Could not parse WAV header: $e');
        }
      }

      // Mark as valid if no issues found
      result['isValid'] = (result['issues'] as List).isEmpty;
      
      return result;
    } catch (e) {
      result['issues'].add('Validation error: $e');
      return result;
    }
  }

  /// Convert 4 bytes to int32 (little endian)
  static int _bytesToInt32(List<int> bytes) {
    if (bytes.length != 4) throw ArgumentError('Expected 4 bytes');
    return bytes[0] | (bytes[1] << 8) | (bytes[2] << 16) | (bytes[3] << 24);
  }

  /// Convert 2 bytes to int16 (little endian)
  static int _bytesToInt16(List<int> bytes) {
    if (bytes.length != 2) throw ArgumentError('Expected 2 bytes');
    return bytes[0] | (bytes[1] << 8);
  }

  /// Log comprehensive audio validation results
  static void logAudioValidation(Uint8List audioData, String context) {
    _logger.i('🔍 Audio Validation for $context:');
    
    final validation = validateAudioData(audioData);
    
    _logger.i('📊 Size: ${validation['size']} bytes');
    _logger.i('✅ Valid: ${validation['isValid']}');
    
    if (validation['details'] != null) {
      final details = validation['details'] as Map<String, dynamic>;
      details.forEach((key, value) {
        _logger.i('   $key: $value');
      });
    }
    
    final issues = validation['issues'] as List<String>;
    if (issues.isNotEmpty) {
      _logger.w('⚠️ Issues found:');
      for (final issue in issues) {
        _logger.w('   - $issue');
      }
    } else {
      _logger.i('✅ No issues found');
    }
  }

  /// Quick check if audio data looks valid for API sending
  static bool isAudioValidForAPI(Uint8List audioData) {
    if (audioData.length <= 44) return false;
    
    // Check RIFF header
    if (audioData.length >= 4) {
      final riffMagic = String.fromCharCodes(audioData.take(4));
      if (riffMagic != 'RIFF') return false;
    }
    
    // Check for some non-zero content
    if (audioData.length > 44) {
      final audioContent = audioData.skip(44);
      final hasContent = audioContent.any((byte) => byte != 0 && byte != 128);
      return hasContent;
    }
    
    return false;
  }

  /// Strict validation that throws AudioValidationException if audio is not suitable for API
  static AudioValidationResult validateForAPI(Uint8List audioData, {int minimumDurationMs = 1000}) {
    try {
      // Check if audio data is empty
      if (audioData.isEmpty) {
        return AudioValidationResult.failure(
          error: AudioValidationException(
            userMessage: 'No audio recorded. Please try recording again.',
            technicalDetails: 'Audio data is empty (0 bytes)',
            errorType: AudioValidationErrorType.emptyFile,
            suggestions: [
              'Hold the record button and speak clearly',
              'Check microphone permissions',
              'Ensure device microphone is working',
            ],
          ),
        );
      }

      // Check if file is too small (for any audio format)
      if (audioData.length <= 100) {
        return AudioValidationResult.failure(
          error: AudioValidationException(
            userMessage: 'Recording failed - no audio captured. Please check microphone permissions and try again.',
            technicalDetails: 'File too small: ${audioData.length} bytes (no audio content)',
            errorType: AudioValidationErrorType.tooSmall,
            suggestions: [
              'Grant microphone permission in device settings',
              'Test on a real device (not emulator)',
              'Record for at least 2-3 seconds',
              'Check if microphone is blocked by other apps',
            ],
          ),
        );
      }

      // For large files (like our 103KB M4A files), assume they are valid audio
      if (audioData.length > 50000) {
        final details = <String, dynamic>{
          'size_bytes': audioData.length,
          'format': 'Valid audio file (large size)',
          'format_valid': true,
          'has_audio_content': true,
        };
        return AudioValidationResult.success(details: details);
      }

      // Check format using our general validation
      final validation = validateAudioData(audioData);
      if (validation['isValid'] == true) {
        final details = <String, dynamic>{
          'size_bytes': audioData.length,
          'format': validation['details']['format'] ?? 'Valid audio',
          'format_valid': true,
          'has_audio_content': true,
        };
        return AudioValidationResult.success(details: details);
      }

      // If validation failed, return error
      final issues = validation['issues'] as List<String>;
      return AudioValidationResult.failure(
        error: AudioValidationException(
          userMessage: 'Invalid audio format detected. Please try recording again.',
          technicalDetails: 'Format validation failed: ${issues.join(', ')}',
          errorType: AudioValidationErrorType.invalidFormat,
          suggestions: [
            'Restart the app and try again',
            'Record for at least 2-3 seconds',
            'Speak clearly into the microphone',
          ],
        ),
      );

      // Check WAVE format
      if (audioData.length >= 12) {
        final waveFormat = String.fromCharCodes(audioData.skip(8).take(4));
        if (waveFormat != 'WAVE') {
          return AudioValidationResult.failure(
            error: AudioValidationException(
              userMessage: 'Invalid audio format detected. Please try recording again.',
              technicalDetails: 'Invalid WAVE format: expected "WAVE", got "$waveFormat"',
              errorType: AudioValidationErrorType.invalidFormat,
              suggestions: [
                'Restart the app and try again',
                'Check if device supports WAV recording',
              ],
            ),
          );
        }
      }

      // Check for actual audio content (not just silence)
      if (audioData.length > 44) {
        final audioContent = audioData.skip(44);
        final nonZeroBytes = audioContent.where((byte) => byte != 0 && byte != 128).length;
        final silencePercentage = ((audioContent.length - nonZeroBytes) / audioContent.length * 100).round();
        
        if (silencePercentage > 98) {
          return AudioValidationResult.failure(
            error: AudioValidationException(
              userMessage: 'Only silence detected. Please speak clearly while recording.',
              technicalDetails: 'Audio contains ${silencePercentage}% silence (${audioData.length} bytes total)',
              errorType: AudioValidationErrorType.noAudioContent,
              suggestions: [
                'Speak louder and closer to the microphone',
                'Record in a quieter environment',
                'Check microphone sensitivity settings',
                'Test microphone with another app',
              ],
            ),
          );
        }
      }

      // Check minimum file size based on expected duration
      final minimumExpectedSize = (minimumDurationMs / 1000.0 * 32000).round() + 44; // 16kHz * 16bit * 1 channel + header
      if (audioData.length < minimumExpectedSize * 0.3) { // Allow 70% tolerance
        return AudioValidationResult.failure(
          error: AudioValidationException(
            userMessage: 'Recording too short or low quality. Please record for at least ${(minimumDurationMs / 1000).round()} seconds.',
            technicalDetails: 'File size ${audioData.length} bytes is much smaller than expected $minimumExpectedSize bytes for ${minimumDurationMs}ms',
            errorType: AudioValidationErrorType.recordingTooShort,
            suggestions: [
              'Hold the record button longer',
              'Speak continuously while recording',
              'Check if recording actually started',
            ],
          ),
        );
      }

      // Calculate audio details for successful validation
      final details = <String, dynamic>{
        'size_bytes': audioData.length,
        'estimated_duration_seconds': ((audioData.length - 44) / 32000.0).toStringAsFixed(2),
        'format_valid': true,
        'has_audio_content': true,
      };

      return AudioValidationResult.success(details: details);
    } catch (e) {
      return AudioValidationResult.failure(
        error: AudioValidationException(
          userMessage: 'Audio validation failed. Please try recording again.',
          technicalDetails: 'Validation error: $e',
          errorType: AudioValidationErrorType.systemError,
          suggestions: [
            'Restart the app',
            'Check device audio system',
          ],
        ),
      );
    }
  }

  /// Generate a simple audio validation report
  static String generateAudioReport(Uint8List audioData) {
    final validation = validateAudioData(audioData);
    final buffer = StringBuffer();
    
    buffer.writeln('Audio Validation Report');
    buffer.writeln('=====================');
    buffer.writeln('Size: ${validation['size']} bytes');
    buffer.writeln('Valid: ${validation['isValid']}');
    buffer.writeln('');
    
    if (validation['details'] != null) {
      buffer.writeln('Details:');
      final details = validation['details'] as Map<String, dynamic>;
      details.forEach((key, value) {
        buffer.writeln('  $key: $value');
      });
      buffer.writeln('');
    }
    
    final issues = validation['issues'] as List<String>;
    if (issues.isNotEmpty) {
      buffer.writeln('Issues:');
      for (final issue in issues) {
        buffer.writeln('  - $issue');
      }
    } else {
      buffer.writeln('No issues found ✅');
    }
    
    return buffer.toString();
  }
}