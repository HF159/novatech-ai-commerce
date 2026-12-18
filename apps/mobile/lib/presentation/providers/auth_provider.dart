import 'package:flutter/foundation.dart';
import '../../data/models/user_model_simple.dart';
import '../../data/services/api_service.dart';
import '../../data/services/storage_service.dart';
import '../../core/constants/storage_keys.dart';

class AuthProvider extends ChangeNotifier {
  final ApiService _apiService;
  final StorageService _storageService;

  AuthProvider({
    required ApiService apiService,
    required StorageService storageService,
  })  : _apiService = apiService,
        _storageService = storageService {
    _initializeAuth();
  }

  User? _user;
  AuthState _state = AuthState.initial;
  String? _errorMessage;

  // Getters
  User? get user => _user;
  AuthState get state => _state;
  String? get errorMessage => _errorMessage;
  bool get isAuthenticated => _user != null && _state == AuthState.authenticated;
  bool get isLoading => _state == AuthState.loading;
  bool get hasError => _state == AuthState.error;

  Future<void> _initializeAuth() async {
    _setState(AuthState.loading);

    try {
      // Check if user is already logged in
      final isLoggedIn = _storageService.isLoggedIn();
      final accessToken = _storageService.getAccessToken();

      if (isLoggedIn && accessToken != null) {
        // Set API token
        _apiService.setAccessToken(accessToken);

        // Fetch user profile
        final storedUserData = _storageService.getCurrentUser();
        if (storedUserData != null) {
          _user = User.fromJson(storedUserData);
          _setState(AuthState.authenticated);
          
          // Refresh user profile in background
          _refreshUserProfile();
        } else {
          // Fetch user profile from API
          await _fetchUserProfile();
        }
      } else {
        _setState(AuthState.unauthenticated);
      }
    } catch (e) {
      _setError('Failed to initialize authentication: $e');
    }
  }

  Future<void> _refreshUserProfile() async {
    try {
      final userResponse = await _apiService.getUserProfile();
      _user = userResponse;
      await _storageService.storeUser(userResponse.toJson());
      notifyListeners();
    } catch (e) {
      // Silently fail background refresh
      debugPrint('Failed to refresh user profile: $e');
    }
  }

  Future<void> _fetchUserProfile() async {
    try {
      final userResponse = await _apiService.getUserProfile();
      _user = userResponse;
      await _storageService.storeUser(userResponse.toJson());
      _setState(AuthState.authenticated);
    } catch (e) {
      await logout();
      throw e;
    }
  }

  Future<bool> login({
    required String email,
    required String password,
  }) async {
    _setState(AuthState.loading);
    _clearError();

    try {
      final response = await _apiService.login(email, password);
      
      final accessToken = response['access_token'] as String?;
      final refreshToken = response['refresh_token'] as String?;
      
      if (accessToken == null) {
        throw Exception('No access token received');
      }

      // Store tokens
      await _storageService.storeAuthTokens(
        accessToken: accessToken,
        refreshToken: refreshToken,
      );

      // Fetch user profile
      await _fetchUserProfile();
      
      return true;
    } catch (e) {
      _setError('Login failed: $e');
      return false;
    }
  }

  Future<bool> register({
    required String name,
    required String email,
    required String password,
    String? businessName,
    String? businessCategory,
  }) async {
    _setState(AuthState.loading);
    _clearError();

    try {
      final response = await _apiService.register(
        name: name,
        email: email,
        password: password,
        businessName: businessName,
        businessCategory: businessCategory,
      );

      // Auto-login after successful registration
      return await login(email: email, password: password);
    } catch (e) {
      _setError('Registration failed: $e');
      return false;
    }
  }

  Future<void> logout() async {
    _setState(AuthState.loading);
    _clearError();

    try {
      // Call logout API
      await _apiService.logout();
    } catch (e) {
      // Continue with logout even if API call fails
      debugPrint('Logout API call failed: $e');
    }

    // Clear local data
    await _clearAuthData();
    _setState(AuthState.unauthenticated);
  }

  Future<void> _clearAuthData() async {
    _user = null;
    _apiService.clearAccessToken();
    await _storageService.clearAuthTokens();
    await _storageService.clearUser();
  }

  Future<bool> refreshToken() async {
    try {
      final refreshToken = _storageService.getRefreshToken();
      if (refreshToken == null) {
        await logout();
        return false;
      }

      // Note: Implement refresh token API call when available
      // For now, just logout
      await logout();
      return false;
    } catch (e) {
      await logout();
      return false;
    }
  }

  Future<void> updateUserProfile(User updatedUser) async {
    try {
      _user = updatedUser;
      await _storageService.storeUser(updatedUser.toJson());
      notifyListeners();
    } catch (e) {
      _setError('Failed to update user profile: $e');
    }
  }

  Future<void> updateUserPreferences(Map<String, dynamic> preferences) async {
    if (_user == null) return;

    try {
      final updatedUserPreferences = UserPreferences.fromJson(preferences);
      final updatedUser = _user!.copyWith(preferences: updatedUserPreferences);
      await updateUserProfile(updatedUser);
    } catch (e) {
      _setError('Failed to update user preferences: $e');
    }
  }

  void _setState(AuthState newState) {
    _state = newState;
    notifyListeners();
  }

  void _setError(String error) {
    _errorMessage = error;
    _state = AuthState.error;
    notifyListeners();
  }

  void _clearError() {
    _errorMessage = null;
  }

  void clearError() {
    if (_state == AuthState.error) {
      _clearError();
      _setState(AuthState.unauthenticated);
    }
  }

  // Helper methods
  bool get isFirstTime => _storageService.isFirstLaunch();
  bool get isOnboardingCompleted => _storageService.isOnboardingCompleted();

  Future<void> completeOnboarding() async {
    await _storageService.setOnboardingCompleted();
    notifyListeners();
  }

  Future<void> completeFirstLaunch() async {
    await _storageService.setFirstLaunchCompleted();
    notifyListeners();
  }

  // User role and permissions
  bool get isAdmin => _user?.role == UserRole.admin;
  bool get isBusiness => _user?.isBusinessUser == true;
  bool get isPremium => _user?.isPremiumUser == true;

  @override
  void dispose() {
    super.dispose();
  }
}

enum AuthState {
  initial,
  loading,
  authenticated,
  unauthenticated,
  error,
}