import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/unified_notification_model.dart';

class NotificationStatsWidget extends StatelessWidget {
  final NotificationStats? stats;
  final VoidCallback? onRefresh;

  const NotificationStatsWidget({
    super.key,
    this.stats,
    this.onRefresh,
  });

  @override
  Widget build(BuildContext context) {
    if (stats == null) {
      return const Center(
        child: CircularProgressIndicator(),
      );
    }

    return Container(
      padding: const EdgeInsets.all(16),
      color: NovaColors.backgroundDark,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(
                'Notification Statistics',
                style: NovaTextStyles.heading3.copyWith(
                  color: NovaColors.textPrimary,
                ),
              ),
              const Spacer(),
              if (onRefresh != null)
                IconButton(
                  onPressed: onRefresh,
                  icon: const Icon(Icons.refresh),
                  color: NovaColors.primary,
                ),
            ],
          ),
          const SizedBox(height: 16),
          _buildOverviewCards(),
          const SizedBox(height: 16),
          _buildTypeDistribution(),
          const SizedBox(height: 16),
          _buildPriorityDistribution(),
        ],
      ),
    );
  }

  Widget _buildOverviewCards() {
    return Column(
      children: [
        Row(
          children: [
            Expanded(
              child: _buildStatCard(
                'Total',
                stats!.totalNotifications.toString(),
                Icons.notifications,
                NovaColors.primary,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildStatCard(
                'Unread',
                stats!.unreadCount.toString(),
                Icons.mark_email_unread,
                Colors.orange,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildStatCard(
                'Pending Actions',
                stats!.pendingActionsCount.toString(),
                Icons.pending_actions,
                Colors.red,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildStatCard(
                'Reports',
                stats!.reportsCount.toString(),
                Icons.analytics,
                Colors.blue,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildStatCard(
                'Today',
                stats!.todayCount.toString(),
                Icons.today,
                Colors.green,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildStatCard(
                'This Week',
                stats!.thisWeekCount.toString(),
                Icons.date_range,
                Colors.purple,
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildStatCard(String title, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NovaColors.cardDark,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: color.withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                icon,
                color: color,
                size: 20,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  style: NovaTextStyles.bodyText2.copyWith(
                    color: NovaColors.textSecondary,
                  ),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            value,
            style: NovaTextStyles.heading2.copyWith(
              color: color,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTypeDistribution() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NovaColors.cardDark,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: NovaColors.textSecondary.withOpacity(0.2),
          width: 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Notification Types',
            style: NovaTextStyles.heading3.copyWith(
              color: NovaColors.textPrimary,
            ),
          ),
          const SizedBox(height: 12),
          ...stats!.typeDistribution.entries.map((entry) => 
            _buildDistributionRow(
              _getTypeDisplayName(entry.key),
              entry.value,
              _getTypeColor(entry.key),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPriorityDistribution() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NovaColors.cardDark,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: NovaColors.textSecondary.withOpacity(0.2),
          width: 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Priority Distribution',
            style: NovaTextStyles.heading3.copyWith(
              color: NovaColors.textPrimary,
            ),
          ),
          const SizedBox(height: 12),
          ...stats!.priorityDistribution.entries.map((entry) => 
            _buildDistributionRow(
              _getPriorityDisplayName(entry.key),
              entry.value,
              _getPriorityColor(entry.key),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildDistributionRow(String label, int value, Color color) {
    final total = stats!.totalNotifications;
    final percentage = total > 0 ? (value / total * 100).round() : 0;
    
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Container(
            width: 16,
            height: 16,
            decoration: BoxDecoration(
              color: color,
              borderRadius: BorderRadius.circular(4),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              label,
              style: NovaTextStyles.bodyText2.copyWith(
                color: NovaColors.textPrimary,
              ),
            ),
          ),
          Text(
            '$value ($percentage%)',
            style: NovaTextStyles.bodyText2.copyWith(
              color: NovaColors.textSecondary,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }

  String _getTypeDisplayName(String type) {
    switch (type) {
      case 'action_required':
        return 'Action Required';
      case 'report_generated':
        return 'Report Generated';
      case 'business_alert':
        return 'Business Alert';
      default:
        return type;
    }
  }

  Color _getTypeColor(String type) {
    switch (type) {
      case 'action_required':
        return Colors.red;
      case 'report_generated':
        return Colors.blue;
      case 'business_alert':
        return Colors.orange;
      default:
        return NovaColors.primary;
    }
  }

  String _getPriorityDisplayName(String priority) {
    switch (priority) {
      case 'high':
        return 'High';
      case 'normal':
        return 'Normal';
      case 'low':
        return 'Low';
      default:
        return priority;
    }
  }

  Color _getPriorityColor(String priority) {
    switch (priority) {
      case 'high':
        return Colors.red;
      case 'normal':
        return Colors.green;
      case 'low':
        return Colors.grey;
      default:
        return NovaColors.primary;
    }
  }
}
