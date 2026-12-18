import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/unified_notification_model.dart';
import '../../providers/notification_provider.dart';
import '../../widgets/common/nova_app_bar.dart';

class NotificationDetailScreen extends StatelessWidget {
  final String notificationId;

  const NotificationDetailScreen({
    super.key,
    required this.notificationId,
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      appBar: const NovaAppBar(
        title: 'Notification Details',
        showBackButton: true,
      ),
      body: Consumer<NotificationProvider>(
        builder: (context, provider, child) {
          final notification = provider.getNotificationById(notificationId);
          
          if (notification == null) {
            return const Center(
              child: Text(
                'Notification not found',
                style: TextStyle(color: NovaColors.textPrimary),
              ),
            );
          }

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  notification.title,
                  style: NovaTextStyles.heading2.copyWith(
                    color: NovaColors.textPrimary,
                  ),
                ),
                const SizedBox(height: 16),
                if (notification.detailedContent != null)
                  Text(
                    notification.detailedContent!,
                    style: NovaTextStyles.bodyText1.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                  )
                else
                  Text(
                    notification.message,
                    style: NovaTextStyles.bodyText1.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                  ),
                const SizedBox(height: 24),
                if (notification.actionData != null ||
                    notification.reportData != null)
                  _buildDataSection(notification),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildDataSection(UnifiedNotification notification) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NovaColors.cardDark,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: NovaColors.primary.withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            notification.isActionRequired ? 'Action Data' : 'Report Data',
            style: NovaTextStyles.heading3.copyWith(
              color: NovaColors.primary,
            ),
          ),
          const SizedBox(height: 12),
          _buildDataContent(notification),
        ],
      ),
    );
  }

  Widget _buildDataContent(UnifiedNotification notification) {
    final data = notification.actionData ?? notification.reportData;
    if (data == null) return const SizedBox.shrink();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: data.entries.map((entry) {
        return Padding(
          padding: const EdgeInsets.symmetric(vertical: 4),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              SizedBox(
                width: 120,
                child: Text(
                  '${entry.key}:',
                  style: NovaTextStyles.bodyText2.copyWith(
                    color: NovaColors.textSecondary,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              Expanded(
                child: Text(
                  entry.value.toString(),
                  style: NovaTextStyles.bodyText2.copyWith(
                    color: NovaColors.textPrimary,
                  ),
                ),
              ),
            ],
          ),
        );
      }).toList(),
    );
  }
}
