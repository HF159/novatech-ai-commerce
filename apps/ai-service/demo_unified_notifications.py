#!/usr/bin/env python3
"""
Demo Script: Unified Notifications System

This script demonstrates how the unified notifications system works,
showing the consolidation of actions, notifications, and reports in
a single interface with approval/rejection workflow.
"""

import asyncio
import sys
from datetime import datetime, timedelta
from app.models.unified_notifications import (
    UnifiedNotification, UnifiedNotificationType, NotificationApprovalRequest,
    create_action_notification, create_report_notification, create_business_alert_notification
)
from app.models.ai_actions import ActionType, ActionStatus, ActionPriority
from app.models.notifications import NotificationPriority
from app.services.ai_actions_service import ai_actions_service
from app.config.database import get_mongodb

async def demo_unified_notifications():
    """Demonstrate the unified notifications system"""
    print("🚀 UNIFIED NOTIFICATIONS SYSTEM DEMO")
    print("=" * 50)
    
    try:
        # Initialize database connection
        db = await get_mongodb()
        test_owner_id = "demo_owner_123"
        
        print(f"👤 Demo Owner ID: {test_owner_id}")
        print()
        
        # Demo 1: Create Action Notification (Coupon)
        print("📋 DEMO 1: Action Notification - Coupon Creation")
        print("-" * 45)
        
        coupon_notification = create_action_notification(
            owner_id=test_owner_id,
            action_type=ActionType.CREATE_COUPON,
            action_data={
                "discount_value": 25,
                "discount_type": "percentage", 
                "description": "Black Friday Special Discount",
                "usage_limit": 100,
                "expires_days": 7,
                "minimum_order_amount": 50
            },
            title="🎟️ Black Friday Coupon Request",
            message="AI suggests creating a 25% Black Friday discount for orders over $50",
            ai_suggestion="Analysis shows 25% discount on $50+ orders could increase sales by 40% during Black Friday",
            priority=ActionPriority.HIGH
        )
        
        # Save to database
        await db.unified_notifications.insert_one(coupon_notification.dict())
        print(f"✅ Created coupon action notification: {coupon_notification.notification_id}")
        print(f"   Title: {coupon_notification.title}")
        print(f"   Status: {coupon_notification.get_display_status()}")
        print(f"   Can Approve: {coupon_notification.can_approve}")
        print(f"   Can Reject: {coupon_notification.can_reject}")
        print(f"   Approval Buttons: {len(coupon_notification.approval_buttons)}")
        print()
        
        # Demo 2: Create Action Notification (Email Campaign)
        print("📋 DEMO 2: Action Notification - Email Campaign")
        print("-" * 45)
        
        email_notification = create_action_notification(
            owner_id=test_owner_id,
            action_type=ActionType.SEND_EMAIL,
            action_data={
                "subject_line": "Exclusive Black Friday Preview",
                "email_content": "Get early access to our biggest sale of the year!",
                "target_segment": "frequent_buyers",
                "include_coupon": True,
                "coupon_value": 20
            },
            title="📧 Email Campaign Request", 
            message="AI suggests sending Black Friday preview email to frequent buyers",
            ai_suggestion="Frequent buyers have 85% open rate and 32% conversion for exclusive previews",
            priority=ActionPriority.MEDIUM
        )
        
        await db.unified_notifications.insert_one(email_notification.dict())
        print(f"✅ Created email action notification: {email_notification.notification_id}")
        print(f"   Title: {email_notification.title}")
        print(f"   Target: {email_notification.action_data.get('target_segment')}")
        print(f"   Status: {email_notification.get_display_status()}")
        print()
        
        # Demo 3: Create Report Notification
        print("📋 DEMO 3: Report Notification")
        print("-" * 45)
        
        report_notification = create_report_notification(
            owner_id=test_owner_id,
            report_id="report_blackfriday_2024",
            report_type="sales_forecast",
            title="📊 Black Friday Sales Forecast",
            message="Your Black Friday sales forecast report is ready for review",
            report_data={
                "forecast_period": "November 2024",
                "expected_revenue": "$125,000",
                "predicted_orders": 850,
                "top_categories": ["Electronics", "Fashion", "Home"]
            },
            download_url="/reports/blackfriday_forecast.pdf"
        )
        
        await db.unified_notifications.insert_one(report_notification.dict())
        print(f"✅ Created report notification: {report_notification.notification_id}")
        print(f"   Title: {report_notification.title}")
        print(f"   Type: {report_notification.report_type}")
        print(f"   Has Download: {bool(report_notification.report_download_url)}")
        print(f"   Actions Available: {len(report_notification.actions)}")
        print()
        
        # Demo 4: Create Business Alert
        print("📋 DEMO 4: Business Alert Notification")
        print("-" * 45)
        
        alert_notification = create_business_alert_notification(
            owner_id=test_owner_id,
            title="⚠️ Low Inventory Alert",
            message="5 popular products are running low on stock and may need restocking",
            alert_data={
                "low_stock_products": [
                    {"name": "iPhone 15 Pro", "current_stock": 3, "recommended_reorder": 25},
                    {"name": "Samsung Galaxy S24", "current_stock": 2, "recommended_reorder": 20},
                    {"name": "AirPods Pro", "current_stock": 1, "recommended_reorder": 30}
                ],
                "urgency_level": "medium",
                "estimated_stockout": "3-5 days"
            },
            priority=NotificationPriority.HIGH
        )
        
        await db.unified_notifications.insert_one(alert_notification.dict())
        print(f"✅ Created business alert: {alert_notification.notification_id}")
        print(f"   Title: {alert_notification.title}")
        print(f"   Priority: {alert_notification.priority}")
        print(f"   Type: {alert_notification.notification_type}")
        print()
        
        # Demo 5: Simulate Approval Workflow
        print("📋 DEMO 5: Action Approval Workflow")
        print("-" * 45)
        
        # Approve the coupon action
        print(f"🔄 Approving coupon action: {coupon_notification.notification_id}")
        coupon_notification.approve_action("demo_owner_123")
        
        # Update in database
        await db.unified_notifications.update_one(
            {"notification_id": coupon_notification.notification_id},
            {"$set": coupon_notification.dict()}
        )
        
        print(f"✅ Coupon action approved!")
        print(f"   New Status: {coupon_notification.get_display_status()}")
        print(f"   Approved At: {coupon_notification.approved_at}")
        print(f"   Can Still Approve: {coupon_notification.can_approve}")
        print()
        
        # Reject the email action
        print(f"🔄 Rejecting email action: {email_notification.notification_id}")
        email_notification.reject_action("demo_owner_123", "Budget constraints for Q4")
        
        # Update in database
        await db.unified_notifications.update_one(
            {"notification_id": email_notification.notification_id},
            {"$set": email_notification.dict()}
        )
        
        print(f"❌ Email action rejected!")
        print(f"   New Status: {email_notification.get_display_status()}")
        print(f"   Rejection Reason: {email_notification.rejection_reason}")
        print(f"   Rejected At: {email_notification.rejected_at}")
        print()
        
        # Demo 6: Query Unified Notifications
        print("📋 DEMO 6: Query Unified Notifications")
        print("-" * 45)
        
        # Get all notifications for the demo owner
        all_notifications = await db.unified_notifications.find(
            {"owner_id": test_owner_id}
        ).sort("created_at", -1).to_list(length=10)
        
        print(f"📊 Found {len(all_notifications)} notifications for {test_owner_id}")
        print()
        
        for i, notif_data in enumerate(all_notifications, 1):
            notif = UnifiedNotification(**notif_data)
            print(f"   {i}. {notif.title}")
            print(f"      Type: {notif.notification_type.value}")
            print(f"      Status: {notif.get_display_status()}")
            print(f"      Created: {notif.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            if notif.action_type:
                print(f"      Action: {notif.action_type.value}")
            print()
        
        # Demo 7: Statistics Summary
        print("📋 DEMO 7: Notification Statistics")
        print("-" * 45)
        
        # Count by type
        type_counts = {}
        action_status_counts = {}
        
        for notif_data in all_notifications:
            notif_type = notif_data["notification_type"]
            type_counts[notif_type] = type_counts.get(notif_type, 0) + 1
            
            if notif_data.get("action_status"):
                action_status = notif_data["action_status"]
                action_status_counts[action_status] = action_status_counts.get(action_status, 0) + 1
        
        print("📈 Notification Types:")
        for notif_type, count in type_counts.items():
            print(f"   {notif_type}: {count}")
        
        print("\n📈 Action Status Distribution:")
        for status, count in action_status_counts.items():
            print(f"   {status}: {count}")
        
        print()
        print("🎉 DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        print("✅ Unified notifications system is working correctly")
        print("✅ Actions, reports, and alerts consolidated in single collection")
        print("✅ Approval/rejection workflow functional")
        print("✅ Multiple notification types supported")
        print("✅ Database operations working properly")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


async def cleanup_demo_data():
    """Clean up demo data from database"""
    try:
        db = await get_mongodb()
        result = await db.unified_notifications.delete_many(
            {"owner_id": "demo_owner_123"}
        )
        print(f"🧹 Cleaned up {result.deleted_count} demo notifications")
    except Exception as e:
        print(f"❌ Cleanup failed: {str(e)}")


def main():
    """Run the unified notifications demo"""
    if len(sys.argv) > 1 and sys.argv[1] == "cleanup":
        print("🧹 Cleaning up demo data...")
        asyncio.run(cleanup_demo_data())
    else:
        asyncio.run(demo_unified_notifications())


if __name__ == "__main__":
    main()