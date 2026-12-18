import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:logger/logger.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/voice_model.dart';
import '../../core/constants/api_endpoints.dart';

/// Service for managing voice settings and fetching available voices
class VoiceSettingsService {
  static final VoiceSettingsService _instance = VoiceSettingsService._internal();
  factory VoiceSettingsService() => _instance;
  VoiceSettingsService._internal();

  final Logger _logger = Logger();
  final Dio _dioClient = Dio();
  
  // Cache for voices to avoid repeated API calls
  VoicesResponse? _cachedVoices;
  DateTime? _lastFetchTime;
  static const Duration _cacheExpiry = Duration(hours: 1);
  
  // Settings keys
  static const String _selectedVoiceKey = 'selected_voice_id';
  static const String _voicesCacheKey = 'cached_voices';
  static const String _lastFetchTimeKey = 'voices_last_fetch';

  /// Get currently selected voice ID
  Future<String> getSelectedVoiceId() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(_selectedVoiceKey) ?? 'alloy'; // Default to alloy
    } catch (e) {
      _logger.e('Failed to get selected voice: $e');
      return 'alloy'; // Fallback to default
    }
  }

  /// Set selected voice ID
  Future<void> setSelectedVoiceId(String voiceId) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_selectedVoiceKey, voiceId);
      _logger.i('✅ Selected voice updated to: $voiceId');
    } catch (e) {
      _logger.e('Failed to save selected voice: $e');
      rethrow;
    }
  }

  /// Get available voices from API or cache
  Future<VoicesResponse> getAvailableVoices({bool forceRefresh = false}) async {
    try {
      // Check if we have cached data and it's still valid
      if (!forceRefresh && _cachedVoices != null && _lastFetchTime != null) {
        final cacheAge = DateTime.now().difference(_lastFetchTime!);
        if (cacheAge < _cacheExpiry) {
          _logger.i('📦 Using cached voices data (age: ${cacheAge.inMinutes}m)');
          return _cachedVoices!;
        }
      }

      // Try to fetch from API
      try {
        _logger.i('🌐 Fetching available voices from API...');
        final response = await _fetchVoicesFromAPI();
        
        // Cache the successful response
        await _cacheVoicesResponse(response);
        _cachedVoices = response;
        _lastFetchTime = DateTime.now();
        
        _logger.i('✅ Voices fetched and cached successfully');
        return response;
        
      } catch (apiError) {
        _logger.w('⚠️ API fetch failed, trying cached data: $apiError');
        
        // Try to load from persistent cache
        final cachedResponse = await _loadCachedVoicesResponse();
        if (cachedResponse != null) {
          _logger.i('📦 Using persistent cached voices data');
          _cachedVoices = cachedResponse;
          return cachedResponse;
        }
        
        // If no cache available, return default voices
        _logger.w('⚠️ No cache available, using default voices');
        return _getDefaultVoices();
      }
      
    } catch (e) {
      _logger.e('❌ Failed to get voices: $e');
      return _getDefaultVoices();
    }
  }

  /// Fetch voices from the FastAPI endpoint
  Future<VoicesResponse> _fetchVoicesFromAPI() async {
    final voicesEndpoint = ApiEndpoints.availableVoices;
    
    final response = await _dioClient.get(
      voicesEndpoint,
      options: Options(
        headers: {'Accept': 'application/json'},
        sendTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 10),
      ),
    );

    if (response.statusCode == 200) {
      _logger.i('📨 Voices API response received');
      return VoicesResponse.fromJson(response.data as Map<String, dynamic>);
    } else {
      throw Exception('Voices API failed with status: ${response.statusCode}');
    }
  }

  /// Cache voices response to shared preferences
  Future<void> _cacheVoicesResponse(VoicesResponse voices) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final voicesJson = jsonEncode(voices.toJson());
      await prefs.setString(_voicesCacheKey, voicesJson);
      await prefs.setInt(_lastFetchTimeKey, DateTime.now().millisecondsSinceEpoch);
      _logger.d('💾 Voices cached to shared preferences');
    } catch (e) {
      _logger.w('Failed to cache voices: $e');
    }
  }

  /// Load cached voices response from shared preferences
  Future<VoicesResponse?> _loadCachedVoicesResponse() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final voicesJson = prefs.getString(_voicesCacheKey);
      final lastFetchMs = prefs.getInt(_lastFetchTimeKey);
      
      if (voicesJson != null && lastFetchMs != null) {
        final lastFetch = DateTime.fromMillisecondsSinceEpoch(lastFetchMs);
        final cacheAge = DateTime.now().difference(lastFetch);
        
        // Use cached data if it's less than 24 hours old
        if (cacheAge < const Duration(hours: 24)) {
          final voicesData = jsonDecode(voicesJson) as Map<String, dynamic>;
          _lastFetchTime = lastFetch;
          return VoicesResponse.fromJson(voicesData);
        }
      }
      
      return null;
    } catch (e) {
      _logger.w('Failed to load cached voices: $e');
      return null;
    }
  }

  /// Get default voices if API is unavailable
  VoicesResponse _getDefaultVoices() {
    return VoicesResponse.fromJson({
      "voices": [
        {
          "id": "alloy",
          "name": "Alloy",
          "description": "Neutral, professional"
        },
        {
          "id": "echo",
          "name": "Echo",
          "description": "Warm, friendly"
        },
        {
          "id": "fable",
          "name": "Fable",
          "description": "Expressive, storytelling"
        },
        {
          "id": "onyx",
          "name": "Onyx",
          "description": "Deep, authoritative"
        },
        {
          "id": "nova",
          "name": "Nova",
          "description": "Energetic, dynamic"
        },
        {
          "id": "shimmer",
          "name": "Shimmer",
          "description": "Bright, clear"
        }
      ],
      "default_voice": "alloy",
      "recommended_voices": {
        "business": "onyx",
        "friendly": "nova",
        "professional": "alloy"
      }
    });
  }

  /// Get selected voice model
  Future<VoiceModel> getSelectedVoice() async {
    try {
      final selectedId = await getSelectedVoiceId();
      final voices = await getAvailableVoices();
      
      final selectedVoice = voices.getVoiceById(selectedId);
      if (selectedVoice != null) {
        return selectedVoice;
      }
      
      // Fallback to default voice
      final defaultVoice = voices.getVoiceById(voices.defaultVoice);
      if (defaultVoice != null) {
        // Update selection to default
        await setSelectedVoiceId(voices.defaultVoice);
        return defaultVoice;
      }
      
      // Final fallback
      return voices.voices.first;
      
    } catch (e) {
      _logger.e('Failed to get selected voice: $e');
      // Return hardcoded fallback
      return const VoiceModel(
        id: 'alloy',
        name: 'Alloy',
        description: 'Neutral, professional',
      );
    }
  }

  /// Clear voice cache
  Future<void> clearCache() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove(_voicesCacheKey);
      await prefs.remove(_lastFetchTimeKey);
      _cachedVoices = null;
      _lastFetchTime = null;
      _logger.i('🗑️ Voice cache cleared');
    } catch (e) {
      _logger.e('Failed to clear voice cache: $e');
    }
  }

  /// Check if voices data is available (cached or network)
  Future<bool> isVoicesDataAvailable() async {
    try {
      // Check if we have cached data
      if (_cachedVoices != null) return true;
      
      // Check persistent cache
      final cached = await _loadCachedVoicesResponse();
      if (cached != null) {
        _cachedVoices = cached;
        return true;
      }
      
      return false;
    } catch (e) {
      return false;
    }
  }
}