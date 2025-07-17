# Unified Notifications API - Complete Flutter Integration Guide

## Overview

The Unified Notifications API consolidates AI actions, reports, and notifications into a single collection for simplified notification page management. This guide provides complete details for Flutter integration.

## Base URL and Authentication

**Base URL**: `http://localhost:8001/api/v1/unified-notifications`
**Authentication**: JWT token in `Authorization: Bearer {token}` header

## API Endpoints

### 1. 📋 Get Notifications List

```http
GET /api/v1/unified-notifications/
```

**Query Parameters**:
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `notification_type`: Filter by type (optional)
- `status`: Filter by status (optional)
- `priority`: Filter by priority (optional)
- `action_status`: Filter by action status (optional)
- `include_read`: Include read notifications (default: true)

**Response Structure**:
```json
{
  "notifications": [
    {
      "notification_id": "uuid",
      "owner_id": "user_id",
      "title": "Create Black Friday Coupon",
      "message": "AI suggests creating a 25% discount",
      "notification_type": "action_required",
      "priority": "high",
      "status": "unread",
      "icon": "coupon",
      "color": "orange",
      "emoji": "🎟️",
      "action_type": "create_coupon",
      "action_status": "pending",
      "action_data": {
        "discount_value": 25,
        "discount_type": "percentage",
        "minimum_order_amount": 50
      },
      "requires_approval": true,
      "can_approve": true,
      "can_reject": true,
      "approval_buttons": [
        {
          "action_id": "approve_123",
          "label": "Approve",
          "action_type": "approve",
          "is_primary": true,
          "color": "green",
          "icon": "check"
        },
        {
          "action_id": "reject_123",
          "label": "Reject",
          "action_type": "reject",
          "is_primary": false,
          "color": "red",
          "icon": "close"
        }
      ],
      "expires_at": "2025-07-17T10:00:00Z",
      "created_at": "2025-07-16T10:00:00Z",
      "ai_suggestion": "Analysis shows 25% discount could increase sales by 40%"
    }
  ],
  "total_count": 45,
  "unread_count": 8,
  "pending_actions_count": 3,
  "has_more": true,
  "next_page": 2,
  "type_counts": {
    "action_required": 12,
    "report_generated": 8,
    "business_alert": 25
  },
  "priority_counts": {
    "high": 5,
    "normal": 30,
    "low": 10
  },
  "action_status_counts": {
    "pending": 3,
    "approved": 7,
    "rejected": 2
  }
}
```

### 2. 📄 Get Notification Details

```http
GET /api/v1/unified-notifications/{notification_id}
```

**Response**: Single notification object with full details

### 3. ✅ Approve/Reject Action

```http
POST /api/v1/unified-notifications/{notification_id}/approve
```

**Request Body**:
```json
{
  "approved": true,
  "rejection_reason": "Budget constraints" // Only if approved = false
}
```

**Response**:
```json
{
  "message": "Action approved successfully",
  "notification": { /* updated notification object */ },
  "execution_result": { /* result of action execution */ }
}
```

### 4. 👋 Dismiss Notification

```http
POST /api/v1/unified-notifications/{notification_id}/dismiss
```

### 5. 👁️ Mark as Read

```http
POST /api/v1/unified-notifications/{notification_id}/mark-read
```

### 6. 📊 Get Dashboard Statistics

```http
GET /api/v1/unified-notifications/stats/dashboard
```

**Response**:
```json
{
  "total_notifications": 45,
  "unread_count": 8,
  "pending_actions_count": 3,
  "completed_actions_count": 15,
  "rejected_actions_count": 2,
  "reports_count": 8,
  "today_count": 5,
  "this_week_count": 12,
  "this_month_count": 25,
  "type_distribution": {
    "action_required": 12,
    "report_generated": 8,
    "business_alert": 25
  },
  "avg_response_time_minutes": 45.5,
  "approval_rate": 0.85,
  "interaction_rate": 0.75
}
```

## Notification Types

### 1. **ACTION_REQUIRED** - Requires User Action
- **When to show buttons**: When `requires_approval: true` and `action_status: "pending"`
- **Button types**: Approve/Reject buttons
- **Expiration**: Check `expires_at` field
- **Re-request capability**: After rejection, can be re-requested

### 2. **REPORT_GENERATED** - Reports Ready
- **When to show buttons**: Always show "View Report" and "Download" buttons
- **Button types**: View, Download
- **No expiration**: Reports remain available

### 3. **BUSINESS_ALERT** - General Notifications
- **When to show buttons**: Only "Dismiss" button
- **Button types**: Dismiss
- **No action required**: Informational only

## Flutter Integration Details

### 1. **Button Display Logic**

```dart
Widget buildNotificationButtons(UnifiedNotification notification) {
  List<Widget> buttons = [];
  
  // Action notifications (coupons, emails, etc.)
  if (notification.notificationType == 'action_required') {
    if (notification.actionStatus == 'pending' && 
        notification.requiresApproval && 
        !notification.isExpired()) {
      
      // Show approval buttons
      buttons.addAll([
        ElevatedButton(
          onPressed: () => approveAction(notification.notificationId),
          style: ElevatedButton.styleFrom(backgroundColor: Colors.green),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.check),
              SizedBox(width: 8),
              Text('Approve')
            ],
          ),
        ),
        SizedBox(width: 8),
        OutlinedButton(
          onPressed: () => rejectAction(notification.notificationId),
          style: OutlinedButton.styleFrom(foregroundColor: Colors.red),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.close),
              SizedBox(width: 8),
              Text('Reject')
            ],
          ),
        ),
      ]);
    }
    
    // Show status badge for processed actions
    if (notification.actionStatus == 'approved') {
      buttons.add(
        Chip(
          label: Text('✅ Approved'),
          backgroundColor: Colors.green.shade100,
        )
      );
    } else if (notification.actionStatus == 'rejected') {
      buttons.add(
        Chip(
          label: Text('❌ Rejected'),
          backgroundColor: Colors.red.shade100,
        )
      );
    }
  }
  
  // Report notifications
  else if (notification.notificationType == 'report_generated' || 
           notification.notificationType == 'report_ready') {
    buttons.addAll([
      ElevatedButton(
        onPressed: () => viewReport(notification.reportId),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.visibility),
            SizedBox(width: 8),
            Text('View Report')
          ],
        ),
      ),
      SizedBox(width: 8),
      OutlinedButton(
        onPressed: () => downloadReport(notification.reportId),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.download),
            SizedBox(width: 8),
            Text('Download')
          ],
        ),
      ),
    ]);
  }
  
  // General notifications
  else {
    buttons.add(
      TextButton(
        onPressed: () => dismissNotification(notification.notificationId),
        child: Text('Dismiss'),
      )
    );
  }
  
  return Wrap(
    spacing: 8,
    runSpacing: 8,
    children: buttons,
  );
}
```

### 2. **Re-request Logic for Failed Actions**

```dart
class NotificationService {
  Future<void> approveAction(String notificationId) async {
    try {
      final response = await dio.post(
        '/api/v1/unified-notifications/$notificationId/approve',
        data: {'approved': true},
      );
      
      if (response.statusCode == 200) {
        // Success - refresh notifications
        await refreshNotifications();
        showSuccess('Action approved successfully');
        
        // Check if execution failed
        final result = response.data;
        if (result['notification']['action_status'] == 'failed') {
          showRetryOption(notificationId, result['notification']);
        }
      }
    } catch (e) {
      showError('Failed to approve action: $e');
    }
  }
  
  void showRetryOption(String notificationId, Map<String, dynamic> notification) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Action Execution Failed'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('The action was approved but failed to execute:'),
            SizedBox(height: 8),
            Text(
              notification['execution_error'] ?? 'Unknown error',
              style: TextStyle(
                color: Colors.red,
                fontWeight: FontWeight.bold,
              ),
            ),
            SizedBox(height: 16),
            Text('Would you like to retry this action?'),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(context);
              retryAction(notificationId);
            },
            child: Text('Retry'),
          ),
        ],
      ),
    );
  }
  
  Future<void> retryAction(String notificationId) async {
    // Implementation depends on your retry mechanism
    // You might need to call a separate retry endpoint
    await approveAction(notificationId);
  }
}
```

### 3. **Notification Card Layout**

```dart
class NotificationCard extends StatelessWidget {
  final UnifiedNotification notification;
  
  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header with icon and title
            Row(
              children: [
                buildNotificationIcon(),
                SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        notification.title,
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      Text(
                        formatDateTime(notification.createdAt),
                        style: TextStyle(
                          color: Colors.grey[600],
                          fontSize: 12,
                        ),
                      ),
                    ],
                  ),
                ),
                buildPriorityBadge(),
              ],
            ),
            
            SizedBox(height: 12),
            
            // Message content
            Text(
              notification.message,
              style: TextStyle(fontSize: 14),
            ),
            
            // AI suggestion (for action notifications)
            if (notification.aiSuggestion != null) ...[
              SizedBox(height: 8),
              Container(
                padding: EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: Colors.blue.shade50,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(Icons.lightbulb, color: Colors.blue, size: 16),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        notification.aiSuggestion!,
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.blue.shade800,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
            
            // Expiration warning
            if (notification.expiresAt != null && 
                notification.actionStatus == 'pending') ...[
              SizedBox(height: 8),
              buildExpirationWarning(),
            ],
            
            SizedBox(height: 16),
            
            // Action buttons
            buildNotificationButtons(notification),
          ],
        ),
      ),
    );
  }
  
  Widget buildExpirationWarning() {
    final now = DateTime.now();
    final expiresAt = DateTime.parse(notification.expiresAt!);
    final timeLeft = expiresAt.difference(now);
    
    if (timeLeft.inMinutes < 60) {
      return Container(
        padding: EdgeInsets.all(8),
        decoration: BoxDecoration(
          color: Colors.orange.shade50,
          borderRadius: BorderRadius.circular(8),
        ),
        child: Row(
          children: [
            Icon(Icons.timer, color: Colors.orange, size: 16),
            SizedBox(width: 8),
            Text(
              'Expires in ${timeLeft.inMinutes} minutes',
              style: TextStyle(
                color: Colors.orange.shade800,
                fontWeight: FontWeight.bold,
              ),
            ),
          ],
        ),
      );
    }
    
    return SizedBox.shrink();
  }
}
```

### 4. **Notification Badge and Counts**

```dart
class NotificationBadge extends StatelessWidget {
  final int count;
  final Color color;
  
  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        count.toString(),
        style: TextStyle(
          color: Colors.white,
          fontSize: 12,
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }
}

class NotificationTabBar extends StatelessWidget {
  final NotificationStats stats;
  
  @override
  Widget build(BuildContext context) {
    return TabBar(
      tabs: [
        Tab(
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('All'),
              SizedBox(width: 8),
              if (stats.totalNotifications > 0)
                NotificationBadge(
                  count: stats.totalNotifications,
                  color: Colors.blue,
                ),
            ],
          ),
        ),
        Tab(
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Actions'),
              SizedBox(width: 8),
              if (stats.pendingActionsCount > 0)
                NotificationBadge(
                  count: stats.pendingActionsCount,
                  color: Colors.orange,
                ),
            ],
          ),
        ),
        Tab(
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Reports'),
              SizedBox(width: 8),
              if (stats.reportsCount > 0)
                NotificationBadge(
                  count: stats.reportsCount,
                  color: Colors.green,
                ),
            ],
          ),
        ),
      ],
    );
  }
}
```

### 5. **Where to Place Buttons in Flutter App**

#### **Main Notification List** (`/notifications`)
```dart
class NotificationListPage extends StatefulWidget {
  @override
  _NotificationListPageState createState() => _NotificationListPageState();
}

class _NotificationListPageState extends State<NotificationListPage> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Notifications'),
        actions: [
          // Mark all as read button
          IconButton(
            icon: Icon(Icons.done_all),
            onPressed: markAllAsRead,
          ),
        ],
      ),
      body: Column(
        children: [
          // Statistics cards
          NotificationStatsCards(),
          
          // Tab bar for filtering
          NotificationTabBar(stats: stats),
          
          // Notification list
          Expanded(
            child: ListView.builder(
              itemCount: notifications.length,
              itemBuilder: (context, index) {
                return NotificationCard(
                  notification: notifications[index],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
```

#### **Dashboard Widget** (show urgent actions)
```dart
class DashboardNotificationWidget extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.notifications, color: Colors.orange),
                SizedBox(width: 8),
                Text(
                  'Pending Actions',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Spacer(),
                if (pendingActionsCount > 0)
                  NotificationBadge(
                    count: pendingActionsCount,
                    color: Colors.red,
                  ),
              ],
            ),
            SizedBox(height: 12),
            if (pendingActionsCount > 0) ...[
              // Show first 3 pending actions
              ...pendingActions.take(3).map((notification) => 
                CompactNotificationCard(notification: notification)
              ),
              if (pendingActionsCount > 3)
                TextButton(
                  onPressed: () => Navigator.pushNamed(context, '/notifications'),
                  child: Text('View all ${pendingActionsCount} pending actions'),
                ),
            ] else ...[
              Text(
                'No pending actions',
                style: TextStyle(color: Colors.grey[600]),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
```

#### **Bottom Navigation Badge**
```dart
class MainBottomNavigation extends StatelessWidget {
  final int unreadCount;
  
  @override
  Widget build(BuildContext context) {
    return BottomNavigationBar(
      items: [
        BottomNavigationBarItem(
          icon: Icon(Icons.home),
          label: 'Home',
        ),
        BottomNavigationBarItem(
          icon: Stack(
            children: [
              Icon(Icons.notifications),
              if (unreadCount > 0)
                Positioned(
                  right: 0,
                  top: 0,
                  child: Container(
                    padding: EdgeInsets.all(2),
                    decoration: BoxDecoration(
                      color: Colors.red,
                      borderRadius: BorderRadius.circular(6),
                    ),
                    constraints: BoxConstraints(
                      minWidth: 12,
                      minHeight: 12,
                    ),
                    child: Text(
                      '$unreadCount',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 8,
                      ),
                      textAlign: TextAlign.center,
                    ),
                  ),
                ),
            ],
          ),
          label: 'Notifications',
        ),
        BottomNavigationBarItem(
          icon: Icon(Icons.settings),
          label: 'Settings',
        ),
      ],
    );
  }
}
```

## Summary

### When to Show Buttons:
1. **Action Required**: Show Approve/Reject buttons when `action_status == "pending"` and not expired
2. **Reports**: Always show View/Download buttons
3. **General Notifications**: Show Dismiss button

### Button Placement:
1. **Main Notifications Page**: Full notification cards with all buttons
2. **Dashboard**: Compact cards with primary action only
3. **Bottom Navigation**: Show unread count badge
4. **App Bar**: Mark all as read button

### Re-request Logic:
- After rejection, actions can be re-requested through the AI system
- Failed executions show retry options
- Expired actions are automatically hidden

This comprehensive system provides a unified interface for all notification types while maintaining clear visual hierarchy and user experience patterns.