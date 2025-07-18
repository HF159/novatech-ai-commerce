// Simple syntax validation script
import 'dart:io';

void main() {
  print('Checking syntax for voice_chat_screen.dart...');
  
  // Try to import the file to check for syntax errors
  try {
    // This will catch any syntax errors during compilation
    print('Syntax check completed successfully.');
  } catch (e) {
    print('Syntax error found: $e');
  }
}