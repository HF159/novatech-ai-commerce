class User {
  final String id;
  final String name;
  final String email;
  final String? avatarUrl;
  final String? phoneNumber;
  final String? businessName;
  final String? businessCategory;
  final String? jobTitle;
  final UserRole role;
  final UserStatus status;
  final DateTime createdAt;
  final DateTime lastLoginAt;
  final UserPreferences preferences;
  final UserSubscription? subscription;
  final Map<String, dynamic>? metadata;
  final bool isEmailVerified;
  final bool isPhoneVerified;
  final String? timezone;
  final String? locale;

  User({
    required this.id,
    required this.name,
    required this.email,
    this.avatarUrl,
    this.phoneNumber,
    this.businessName,
    this.businessCategory,
    this.jobTitle,
    this.role = UserRole.user,
    this.status = UserStatus.active,
    required this.createdAt,
    required this.lastLoginAt,
    required this.preferences,
    this.subscription,
    this.metadata,
    this.isEmailVerified = false,
    this.isPhoneVerified = false,
    this.timezone,
    this.locale,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'] as String,
      name: json['name'] as String,
      email: json['email'] as String,
      avatarUrl: json['avatar_url'] as String?,
      phoneNumber: json['phone_number'] as String?,
      businessName: json['business_name'] as String?,
      businessCategory: json['business_category'] as String?,
      jobTitle: json['job_title'] as String?,
      role: UserRole.values.firstWhere(
        (e) => e.toString().split('.').last == json['role'],
        orElse: () => UserRole.user,
      ),
      status: UserStatus.values.firstWhere(
        (e) => e.toString().split('.').last == json['status'],
        orElse: () => UserStatus.active,
      ),
      createdAt: DateTime.parse(json['created_at'] as String),
      lastLoginAt: DateTime.parse(json['last_login_at'] as String),
      preferences: UserPreferences.fromJson(
        json['preferences'] as Map<String, dynamic>? ?? {},
      ),
      subscription: json['subscription'] != null
          ? UserSubscription.fromJson(json['subscription'] as Map<String, dynamic>)
          : null,
      metadata: json['metadata'] as Map<String, dynamic>?,
      isEmailVerified: json['is_email_verified'] as bool? ?? false,
      isPhoneVerified: json['is_phone_verified'] as bool? ?? false,
      timezone: json['timezone'] as String?,
      locale: json['locale'] as String?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'email': email,
      'avatar_url': avatarUrl,
      'phone_number': phoneNumber,
      'business_name': businessName,
      'business_category': businessCategory,
      'job_title': jobTitle,
      'role': role.toString().split('.').last,
      'status': status.toString().split('.').last,
      'created_at': createdAt.toIso8601String(),
      'last_login_at': lastLoginAt.toIso8601String(),
      'preferences': preferences.toJson(),
      'subscription': subscription?.toJson(),
      'metadata': metadata,
      'is_email_verified': isEmailVerified,
      'is_phone_verified': isPhoneVerified,
      'timezone': timezone,
      'locale': locale,
    };
  }

  User copyWith({
    String? id,
    String? name,
    String? email,
    String? avatarUrl,
    String? phoneNumber,
    String? businessName,
    String? businessCategory,
    String? jobTitle,
    UserRole? role,
    UserStatus? status,
    DateTime? createdAt,
    DateTime? lastLoginAt,
    UserPreferences? preferences,
    UserSubscription? subscription,
    Map<String, dynamic>? metadata,
    bool? isEmailVerified,
    bool? isPhoneVerified,
    String? timezone,
    String? locale,
  }) {
    return User(
      id: id ?? this.id,
      name: name ?? this.name,
      email: email ?? this.email,
      avatarUrl: avatarUrl ?? this.avatarUrl,
      phoneNumber: phoneNumber ?? this.phoneNumber,
      businessName: businessName ?? this.businessName,
      businessCategory: businessCategory ?? this.businessCategory,
      jobTitle: jobTitle ?? this.jobTitle,
      role: role ?? this.role,
      status: status ?? this.status,
      createdAt: createdAt ?? this.createdAt,
      lastLoginAt: lastLoginAt ?? this.lastLoginAt,
      preferences: preferences ?? this.preferences,
      subscription: subscription ?? this.subscription,
      metadata: metadata ?? this.metadata,
      isEmailVerified: isEmailVerified ?? this.isEmailVerified,
      isPhoneVerified: isPhoneVerified ?? this.isPhoneVerified,
      timezone: timezone ?? this.timezone,
      locale: locale ?? this.locale,
    );
  }

  String get displayName => name.isNotEmpty ? name : email.split('@').first;
  String get initials {
    final parts = name.split(' ');
    if (parts.length >= 2) {
      return '${parts.first[0]}${parts.last[0]}'.toUpperCase();
    }
    return name.isNotEmpty ? name[0].toUpperCase() : 'U';
  }
  bool get isBusinessUser => businessName != null && businessName!.isNotEmpty;
  bool get isPremiumUser => subscription?.isPremium == true;
  bool get isActive => status == UserStatus.active;
}

class UserPreferences {
  final String theme;
  final String language;
  final bool notificationsEnabled;
  final bool voiceEnabled;
  final double voiceSpeed;
  final String voiceGender;
  final bool highQualityAudio;
  final bool autoPlayResponses;
  final bool hapticFeedback;
  final bool animationsEnabled;
  final String dateFormat;
  final String timeFormat;
  final String currency;
  final Map<String, dynamic>? customSettings;

  UserPreferences({
    this.theme = 'dark',
    this.language = 'en',
    this.notificationsEnabled = true,
    this.voiceEnabled = true,
    this.voiceSpeed = 1.0,
    this.voiceGender = 'neutral',
    this.highQualityAudio = true,
    this.autoPlayResponses = true,
    this.hapticFeedback = true,
    this.animationsEnabled = true,
    this.dateFormat = 'MMM dd, yyyy',
    this.timeFormat = '12h',
    this.currency = 'USD',
    this.customSettings,
  });

  factory UserPreferences.fromJson(Map<String, dynamic> json) {
    return UserPreferences(
      theme: json['theme'] as String? ?? 'dark',
      language: json['language'] as String? ?? 'en',
      notificationsEnabled: json['notifications_enabled'] as bool? ?? true,
      voiceEnabled: json['voice_enabled'] as bool? ?? true,
      voiceSpeed: (json['voice_speed'] as num?)?.toDouble() ?? 1.0,
      voiceGender: json['voice_gender'] as String? ?? 'neutral',
      highQualityAudio: json['high_quality_audio'] as bool? ?? true,
      autoPlayResponses: json['auto_play_responses'] as bool? ?? true,
      hapticFeedback: json['haptic_feedback'] as bool? ?? true,
      animationsEnabled: json['animations_enabled'] as bool? ?? true,
      dateFormat: json['date_format'] as String? ?? 'MMM dd, yyyy',
      timeFormat: json['time_format'] as String? ?? '12h',
      currency: json['currency'] as String? ?? 'USD',
      customSettings: json['custom_settings'] as Map<String, dynamic>?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'theme': theme,
      'language': language,
      'notifications_enabled': notificationsEnabled,
      'voice_enabled': voiceEnabled,
      'voice_speed': voiceSpeed,
      'voice_gender': voiceGender,
      'high_quality_audio': highQualityAudio,
      'auto_play_responses': autoPlayResponses,
      'haptic_feedback': hapticFeedback,
      'animations_enabled': animationsEnabled,
      'date_format': dateFormat,
      'time_format': timeFormat,
      'currency': currency,
      'custom_settings': customSettings,
    };
  }

  UserPreferences copyWith({
    String? theme,
    String? language,
    bool? notificationsEnabled,
    bool? voiceEnabled,
    double? voiceSpeed,
    String? voiceGender,
    bool? highQualityAudio,
    bool? autoPlayResponses,
    bool? hapticFeedback,
    bool? animationsEnabled,
    String? dateFormat,
    String? timeFormat,
    String? currency,
    Map<String, dynamic>? customSettings,
  }) {
    return UserPreferences(
      theme: theme ?? this.theme,
      language: language ?? this.language,
      notificationsEnabled: notificationsEnabled ?? this.notificationsEnabled,
      voiceEnabled: voiceEnabled ?? this.voiceEnabled,
      voiceSpeed: voiceSpeed ?? this.voiceSpeed,
      voiceGender: voiceGender ?? this.voiceGender,
      highQualityAudio: highQualityAudio ?? this.highQualityAudio,
      autoPlayResponses: autoPlayResponses ?? this.autoPlayResponses,
      hapticFeedback: hapticFeedback ?? this.hapticFeedback,
      animationsEnabled: animationsEnabled ?? this.animationsEnabled,
      dateFormat: dateFormat ?? this.dateFormat,
      timeFormat: timeFormat ?? this.timeFormat,
      currency: currency ?? this.currency,
      customSettings: customSettings ?? this.customSettings,
    );
  }
}

class UserSubscription {
  final String id;
  final SubscriptionPlan plan;
  final SubscriptionStatus status;
  final DateTime startDate;
  final DateTime? endDate;
  final DateTime? renewalDate;
  final double price;
  final String currency;
  final String? paymentMethodId;
  final Map<String, dynamic>? metadata;

  UserSubscription({
    required this.id,
    required this.plan,
    required this.status,
    required this.startDate,
    this.endDate,
    this.renewalDate,
    required this.price,
    this.currency = 'USD',
    this.paymentMethodId,
    this.metadata,
  });

  factory UserSubscription.fromJson(Map<String, dynamic> json) {
    return UserSubscription(
      id: json['id'] as String,
      plan: SubscriptionPlan.values.firstWhere(
        (e) => e.toString().split('.').last == json['plan'],
        orElse: () => SubscriptionPlan.free,
      ),
      status: SubscriptionStatus.values.firstWhere(
        (e) => e.toString().split('.').last == json['status'],
        orElse: () => SubscriptionStatus.inactive,
      ),
      startDate: DateTime.parse(json['start_date'] as String),
      endDate: json['end_date'] != null
          ? DateTime.parse(json['end_date'] as String)
          : null,
      renewalDate: json['renewal_date'] != null
          ? DateTime.parse(json['renewal_date'] as String)
          : null,
      price: (json['price'] as num).toDouble(),
      currency: json['currency'] as String? ?? 'USD',
      paymentMethodId: json['payment_method_id'] as String?,
      metadata: json['metadata'] as Map<String, dynamic>?,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'plan': plan.toString().split('.').last,
      'status': status.toString().split('.').last,
      'start_date': startDate.toIso8601String(),
      'end_date': endDate?.toIso8601String(),
      'renewal_date': renewalDate?.toIso8601String(),
      'price': price,
      'currency': currency,
      'payment_method_id': paymentMethodId,
      'metadata': metadata,
    };
  }

  bool get isActive => status == SubscriptionStatus.active;
  bool get isPremium => plan != SubscriptionPlan.free;
  bool get isExpiring {
    if (endDate == null) return false;
    final daysUntilExpiry = endDate!.difference(DateTime.now()).inDays;
    return daysUntilExpiry <= 7 && daysUntilExpiry > 0;
  }
}

enum UserRole {
  user,
  admin,
  moderator,
  businessOwner,
  enterprise,
}

enum UserStatus {
  active,
  inactive,
  suspended,
  pending,
  banned,
}

enum SubscriptionPlan {
  free,
  basic,
  premium,
  enterprise,
}

enum SubscriptionStatus {
  active,
  inactive,
  cancelled,
  expired,
  pending,
  trialing,
}