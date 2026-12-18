import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/models/unified_notification_model.dart';
import '../../../data/services/notifications_api_service.dart';
import '../../providers/notification_provider.dart';
import '../../widgets/notifications/notification_card.dart';
import '../../widgets/notifications/notification_filter.dart';
import '../../widgets/notifications/notification_stats.dart';
import '../../widgets/common/nova_app_bar.dart';
import '../../widgets/common/nova_loading_indicator.dart';
import '../../widgets/common/nova_empty_state.dart';
import 'notification_detail_screen.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> with TickerProviderStateMixin {
  late TabController _tabController;
  late ScrollController _scrollController;
  bool _showFilters = false;
  bool _showStats = false;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 4, vsync: this);
    _scrollController = ScrollController();
    _scrollController.addListener(_onScroll);
    
    // Initialize the provider
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<NotificationProvider>().initialize();
    });
  }

  @override
  void dispose() {
    _tabController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _onScroll() {
    if (_scrollController.position.pixels >= _scrollController.position.maxScrollExtent - 200) {
      context.read<NotificationProvider>().loadMoreNotifications();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      appBar: NovaAppBar(
        title: 'Notifications',
        actions: [
          IconButton(
            icon: Icon(
              _showStats ? Icons.list : Icons.analytics,
              color: NovaColors.textPrimary,
            ),
            onPressed: () {
              setState(() {
                _showStats = !_showStats;
              });
            },
          ),
          IconButton(
            icon: Icon(
              _showFilters ? Icons.filter_list_off : Icons.filter_list,
              color: NovaColors.textPrimary,
            ),
            onPressed: () {
              setState(() {
                _showFilters = !_showFilters;
              });
            },
          ),
          Consumer<NotificationProvider>(
            builder: (context, provider, child) {
              return IconButton(
                icon: const Icon(Icons.refresh, color: NovaColors.textPrimary),
                onPressed: provider.isLoading ? null : () {
                  provider.refreshNotifications();
                },
              );
            },
          ),
        ],
      ),
      body: Consumer<NotificationProvider>(
        builder: (context, provider, child) {
          return Column(
            children: [
              _buildHeader(provider),
              if (_showStats)
                NotificationStatsWidget(
                  stats: provider.stats,
                  onRefresh: provider.loadStats,
                ),
              if (_showFilters)
                NotificationFilter(
                  selectedType: provider.selectedType,
                  selectedStatus: provider.selectedStatus,
                  selectedActionStatus: provider.selectedActionStatus,
                  onTypeChanged: provider.filterByType,
                  onStatusChanged: provider.filterByStatus,
                  onActionStatusChanged: provider.filterByActionStatus,
                  onClearFilters: provider.clearFilters,
                ),
              _buildTabBar(provider),
              Expanded(
                child: _buildTabBarView(provider),
              ),
            ],
          );
        },
      ),
      floatingActionButton: _buildFloatingActionButton(),
    );
  }

  Widget _buildHeader(NotificationProvider provider) {
    return Container(
      padding: const EdgeInsets.all(16),
      child: Row(
        children: [
          Expanded(
            child: _buildQuickStatsCard(
              'Total',
              provider.notifications.length.toString(),
              Icons.notifications,
              NovaColors.primary,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: _buildQuickStatsCard(
              'Unread',
              provider.unreadCount.toString(),
              Icons.mark_email_unread,
              Colors.orange,
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: _buildQuickStatsCard(
              'Pending',
              provider.pendingActionsCount.toString(),
              Icons.pending_actions,
              Colors.red,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildQuickStatsCard(String title, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NovaColors.cardDark,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(
          color: color.withOpacity(0.3),
          width: 1,
        ),
      ),
      child: Column(
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(height: 4),
          Text(
            value,
            style: NovaTextStyles.heading3.copyWith(
              color: color,
              fontWeight: FontWeight.bold,
            ),
          ),
          Text(
            title,
            style: NovaTextStyles.caption.copyWith(
              color: NovaColors.textSecondary,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTabBar(NotificationProvider provider) {
    return Container(
      color: NovaColors.backgroundDark,
      child: TabBar(
        controller: _tabController,
        tabs: [
          Tab(
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.notifications),
                const SizedBox(width: 8),
                Text('All (${provider.notifications.length})'),
              ],
            ),
          ),
          Tab(
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.task_alt),
                const SizedBox(width: 8),
                Text('Actions (${provider.pendingActionsCount})'),
              ],
            ),
          ),
          Tab(
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.analytics),
                const SizedBox(width: 8),
                Text('Reports (${provider.reportNotifications.length})'),
              ],
            ),
          ),
          Tab(
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.business),
                const SizedBox(width: 8),
                Text('Alerts (${provider.businessAlertNotifications.length})'),
              ],
            ),
          ),
        ],
        labelColor: NovaColors.primary,
        unselectedLabelColor: NovaColors.textSecondary,
        indicatorColor: NovaColors.primary,
        isScrollable: true,
      ),
    );
  }

  Widget _buildTabBarView(NotificationProvider provider) {
    return TabBarView(
      controller: _tabController,
      children: [
        _buildNotificationList(provider.notifications, provider),
        _buildNotificationList(provider.actionRequiredNotifications, provider),
        _buildNotificationList(provider.reportNotifications, provider),
        _buildNotificationList(provider.businessAlertNotifications, provider),
      ],
    );
  }

  Widget _buildNotificationList(List<UnifiedNotification> notifications, NotificationProvider provider) {
    if (provider.isLoading && notifications.isEmpty) {
      return const Center(
        child: NovaLoadingIndicator(),
      );
    }

    if (provider.error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.error_outline,
              color: NovaColors.error,
              size: 48,
            ),
            const SizedBox(height: 16),
            Text(
              'Error loading notifications',
              style: NovaTextStyles.heading3.copyWith(
                color: NovaColors.textPrimary,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              provider.error!,
              style: NovaTextStyles.bodyText2.copyWith(
                color: NovaColors.textSecondary,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: provider.refreshNotifications,
              child: const Text('Retry'),
            ),
          ],
        ),
      );
    }

    if (notifications.isEmpty) {
      return const NovaEmptyState(
        icon: Icons.notifications_none,
        title: 'No notifications',
        subtitle: 'You have no notifications at the moment.',
      );
    }

    return RefreshIndicator(
      onRefresh: provider.refreshNotifications,
      child: ListView.builder(
        controller: _scrollController,
        itemCount: notifications.length + (provider.hasMore ? 1 : 0),
        itemBuilder: (context, index) {
          if (index == notifications.length) {
            return provider.isLoading
                ? const Center(
                    child: Padding(
                      padding: EdgeInsets.all(16),
                      child: NovaLoadingIndicator(),
                    ),
                  )
                : const SizedBox.shrink();
          }

          final notification = notifications[index];
          return NotificationCard(
            notification: notification,
            onTap: () => _onNotificationTap(notification, provider),
            onMarkAsRead: notification.isUnread
                ? () => provider.markAsRead(notification.notificationId)
                : null,
            onDismiss: () => provider.dismissNotification(notification.notificationId),
            onApprove: notification.isActionRequired && notification.isPendingAction
                ? (approved, rejectionReason) => provider.approveAction(
                    notification.notificationId,
                    approved,
                    rejectionReason: rejectionReason,
                  )
                : null,
            onViewReport: notification.isReportGenerated
                ? () => _onViewReport(notification)
                : null,
          );
        },
      ),
    );
  }

  Widget _buildFloatingActionButton() {
    return Consumer<NotificationProvider>(
      builder: (context, provider, child) {
        if (provider.unreadCount == 0) {
          return const SizedBox.shrink();
        }

        return FloatingActionButton.extended(
          onPressed: provider.markAllAsRead,
          backgroundColor: NovaColors.primary,
          label: Text(
            'Mark All Read (${provider.unreadCount})',
            style: const TextStyle(color: Colors.white),
          ),
          icon: const Icon(Icons.done_all, color: Colors.white),
        );
      },
    );
  }

  void _onNotificationTap(UnifiedNotification notification, NotificationProvider provider) {
    // Mark as read if unread
    if (notification.isUnread) {
      provider.markAsRead(notification.notificationId);
    }

    // Navigate to notification details
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => NotificationDetailScreen(
          notificationId: notification.notificationId,
        ),
      ),
    );
  }

  void _onViewReport(UnifiedNotification notification) {
    // Navigate to report view
    if (notification.reportId != null) {
      // TODO: Navigate to report detail screen
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Opening report: ${notification.reportId}'),
          backgroundColor: NovaColors.primary,
        ),
      );
    }
  }
}
