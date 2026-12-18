import 'dart:convert';
import 'package:hive_flutter/hive_flutter.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:logger/logger.dart';
import '../../core/constants/storage_keys.dart';
import '../../core/constants/app_constants.dart';

class StorageService {
  static StorageService? _instance;
  static StorageService get instance => _instance ??= StorageService._internal();
  
  StorageService._internal();

  final Logger _logger = Logger();
  late SharedPreferences _prefs;
  late Box<dynamic> _mainBox;
  late Box<dynamic> _conversationsBox;
  late Box<dynamic> _notificationsBox;
  late Box<dynamic> _userBox;

  Future<void> initialize() async {
    _logger.i('Initializing Storage Service');
    
    try {
      // Initialize Hive
      await Hive.initFlutter();
      
      // Initialize SharedPreferences
      _prefs = await SharedPreferences.getInstance();
      
      // Open Hive boxes
      await _openHiveBoxes();
      
      _logger.i('Storage Service initialized successfully');
    } catch (e) {
      _logger.e('Failed to initialize Storage Service: $e');
      rethrow;
    }
  }

  Future<void> _openHiveBoxes() async {
    // Open main storage box
    _mainBox = await Hive.openBox<dynamic>(AppConstants.hiveBoxName);
    
    // Open typed boxes
    _conversationsBox = await Hive.openBox<dynamic>(AppConstants.conversationsBoxName);
    _notificationsBox = await Hive.openBox<dynamic>(AppConstants.notificationsBoxName);
    _userBox = await Hive.openBox<dynamic>(AppConstants.userProfileBoxName);
  }

  // SharedPreferences methods
  Future<void> setString(String key, String value) async {
    try {
      await _prefs.setString(key, value);
      _logger.d('Stored string: $key');
    } catch (e) {
      _logger.e('Failed to store string $key: $e');
      rethrow;
    }
  }

  String? getString(String key, [String? defaultValue]) {
    try {
      return _prefs.getString(key) ?? defaultValue;
    } catch (e) {
      _logger.e('Failed to get string $key: $e');
      return defaultValue;
    }
  }

  Future<void> setBool(String key, bool value) async {
    try {
      await _prefs.setBool(key, value);
      _logger.d('Stored bool: $key = $value');
    } catch (e) {
      _logger.e('Failed to store bool $key: $e');
      rethrow;
    }
  }

  bool getBool(String key, [bool defaultValue = false]) {
    try {
      return _prefs.getBool(key) ?? defaultValue;
    } catch (e) {
      _logger.e('Failed to get bool $key: $e');
      return defaultValue;
    }
  }

  Future<void> setInt(String key, int value) async {
    try {
      await _prefs.setInt(key, value);
      _logger.d('Stored int: $key = $value');
    } catch (e) {
      _logger.e('Failed to store int $key: $e');
      rethrow;
    }
  }

  int getInt(String key, [int defaultValue = 0]) {
    try {
      return _prefs.getInt(key) ?? defaultValue;
    } catch (e) {
      _logger.e('Failed to get int $key: $e');
      return defaultValue;
    }
  }

  Future<void> setDouble(String key, double value) async {
    try {
      await _prefs.setDouble(key, value);
      _logger.d('Stored double: $key = $value');
    } catch (e) {
      _logger.e('Failed to store double $key: $e');
      rethrow;
    }
  }

  double getDouble(String key, [double defaultValue = 0.0]) {
    try {
      return _prefs.getDouble(key) ?? defaultValue;
    } catch (e) {
      _logger.e('Failed to get double $key: $e');
      return defaultValue;
    }
  }

  Future<void> setStringList(String key, List<String> value) async {
    try {
      await _prefs.setStringList(key, value);
      _logger.d('Stored string list: $key');
    } catch (e) {
      _logger.e('Failed to store string list $key: $e');
      rethrow;
    }
  }

  List<String> getStringList(String key, [List<String>? defaultValue]) {
    try {
      return _prefs.getStringList(key) ?? defaultValue ?? [];
    } catch (e) {
      _logger.e('Failed to get string list $key: $e');
      return defaultValue ?? [];
    }
  }

  Future<void> setJson(String key, Map<String, dynamic> value) async {
    try {
      final jsonString = json.encode(value);
      await setString(key, jsonString);
      _logger.d('Stored JSON: $key');
    } catch (e) {
      _logger.e('Failed to store JSON $key: $e');
      rethrow;
    }
  }

  Map<String, dynamic>? getJson(String key) {
    try {
      final jsonString = getString(key);
      if (jsonString == null) return null;
      return json.decode(jsonString) as Map<String, dynamic>;
    } catch (e) {
      _logger.e('Failed to get JSON $key: $e');
      return null;
    }
  }

  Future<void> remove(String key) async {
    try {
      await _prefs.remove(key);
      _logger.d('Removed key: $key');
    } catch (e) {
      _logger.e('Failed to remove key $key: $e');
      rethrow;
    }
  }

  Future<void> clear() async {
    try {
      await _prefs.clear();
      _logger.i('Cleared all SharedPreferences');
    } catch (e) {
      _logger.e('Failed to clear SharedPreferences: $e');
      rethrow;
    }
  }

  // Hive box methods - temporarily disabled, using SharedPreferences instead
  Future<void> putInBox(String boxName, String key, dynamic value) async {
    try {
      final boxKey = '${boxName}_$key';
      if (value is String) {
        await setString(boxKey, value);
      } else if (value is Map<String, dynamic>) {
        await setJson(boxKey, value);
      } else {
        await setString(boxKey, value.toString());
      }
      _logger.d('Stored in box $boxName: $key');
    } catch (e) {
      _logger.e('Failed to store in box $boxName, key $key: $e');
      rethrow;
    }
  }

  T? getFromBox<T>(String boxName, String key, [T? defaultValue]) {
    try {
      final boxKey = '${boxName}_$key';
      final value = getString(boxKey);
      if (value == null) return defaultValue;
      return value as T?;
    } catch (e) {
      _logger.e('Failed to get from box $boxName, key $key: $e');
      return defaultValue;
    }
  }

  Future<void> deleteFromBox(String boxName, String key) async {
    try {
      final boxKey = '${boxName}_$key';
      await remove(boxKey);
      _logger.d('Deleted from box $boxName: $key');
    } catch (e) {
      _logger.e('Failed to delete from box $boxName, key $key: $e');
      rethrow;
    }
  }

  // User-specific methods using SharedPreferences for now
  Future<void> storeUser(Map<String, dynamic> user) async {
    try {
      final userString = jsonEncode(user);
      await _prefs.setString('current_user', userString);
      _logger.i('User stored successfully');
    } catch (e) {
      _logger.e('Failed to store user: $e');
      rethrow;
    }
  }

  Map<String, dynamic>? getCurrentUser() {
    try {
      final userString = _prefs.getString('current_user');
      if (userString == null) return null;
      return jsonDecode(userString) as Map<String, dynamic>;
    } catch (e) {
      _logger.e('Failed to get current user: $e');
      return null;
    }
  }

  Future<void> clearUser() async {
    try {
      await _prefs.remove('current_user');
      _logger.i('User data cleared');
    } catch (e) {
      _logger.e('Failed to clear user data: $e');
      rethrow;
    }
  }

  // Conversation methods - temporarily using SharedPreferences
  Future<void> storeConversation(Map<String, dynamic> conversation) async {
    try {
      final conversationsJson = getJson('conversations') ?? <String, dynamic>{};
      conversationsJson[conversation['id']] = conversation;
      await setJson('conversations', conversationsJson);
      _logger.d('Conversation stored: ${conversation['id']}');
    } catch (e) {
      _logger.e('Failed to store conversation: $e');
      rethrow;
    }
  }

  Future<void> storeConversations(List<Map<String, dynamic>> conversations) async {
    try {
      final conversationsJson = <String, dynamic>{
        for (var conversation in conversations) conversation['id']: conversation
      };
      await setJson('conversations', conversationsJson);
      _logger.i('Stored ${conversations.length} conversations');
    } catch (e) {
      _logger.e('Failed to store conversations: $e');
      rethrow;
    }
  }

  List<Map<String, dynamic>> getAllConversations() {
    try {
      final conversationsJson = getJson('conversations') ?? <String, dynamic>{};
      return conversationsJson.values
          .map((e) => e as Map<String, dynamic>)
          .toList();
    } catch (e) {
      _logger.e('Failed to get conversations: $e');
      return [];
    }
  }

  Map<String, dynamic>? getConversation(String id) {
    try {
      final conversationsJson = getJson('conversations') ?? <String, dynamic>{};
      final conversationData = conversationsJson[id];
      if (conversationData == null) return null;
      return conversationData as Map<String, dynamic>;
    } catch (e) {
      _logger.e('Failed to get conversation $id: $e');
      return null;
    }
  }

  Future<void> deleteConversation(String id) async {
    try {
      final conversationsJson = getJson('conversations') ?? <String, dynamic>{};
      conversationsJson.remove(id);
      await setJson('conversations', conversationsJson);
      _logger.d('Conversation deleted: $id');
    } catch (e) {
      _logger.e('Failed to delete conversation $id: $e');
      rethrow;
    }
  }

  Future<void> clearConversations() async {
    try {
      await remove('conversations');
      _logger.i('All conversations cleared');
    } catch (e) {
      _logger.e('Failed to clear conversations: $e');
      rethrow;
    }
  }

  // Notification methods - using SharedPreferences
  Future<void> storeNotification(Map<String, dynamic> notification) async {
    try {
      final notificationsJson = getJson('notifications') ?? <String, dynamic>{};
      notificationsJson[notification['id']] = notification;
      await setJson('notifications', notificationsJson);
      _logger.d('Notification stored: ${notification['id']}');
    } catch (e) {
      _logger.e('Failed to store notification: $e');
      rethrow;
    }
  }

  Future<void> storeNotifications(List<Map<String, dynamic>> notifications) async {
    try {
      final notificationsJson = <String, dynamic>{
        for (var notification in notifications) notification['id']: notification
      };
      await setJson('notifications', notificationsJson);
      _logger.i('Stored ${notifications.length} notifications');
    } catch (e) {
      _logger.e('Failed to store notifications: $e');
      rethrow;
    }
  }

  List<Map<String, dynamic>> getAllNotifications() {
    try {
      final notificationsJson = getJson('notifications') ?? <String, dynamic>{};
      return notificationsJson.values
          .map((e) => e as Map<String, dynamic>)
          .toList();
    } catch (e) {
      _logger.e('Failed to get notifications: $e');
      return [];
    }
  }

  Map<String, dynamic>? getNotification(String id) {
    try {
      final notificationsJson = getJson('notifications') ?? <String, dynamic>{};
      final notificationData = notificationsJson[id];
      if (notificationData == null) return null;
      return notificationData as Map<String, dynamic>;
    } catch (e) {
      _logger.e('Failed to get notification $id: $e');
      return null;
    }
  }

  Future<void> deleteNotification(String id) async {
    try {
      final notificationsJson = getJson('notifications') ?? <String, dynamic>{};
      notificationsJson.remove(id);
      await setJson('notifications', notificationsJson);
      _logger.d('Notification deleted: $id');
    } catch (e) {
      _logger.e('Failed to delete notification $id: $e');
      rethrow;
    }
  }

  Future<void> clearNotifications() async {
    try {
      await remove('notifications');
      _logger.i('All notifications cleared');
    } catch (e) {
      _logger.e('Failed to clear notifications: $e');
      rethrow;
    }
  }

  // Authentication helpers
  Future<void> storeAuthTokens({
    required String accessToken,
    String? refreshToken,
  }) async {
    await setString(StorageKeys.accessToken, accessToken);
    if (refreshToken != null) {
      await setString(StorageKeys.refreshToken, refreshToken);
    }
    await setBool(StorageKeys.isLoggedIn, true);
    await setInt(StorageKeys.lastLoginTime, DateTime.now().millisecondsSinceEpoch);
  }

  String? getAccessToken() {
    return getString(StorageKeys.accessToken);
  }

  String? getRefreshToken() {
    return getString(StorageKeys.refreshToken);
  }

  bool isLoggedIn() {
    return getBool(StorageKeys.isLoggedIn);
  }

  Future<void> clearAuthTokens() async {
    await remove(StorageKeys.accessToken);
    await remove(StorageKeys.refreshToken);
    await setBool(StorageKeys.isLoggedIn, false);
  }

  // App state helpers
  bool isFirstLaunch() {
    return getBool(StorageKeys.firstLaunch, true);
  }

  Future<void> setFirstLaunchCompleted() async {
    await setBool(StorageKeys.firstLaunch, false);
  }

  bool isOnboardingCompleted() {
    return getBool(StorageKeys.onboardingCompleted);
  }

  Future<void> setOnboardingCompleted() async {
    await setBool(StorageKeys.onboardingCompleted, true);
  }

  // Cleanup and maintenance
  Future<void> performMaintenance() async {
    _logger.i('Performing storage maintenance');
    
    try {
      // Remove expired notifications - simplified for now
      final notifications = getAllNotifications();
      // TODO: Add expiration logic when notification models are updated
      _logger.d('Found ${notifications.length} notifications for maintenance');
      
      // Note: SharedPreferences doesn't need compacting like Hive
      // This is a no-op for now but maintains the interface
      
      _logger.i('Storage maintenance completed');
    } catch (e) {
      _logger.e('Failed to perform storage maintenance: $e');
    }
  }

  Future<void> dispose() async {
    _logger.i('Disposing Storage Service');
    // Nothing to dispose for SharedPreferences
    _logger.i('Storage Service disposed');
  }
}