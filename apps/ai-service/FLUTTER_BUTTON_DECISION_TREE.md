# Flutter Button Decision Tree - Unified Notifications

## Quick Reference: When to Show Which Buttons

### 🎯 **Action Required Notifications** (`action_required`)

```dart
if (notification.notificationType == 'action_required') {
  if (notification.actionStatus == 'pending' && 
      notification.requiresApproval && 
      !notification.isExpired()) {
    
    // Show APPROVE and REJECT buttons
    return [
      ApproveButton(color: Colors.green),
      RejectButton(color: Colors.red)
    ];
  }
  
  else if (notification.actionStatus == 'approved') {
    // Show status badge only
    return [StatusBadge(text: "✅ Approved", color: Colors.green)];
  }
  
  else if (notification.actionStatus == 'rejected') {
    // Show status badge + re-request option
    return [
      StatusBadge(text: "❌ Rejected", color: Colors.red),
      ReRequestButton(text: "Request Again")
    ];
  }
  
  else if (notification.actionStatus == 'failed') {
    // Show retry option
    return [
      StatusBadge(text: "⚠️ Failed", color: Colors.orange),
      RetryButton(text: "Retry Action")
    ];
  }
  
  else if (notification.isExpired()) {
    // Show expired badge + re-request
    return [
      StatusBadge(text: "⏰ Expired", color: Colors.grey),
      ReRequestButton(text: "Request Again")
    ];
  }
}
```

### 📊 **Report Notifications** (`report_generated`, `report_ready`)

```dart
if (notification.notificationType == 'report_generated' || 
    notification.notificationType == 'report_ready') {
  
  // Always show VIEW and DOWNLOAD buttons
  return [
    ViewButton(icon: Icons.visibility),
    DownloadButton(icon: Icons.download)
  ];
}
```

### 🔔 **General Notifications** (all other types)

```dart
else {
  // Show DISMISS button only
  return [DismissButton(text: "Dismiss")];
}
```

## 🎨 **Visual Layout Guidelines**

### **Primary Actions** (Left side, prominent)
- **Approve**: Green button, check icon
- **View Report**: Blue button, eye icon
- **Retry**: Orange button, refresh icon

### **Secondary Actions** (Right side, less prominent)
- **Reject**: Red outlined button, X icon
- **Download**: Blue outlined button, download icon
- **Dismiss**: Gray text button

### **Status Badges** (Replace buttons when action is complete)
- **Approved**: Green chip with checkmark
- **Rejected**: Red chip with X
- **Failed**: Orange chip with warning
- **Expired**: Gray chip with clock

## 📱 **Button Placement by Screen**

### **Main Notifications Page**
```dart
// Full buttons with text and icons
ElevatedButton.icon(
  onPressed: approveAction,
  icon: Icon(Icons.check),
  label: Text('Approve'),
  style: ElevatedButton.styleFrom(backgroundColor: Colors.green),
)
```

### **Dashboard Widget** (Compact)
```dart
// Icon-only buttons to save space
IconButton(
  onPressed: approveAction,
  icon: Icon(Icons.check),
  color: Colors.green,
  tooltip: 'Approve',
)
```

### **Notification Details Page**
```dart
// Large buttons with full text
SizedBox(
  width: double.infinity,
  child: ElevatedButton(
    onPressed: approveAction,
    child: Text('Approve Action'),
  ),
)
```

## 🔄 **Re-request Logic Flow**

### **When User Can Re-request**
1. **After Rejection**: Always allow re-request
2. **After Expiration**: Allow re-request if action is still relevant
3. **After Failure**: Allow retry (different from re-request)

### **How Re-request Works**
```dart
Future<void> reRequestAction(String originalNotificationId) async {
  // This would trigger the AI to create a new action notification
  // with the same parameters but new notification_id
  
  final response = await dio.post(
    '/api/v1/ai-actions/re-request',
    data: {
      'original_notification_id': originalNotificationId,
      'reason': 'User requested again after rejection/expiration'
    }
  );
  
  if (response.statusCode == 200) {
    showSuccess('Action re-requested successfully');
    refreshNotifications();
  }
}
```

## 🚨 **Important Notes**

### **Expiration Handling**
- Check `expires_at` field against current time
- Show countdown timer when < 1 hour remaining
- Hide approve/reject buttons when expired
- Show "Expired" badge and re-request option

### **Real-time Updates**
- Listen for WebSocket updates for real-time button state changes
- Refresh notification list after any action
- Show loading states during API calls

### **Error Handling**
- Show specific error messages for each action type
- Provide retry options for network failures
- Display execution errors clearly to user

### **Accessibility**
- Add proper tooltips and semantic labels
- Ensure sufficient color contrast
- Support keyboard navigation
- Provide screen reader descriptions

## 🎯 **Key Decision Points Summary**

| Notification Type | Condition | Buttons to Show |
|------------------|-----------|-----------------|
| `action_required` | `status=pending` & not expired | Approve + Reject |
| `action_required` | `status=approved` | Status badge only |
| `action_required` | `status=rejected` | Status badge + Re-request |
| `action_required` | `status=failed` | Status badge + Retry |
| `action_required` | `expired` | Status badge + Re-request |
| `report_generated` | Always | View + Download |
| `report_ready` | Always | View + Download |
| Other types | Always | Dismiss only |

This decision tree ensures consistent button behavior across your Flutter app while providing clear user feedback and appropriate action options.