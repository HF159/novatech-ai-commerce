import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../core/constants/app_constants.dart';

class NovaEmptyState extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final String? actionText;
  final VoidCallback? onActionPressed;
  final Widget? customAction;

  const NovaEmptyState({
    super.key,
    required this.icon,
    required this.title,
    required this.subtitle,
    this.actionText,
    this.onActionPressed,
    this.customAction,
  });

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppConstants.defaultPadding * 2),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Icon
            Container(
              width: 120,
              height: 120,
              decoration: BoxDecoration(
                color: NovaColors.primary.withOpacity(0.1),
                shape: BoxShape.circle,
                border: Border.all(
                  color: NovaColors.primary.withOpacity(0.3),
                  width: 2,
                ),
              ),
              child: Icon(
                icon,
                size: 64,
                color: NovaColors.primary.withOpacity(0.7),
              ),
            ),
            
            const SizedBox(height: 32),
            
            // Title
            Text(
              title,
              style: NovaTextStyles.headlineMedium.copyWith(
                color: NovaColors.textPrimary,
                fontWeight: FontWeight.w600,
              ),
              textAlign: TextAlign.center,
            ),
            
            const SizedBox(height: 12),
            
            // Subtitle
            Text(
              subtitle,
              style: NovaTextStyles.bodyLarge.copyWith(
                color: NovaColors.textSecondary,
                height: 1.5,
              ),
              textAlign: TextAlign.center,
            ),
            
            const SizedBox(height: 32),
            
            // Action button or custom action
            if (customAction != null)
              customAction!
            else if (actionText != null && onActionPressed != null)
              ElevatedButton(
                onPressed: onActionPressed,
                style: ElevatedButton.styleFrom(
                  backgroundColor: NovaColors.primary,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(
                    horizontal: 32,
                    vertical: 16,
                  ),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(
                      AppConstants.defaultBorderRadius,
                    ),
                  ),
                  elevation: 0,
                ),
                child: Text(
                  actionText!,
                  style: NovaTextStyles.buttonMedium.copyWith(
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class NovaEmptyStateVariants {
  static Widget conversations({VoidCallback? onStartChat}) {
    return NovaEmptyState(
      icon: Icons.chat_bubble_outline,
      title: 'No Conversations Yet',
      subtitle: 'Start your first voice conversation with Nova TECH AI to see it here',
      actionText: 'Start Voice Chat',
      onActionPressed: onStartChat,
    );
  }

  static Widget notifications({VoidCallback? onManageSettings}) {
    return NovaEmptyState(
      icon: Icons.notifications_outlined,
      title: 'No Notifications',
      subtitle: 'You\'re all caught up! Notifications will appear here when you receive them.',
      actionText: 'Manage Settings',
      onActionPressed: onManageSettings,
    );
  }

  static Widget searchResults({required String query, VoidCallback? onClearSearch}) {
    return NovaEmptyState(
      icon: Icons.search_off,
      title: 'No Results Found',
      subtitle: 'No conversations found for "$query". Try adjusting your search terms.',
      actionText: 'Clear Search',
      onActionPressed: onClearSearch,
    );
  }

  static Widget networkError({VoidCallback? onRetry}) {
    return NovaEmptyState(
      icon: Icons.cloud_off,
      title: 'Connection Error',
      subtitle: 'Unable to connect to Nova TECH servers. Please check your internet connection.',
      actionText: 'Retry',
      onActionPressed: onRetry,
    );
  }

  static Widget maintenance() {
    return const NovaEmptyState(
      icon: Icons.construction,
      title: 'Under Maintenance',
      subtitle: 'Nova TECH is currently undergoing scheduled maintenance. Please try again later.',
    );
  }

  static Widget comingSoon({required String feature}) {
    return NovaEmptyState(
      icon: Icons.schedule,
      title: 'Coming Soon',
      subtitle: '$feature is currently under development and will be available in a future update.',
    );
  }
}