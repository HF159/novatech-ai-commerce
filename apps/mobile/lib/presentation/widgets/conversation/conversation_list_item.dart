import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../../data/models/conversation_model.dart';
import '../../../data/models/conversation_model_simple.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../core/constants/app_constants.dart';

class ConversationListItem extends StatelessWidget {
  final ConversationSimple conversation;
  final VoidCallback? onTap;
  final VoidCallback? onDelete;
  final VoidCallback? onShare;

  const ConversationListItem({
    super.key,
    required this.conversation,
    this.onTap,
    this.onDelete,
    this.onShare,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: AppConstants.defaultMargin),
      decoration: BoxDecoration(
        color: NovaColors.surface,
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        border: Border.all(color: NovaColors.borderColor, width: 1),
      ),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        child: Padding(
          padding: const EdgeInsets.all(AppConstants.defaultPadding),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header with title and menu
              Row(
                children: [
                  Expanded(
                    child: Text(
                      conversation.title,
                      style: NovaTextStyles.titleMedium.copyWith(
                        color: NovaColors.textPrimary,
                        fontWeight: FontWeight.w600,
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
                  _buildStatusIndicator(),
                  const SizedBox(width: 8),
                  PopupMenuButton<String>(
                    icon: Icon(
                      Icons.more_vert,
                      color: NovaColors.textSecondary,
                      size: 20,
                    ),
                    color: NovaColors.surface,
                    onSelected: (value) => _handleMenuAction(value),
                    itemBuilder: (context) => [
                      PopupMenuItem(
                        value: 'share',
                        child: Row(
                          children: [
                            Icon(Icons.share, color: NovaColors.textSecondary, size: 18),
                            const SizedBox(width: 12),
                            Text(
                              'Share',
                              style: NovaTextStyles.bodyMedium.copyWith(
                                color: NovaColors.textSecondary,
                              ),
                            ),
                          ],
                        ),
                      ),
                      PopupMenuItem(
                        value: 'delete',
                        child: Row(
                          children: [
                            Icon(Icons.delete, color: NovaColors.error, size: 18),
                            const SizedBox(width: 12),
                            Text(
                              'Delete',
                              style: NovaTextStyles.bodyMedium.copyWith(
                                color: NovaColors.error,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ],
              ),
              
              const SizedBox(height: 12),
              
              // Preview content
              if (conversation.preview.isNotEmpty) ...[
                Text(
                  conversation.preview,
                  style: NovaTextStyles.bodyMedium.copyWith(
                    color: NovaColors.textSecondary,
                    height: 1.4,
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 12),
              ],
              
              // Footer with metadata
              Row(
                children: [
                  Icon(
                    Icons.chat_bubble_outline,
                    size: 16,
                    color: NovaColors.textSecondary,
                  ),
                  const SizedBox(width: 4),
                  Text(
                    '${conversation.messageCount} messages',
                    style: NovaTextStyles.bodySmall.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                  ),
                  const SizedBox(width: 16),
                  Icon(
                    Icons.access_time,
                    size: 16,
                    color: NovaColors.textSecondary,
                  ),
                  const SizedBox(width: 4),
                  Text(
                    _formatDuration(conversation.duration),
                    style: NovaTextStyles.bodySmall.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                  ),
                  const Spacer(),
                  Text(
                    _formatTimestamp(conversation.timestamp),
                    style: NovaTextStyles.bodySmall.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                  ),
                ],
              ),
              
              // Topic tags
              if (conversation.topics.isNotEmpty) ...[
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 4,
                  children: conversation.topics.take(3).map((topic) {
                    return Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 8,
                        vertical: 4,
                      ),
                      decoration: BoxDecoration(
                        color: NovaColors.primary.withOpacity(0.1),
                        borderRadius: BorderRadius.circular(4),
                        border: Border.all(
                          color: NovaColors.primary.withOpacity(0.3),
                          width: 1,
                        ),
                      ),
                      child: Text(
                        topic,
                        style: NovaTextStyles.bodySmall.copyWith(
                          color: NovaColors.primary,
                          fontSize: 11,
                        ),
                      ),
                    );
                  }).toList(),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildStatusIndicator() {
    Color statusColor;
    IconData statusIcon;
    
    switch (conversation.status) {
      case ConversationStatus.active:
        statusColor = NovaColors.success;
        statusIcon = Icons.fiber_manual_record;
        break;
      case ConversationStatus.completed:
        statusColor = NovaColors.textSecondary;
        statusIcon = Icons.check_circle_outline;
        break;
      case ConversationStatus.error:
        statusColor = NovaColors.error;
        statusIcon = Icons.error_outline;
        break;
      default:
        statusColor = NovaColors.textSecondary;
        statusIcon = Icons.help_outline;
    }

    return Icon(
      statusIcon,
      size: 16,
      color: statusColor,
    );
  }

  void _handleMenuAction(String action) {
    switch (action) {
      case 'share':
        onShare?.call();
        break;
      case 'delete':
        onDelete?.call();
        break;
    }
  }

  String _formatTimestamp(DateTime timestamp) {
    final now = DateTime.now();
    final difference = now.difference(timestamp);

    if (difference.inDays == 0) {
      return DateFormat('h:mm a').format(timestamp);
    } else if (difference.inDays == 1) {
      return 'Yesterday';
    } else if (difference.inDays < 7) {
      return DateFormat('EEEE').format(timestamp);
    } else {
      return DateFormat('MMM dd').format(timestamp);
    }
  }

  String _formatDuration(Duration duration) {
    final hours = duration.inHours;
    final minutes = duration.inMinutes.remainder(60);
    final seconds = duration.inSeconds.remainder(60);

    if (hours > 0) {
      return '${hours}h ${minutes}m';
    } else if (minutes > 0) {
      return '${minutes}m ${seconds}s';
    } else {
      return '${seconds}s';
    }
  }
}