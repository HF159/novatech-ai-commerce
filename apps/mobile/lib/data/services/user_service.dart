class UserService {
  static final UserService _instance = UserService._internal();
  factory UserService() => _instance;
  UserService._internal();

  // For now, we'll use a default user email for conversation ownership
  // In a real app, this would come from authentication
  static const String _defaultUserEmail = 'admin@admin.com';
  static const String _defaultUsername = 'admin';

  String get userEmail => _defaultUserEmail;
  String get username => _defaultUsername;

  // In the future, these methods would integrate with actual authentication
  void setUserEmail(String email) {
    // TODO: Implement user email storage when authentication is added
  }

  void setUsername(String username) {
    // TODO: Implement username storage when authentication is added
  }

  bool get isLoggedIn => true; // Always true for now since no auth required

  Map<String, dynamic> get userInfo => {
    'email': userEmail,
    'username': username,
  };
}