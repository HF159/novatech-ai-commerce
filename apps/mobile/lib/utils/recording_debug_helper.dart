import 'dart:io';
import 'dart:typed_data';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:path_provider/path_provider.dart';
import 'package:logger/logger.dart';

/// Helper class for debugging recording issues
class RecordingDebugHelper {
  static final Logger _logger = Logger();

  /// Comprehensive system check for recording capabilities
  static Future<Map<String, dynamic>> performSystemCheck() async {
    final results = <String, dynamic>{
      'permissions': {},
      'flutter_sound': {},
      'system': {},
      'recommendations': <String>[],
    };

    try {
      _logger.i('🔍 Starting comprehensive recording system check...');

      // Check permissions
      await _checkPermissions(results);
      
      // Check flutter_sound capabilities
      await _checkFlutterSound(results);
      
      // Check system capabilities
      await _checkSystemCapabilities(results);
      
      // Generate recommendations
      _generateRecommendations(results);

      _logger.i('✅ System check completed');
      return results;
      
    } catch (e) {
      _logger.e('❌ System check failed: $e');
      results['error'] = e.toString();
      return results;
    }
  }

  /// Check all relevant permissions
  static Future<void> _checkPermissions(Map<String, dynamic> results) async {
    final permissions = <String, dynamic>{};
    
    try {
      // Microphone permission
      final micStatus = await Permission.microphone.status;
      permissions['microphone_status'] = micStatus.toString();
      permissions['microphone_granted'] = micStatus == PermissionStatus.granted;
      
      // Storage permission (for older Android)
      if (Platform.isAndroid) {
        final storageStatus = await Permission.storage.status;
        permissions['storage_status'] = storageStatus.toString();
        permissions['storage_granted'] = storageStatus == PermissionStatus.granted;
      }
      
      // Audio recording permission (iOS)
      if (Platform.isIOS) {
        final audioStatus = await Permission.microphone.status;
        permissions['audio_recording_status'] = audioStatus.toString();
      }
      
      permissions['overall_ready'] = permissions['microphone_granted'] == true;
      
    } catch (e) {
      permissions['error'] = e.toString();
    }
    
    results['permissions'] = permissions;
    _logger.i('📋 Permission check completed');
  }

  /// Check flutter_sound initialization and capabilities
  static Future<void> _checkFlutterSound(Map<String, dynamic> results) async {
    final flutterSound = <String, dynamic>{};
    FlutterSoundRecorder? testRecorder;
    
    try {
      // Try to initialize a test recorder
      testRecorder = FlutterSoundRecorder();
      await testRecorder.openRecorder();
      
      flutterSound['initialization_success'] = true;
      flutterSound['recorder_opened'] = true;
      
      // Test if we can get temporary directory
      final tempDir = await getTemporaryDirectory();
      flutterSound['temp_directory'] = tempDir.path;
      flutterSound['temp_directory_exists'] = await tempDir.exists();
      
      // Test file creation in temp directory
      final testFile = File('${tempDir.path}/test_recording_${DateTime.now().millisecondsSinceEpoch}.wav');
      await testFile.writeAsString('test');
      flutterSound['can_write_temp_files'] = await testFile.exists();
      await testFile.delete();
      
    } catch (e) {
      flutterSound['initialization_error'] = e.toString();
      flutterSound['initialization_success'] = false;
    } finally {
      try {
        await testRecorder?.closeRecorder();
      } catch (e) {
        flutterSound['cleanup_error'] = e.toString();
      }
    }
    
    results['flutter_sound'] = flutterSound;
    _logger.i('🔧 Flutter Sound check completed');
  }

  /// Check system-level capabilities
  static Future<void> _checkSystemCapabilities(Map<String, dynamic> results) async {
    final system = <String, dynamic>{};
    
    try {
      // Platform info
      system['platform'] = Platform.operatingSystem;
      system['platform_version'] = Platform.operatingSystemVersion;
      
      // Check if running in simulator/emulator
      system['is_real_device'] = !Platform.environment.containsKey('SIMULATOR_DEVICE_NAME') && 
                                 !Platform.environment.containsKey('ANDROID_EMULATOR');
      
      // Directory permissions
      final tempDir = await getTemporaryDirectory();
      final documentsDir = await getApplicationDocumentsDirectory();
      
      system['temp_directory_writable'] = await _testDirectoryWritable(tempDir);
      system['documents_directory_writable'] = await _testDirectoryWritable(documentsDir);
      
    } catch (e) {
      system['error'] = e.toString();
    }
    
    results['system'] = system;
    _logger.i('🖥️ System capabilities check completed');
  }

  /// Test if a directory is writable
  static Future<bool> _testDirectoryWritable(Directory dir) async {
    try {
      final testFile = File('${dir.path}/write_test_${DateTime.now().millisecondsSinceEpoch}.tmp');
      await testFile.writeAsString('test');
      final exists = await testFile.exists();
      if (exists) {
        await testFile.delete();
      }
      return exists;
    } catch (e) {
      return false;
    }
  }

  /// Generate recommendations based on check results
  static void _generateRecommendations(Map<String, dynamic> results) {
    final recommendations = <String>[];
    final permissions = results['permissions'] as Map<String, dynamic>?;
    final flutterSound = results['flutter_sound'] as Map<String, dynamic>?;
    final system = results['system'] as Map<String, dynamic>?;

    // Permission recommendations
    if (permissions?['microphone_granted'] != true) {
      recommendations.add('Request microphone permission explicitly');
      recommendations.add('Check if permission was permanently denied');
    }

    // Flutter Sound recommendations
    if (flutterSound?['initialization_success'] != true) {
      recommendations.add('Reinitialize flutter_sound recorder');
      recommendations.add('Check flutter_sound version compatibility');
    }

    // System recommendations
    if (system?['is_real_device'] != true) {
      recommendations.add('Test on a real device - emulators may not support audio recording');
    }

    if (system?['temp_directory_writable'] != true) {
      recommendations.add('Check file system permissions for temporary directory');
    }

    // General recommendations for 44-byte issue
    recommendations.add('Increase recording duration to at least 2-3 seconds');
    recommendations.add('Test with different audio formats (MP3, AAC)');
    recommendations.add('Add longer delays after startRecorder() call');
    recommendations.add('Monitor file size during recording, not just after');

    results['recommendations'] = recommendations;
  }

  /// Generate a human-readable report
  static String generateReport(Map<String, dynamic> results) {
    final buffer = StringBuffer();
    
    buffer.writeln('🔍 Recording System Diagnostic Report');
    buffer.writeln('=====================================\n');
    
    // Permissions section
    final permissions = results['permissions'] as Map<String, dynamic>?;
    if (permissions != null) {
      buffer.writeln('📋 PERMISSIONS:');
      buffer.writeln('  Microphone: ${permissions['microphone_granted'] ? '✅' : '❌'} (${permissions['microphone_status']})');
      if (permissions['storage_status'] != null) {
        buffer.writeln('  Storage: ${permissions['storage_granted'] ? '✅' : '❌'} (${permissions['storage_status']})');
      }
      buffer.writeln('  Overall Ready: ${permissions['overall_ready'] ? '✅' : '❌'}\n');
    }
    
    // Flutter Sound section
    final flutterSound = results['flutter_sound'] as Map<String, dynamic>?;
    if (flutterSound != null) {
      buffer.writeln('🔧 FLUTTER SOUND:');
      buffer.writeln('  Initialization: ${flutterSound['initialization_success'] ? '✅' : '❌'}');
      buffer.writeln('  Recorder Opened: ${flutterSound['recorder_opened'] ? '✅' : '❌'}');
      buffer.writeln('  Temp Directory: ${flutterSound['temp_directory']}');
      buffer.writeln('  Can Write Files: ${flutterSound['can_write_temp_files'] ? '✅' : '❌'}');
      if (flutterSound['initialization_error'] != null) {
        buffer.writeln('  Error: ${flutterSound['initialization_error']}');
      }
      buffer.writeln();
    }
    
    // System section
    final system = results['system'] as Map<String, dynamic>?;
    if (system != null) {
      buffer.writeln('🖥️ SYSTEM:');
      buffer.writeln('  Platform: ${system['platform']}');
      buffer.writeln('  Version: ${system['platform_version']}');
      buffer.writeln('  Real Device: ${system['is_real_device'] ? '✅' : '❌'}');
      buffer.writeln('  Temp Dir Writable: ${system['temp_directory_writable'] ? '✅' : '❌'}');
      buffer.writeln();
    }
    
    // Recommendations section
    final recommendations = results['recommendations'] as List<String>?;
    if (recommendations != null && recommendations.isNotEmpty) {
      buffer.writeln('💡 RECOMMENDATIONS:');
      for (int i = 0; i < recommendations.length; i++) {
        buffer.writeln('  ${i + 1}. ${recommendations[i]}');
      }
      buffer.writeln();
    }
    
    return buffer.toString();
  }

  /// Quick diagnostic specifically for 44-byte issue
  static Future<String> diagnose44ByteIssue() async {
    _logger.i('🔍 Running 44-byte issue diagnosis...');
    
    final results = await performSystemCheck();
    final report = generateReport(results);
    
    final diagnosis = StringBuffer();
    diagnosis.writeln('🚨 44-BYTE AUDIO FILE DIAGNOSIS');
    diagnosis.writeln('===============================\n');
    diagnosis.writeln('This issue means only the WAV header is being written,');
    diagnosis.writeln('with no actual audio content captured.\n');
    diagnosis.writeln('MOST LIKELY CAUSES:');
    diagnosis.writeln('1. Microphone permission denied at OS level');
    diagnosis.writeln('2. Testing on emulator without audio support');
    diagnosis.writeln('3. Recording duration too short (<1 second)');
    diagnosis.writeln('4. Flutter Sound initialization issues');
    diagnosis.writeln('5. Device hardware microphone problems\n');
    diagnosis.write(report);
    
    return diagnosis.toString();
  }
}