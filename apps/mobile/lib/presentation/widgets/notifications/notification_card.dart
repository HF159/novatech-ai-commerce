import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/unified_notification_model.dart';

class NotificationCard extends StatelessWidget {
  final UnifiedNotification notification;
  final VoidCallback? onTap;
  final VoidCallback? onMarkAsRead;
  final VoidCallback? onDismiss;
  final Future<void> Function(bool approved, String? rejectionReason)? onApprove;
  final VoidCallback? onViewReport;

  const NotificationCard({
    super.key,
    required this.notification,
    this.onTap,
    this.onMarkAsRead,
    this.onDismiss,
    this.onApprove,
    this.onViewReport,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
      color: notification.isUnread ? NovaColors.cardDarkUnread : NovaColors.cardDark,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Container(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _buildHeader(),
              const SizedBox(height: 8),
              _buildContent(),
              const SizedBox(height: 12),
              _buildFooter(),
              if (_shouldShowButtons()) ...[
                const SizedBox(height: 12),
                _buildActionButtons(),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: [
        _buildPriorityIcon(),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            notification.title,
            style: NovaTextStyles.heading3.copyWith(
              color: notification.isUnread ? NovaColors.textPrimary : NovaColors.textSecondary,
              fontWeight: notification.isUnread ? FontWeight.bold : FontWeight.normal,
            ),
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
          ),
        ),
        const SizedBox(width: 8),
        _buildStatusBadge(),
      ],
    );
  }

  Widget _buildPriorityIcon() {
    IconData icon;
    Color color;
    
    switch (notification.priority) {
      case 'high':
        icon = Icons.priority_high;
        color = Colors.red;
        break;
      case 'normal':
        icon = Icons.notifications;
        color = NovaColors.primary;
        break;
      case 'low':
        icon = Icons.notifications_none;
        color = NovaColors.textSecondary;
        break;
      default:
        icon = Icons.notifications;
        color = NovaColors.primary;
    }
    
    return Icon(icon, color: color, size: 20);
  }

  Widget _buildStatusBadge() {
    if (notification.isActionRequired) {
      return _buildActionStatusBadge();
    } else if (notification.isUnread) {
      return Container(
        width: 8,
        height: 8,
        decoration: const BoxDecoration(
          color: NovaColors.primary,
          shape: BoxShape.circle,
        ),
      );
    } else {
      return const SizedBox.shrink();
    }
  }

  Widget _buildActionStatusBadge() {
    if (notification.isExpired) {
      return _buildBadge('⏰ Expired', Colors.orange);
    }
    
    switch (notification.actionStatus) {
      case 'pending':
        return _buildBadge('Pending', Colors.orange);
      case 'approved':
        return _buildBadge('✅ Approved', Colors.green);
      case 'rejected':
        return _buildBadge('❌ Rejected', Colors.red);
      case 'completed':
        return _buildBadge('✅ Completed', Colors.green);
      case 'failed':
        return _buildBadge('❌ Failed', Colors.red);
      default:
        return const SizedBox.shrink();
    }
  }

  Widget _buildBadge(String text, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withOpacity(0.2),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withOpacity(0.5)),
      ),
      child: Text(
        text,
        style: NovaTextStyles.caption.copyWith(
          color: color,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }

  Widget _buildContent() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          notification.message,
          style: NovaTextStyles.bodyText2.copyWith(
            color: NovaColors.textSecondary,
          ),
          maxLines: 3,
          overflow: TextOverflow.ellipsis,
        ),
        if (notification.actionData != null) ...[
          const SizedBox(height: 8),
          _buildActionData(),
        ],
        if (notification.reportData != null) ...[
          const SizedBox(height: 8),
          _buildReportData(),
        ],
      ],
    );
  }

  Widget _buildActionData() {
    if (notification.actionData == null) return const SizedBox.shrink();
    
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NovaColors.primary.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: NovaColors.primary.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Action Details:',
            style: NovaTextStyles.caption.copyWith(
              color: NovaColors.primary,
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 4),
          ...notification.actionData!.entries.map((entry) => 
            Text(
              '${entry.key}: ${entry.value}',
              style: NovaTextStyles.caption.copyWith(
                color: NovaColors.textSecondary,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildReportData() {
    if (notification.reportData == null) return const SizedBox.shrink();
    
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.blue.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.blue.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Report Summary:',
            style: NovaTextStyles.caption.copyWith(
              color: Colors.blue,
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 4),
          ...notification.reportData!.entries.take(3).map((entry) => 
            Text(
              '${entry.key}: ${entry.value}',
              style: NovaTextStyles.caption.copyWith(
                color: NovaColors.textSecondary,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFooter() {
    return Row(
      children: [
        Icon(
          _getNotificationTypeIcon(),
          size: 16,
          color: NovaColors.textSecondary,
        ),
        const SizedBox(width: 4),
        Text(
          _getNotificationTypeText(),
          style: NovaTextStyles.caption.copyWith(
            color: NovaColors.textSecondary,
          ),
        ),
        const Spacer(),
        Text(
          _formatTimestamp(notification.createdAt),
          style: NovaTextStyles.caption.copyWith(
            color: NovaColors.textSecondary,
          ),
        ),
      ],
    );
  }

  IconData _getNotificationTypeIcon() {
    switch (notification.notificationType) {
      case 'action_required':
        return Icons.task_alt;
      case 'report_generated':
        return Icons.analytics;
      case 'business_alert':
        return Icons.business;
      default:
        return Icons.notifications;
    }
  }

  String _getNotificationTypeText() {
    switch (notification.notificationType) {
      case 'action_required':
        return 'Action Required';
      case 'report_generated':
        return 'Report Generated';
      case 'business_alert':
        return 'Business Alert';
      default:
        return 'Notification';
    }
  }

  bool _shouldShowButtons() {
    return notification.isActionRequired ||
           notification.isReportGenerated ||
           notification.isBusinessAlert;
  }

  Widget _buildActionButtons() {
    if (notification.isActionRequired) {
      return _buildActionRequiredButtons();
    } else if (notification.isReportGenerated) {
      return _buildReportButtons();
    } else if (notification.isBusinessAlert) {
      return _buildBusinessAlertButtons();
    }
    return const SizedBox.shrink();
  }

  Widget _buildActionRequiredButtons() {
    if (notification.isPendingAction && !notification.isExpired) {
      return Row(
        children: [
          Expanded(
            child: ElevatedButton.icon(
              onPressed: () => _showApprovalDialog(true),
              icon: const Icon(Icons.check),
              label: const Text('Approve'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.green,
                foregroundColor: Colors.white,
              ),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: ElevatedButton.icon(
              onPressed: () => _showApprovalDialog(false),
              icon: const Icon(Icons.close),
              label: const Text('Reject'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.red,
                foregroundColor: Colors.white,
              ),
            ),
          ),
        ],
      );
    }
    return const SizedBox.shrink();
  }

  Widget _buildReportButtons() {
    return Row(
      children: [
        Expanded(
          child: ElevatedButton.icon(
            onPressed: onViewReport,
            icon: const Icon(Icons.visibility),
            label: const Text('View Report'),
            style: ElevatedButton.styleFrom(
              backgroundColor: NovaColors.primary,
              foregroundColor: Colors.white,
            ),
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: ElevatedButton.icon(
            onPressed: onDismiss,
            icon: const Icon(Icons.close),
            label: const Text('Dismiss'),
            style: ElevatedButton.styleFrom(
              backgroundColor: NovaColors.textSecondary,
              foregroundColor: Colors.white,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildBusinessAlertButtons() {
    return Row(
      children: [
        Expanded(
          child: ElevatedButton.icon(
            onPressed: onDismiss,
            icon: const Icon(Icons.close),
            label: const Text('Dismiss'),
            style: ElevatedButton.styleFrom(
              backgroundColor: NovaColors.textSecondary,
              foregroundColor: Colors.white,
            ),
          ),
        ),
      ],
    );
  }

  void _showApprovalDialog(bool approved) {
    // This would typically show a dialog for rejection reason
    // For now, we'll just call the callback directly
    if (onApprove != null) {
      if (approved) {
        onApprove!(true, null);
      } else {
        // Show rejection reason dialog
        _showRejectionDialog();
      }
    }
  }

  void _showRejectionDialog() {
    // This would show a dialog to enter rejection reason
    // For now, we'll use a default reason
    if (onApprove != null) {
      onApprove!(false, 'Action rejected by user');
    }
  }

  String _formatTimestamp(DateTime timestamp) {
    final now = DateTime.now();
    final difference = now.difference(timestamp);
    
    if (difference.inMinutes < 1) {
      return 'Just now';
    } else if (difference.inHours < 1) {
      return '${difference.inMinutes}m ago';
    } else if (difference.inDays < 1) {
      return '${difference.inHours}h ago';
    } else if (difference.inDays < 7) {
      return '${difference.inDays}d ago';
    } else {
      return DateFormat('MMM d, yyyy').format(timestamp);
    }
  }
}
