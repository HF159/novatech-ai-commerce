#!/usr/bin/env python3
"""
Test Script for Unified Notifications and Action Approval System

This script tests the consolidated notification/action system to ensure
action approval and rejection workflows are working correctly.
"""

import asyncio
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_owner_123"

class UnifiedNotificationTester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
    
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
    
    def test_api_health(self) -> bool:
        """Test if the API is responsive"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            self.log_test("API Health Check", success, details)
            return success
        except Exception as e:
            self.log_test("API Health Check", False, str(e))
            return False
    
    def test_create_action_notification(self) -> Dict[str, Any]:
        """Test creating a unified action notification"""
        try:
            # Create a coupon action notification
            notification_data = {
                "title": "Test Coupon Creation",
                "message": "AI suggests creating a 20% discount coupon for testing",
                "notification_type": "action_required",
                "priority": "high",
                "action_type": "create_coupon",
                "action_data": {
                    "discount_value": 20,
                    "discount_type": "percentage",
                    "description": "Test coupon from automated testing",
                    "usage_limit": 1,
                    "expires_days": 7
                },
                "requires_approval": True,
                "expires_after_hours": 1,
                "ai_reasoning": "Testing the unified notification system"
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/unified-notifications/",
                json=notification_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                notification_id = result.get("notification_id")
                success = bool(notification_id)
                details = f"Created notification: {notification_id}" if success else "No notification ID returned"
                self.log_test("Create Action Notification", success, details)
                return result if success else {}
            else:
                self.log_test("Create Action Notification", False, f"HTTP {response.status_code}: {response.text}")
                return {}
                
        except Exception as e:
            self.log_test("Create Action Notification", False, str(e))
            return {}
    
    def test_get_notifications_list(self) -> Dict[str, Any]:
        """Test retrieving notifications list"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/unified-notifications/",
                params={"limit": 10, "include_read": True}
            )
            
            if response.status_code == 200:
                result = response.json()
                notifications = result.get("notifications", [])
                pending_count = result.get("pending_actions_count", 0)
                
                success = isinstance(notifications, list)
                details = f"Found {len(notifications)} notifications, {pending_count} pending actions"
                self.log_test("Get Notifications List", success, details)
                return result
            else:
                self.log_test("Get Notifications List", False, f"HTTP {response.status_code}: {response.text}")
                return {}
                
        except Exception as e:
            self.log_test("Get Notifications List", False, str(e))
            return {}
    
    def test_notification_approval(self, notification_id: str) -> bool:
        """Test approving an action notification"""
        try:
            approval_data = {
                "approved": True
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/unified-notifications/{notification_id}/approve",
                json=approval_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                success = result.get("message", "").lower().find("approved") != -1
                execution_result = result.get("execution_result", {})
                details = f"Approval result: {result.get('message')}. Execution: {execution_result.get('success', False)}"
                self.log_test("Approve Action Notification", success, details)
                return success
            else:
                self.log_test("Approve Action Notification", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Approve Action Notification", False, str(e))
            return False
    
    def test_notification_rejection(self, notification_id: str) -> bool:
        """Test rejecting an action notification"""
        try:
            rejection_data = {
                "approved": False,
                "rejection_reason": "Testing rejection workflow"
            }
            
            response = self.session.post(
                f"{self.base_url}/api/v1/unified-notifications/{notification_id}/approve",
                json=rejection_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                success = result.get("message", "").lower().find("rejected") != -1
                details = f"Rejection result: {result.get('message')}"
                self.log_test("Reject Action Notification", success, details)
                return success
            else:
                self.log_test("Reject Action Notification", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Reject Action Notification", False, str(e))
            return False
    
    def test_notification_details(self, notification_id: str) -> Dict[str, Any]:
        """Test getting notification details"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/unified-notifications/{notification_id}"
            )
            
            if response.status_code == 200:
                result = response.json()
                has_approval_buttons = bool(result.get("approval_buttons"))
                can_approve = result.get("can_approve", False)
                can_reject = result.get("can_reject", False)
                
                success = has_approval_buttons or can_approve or can_reject
                details = f"Approval buttons: {has_approval_buttons}, Can approve: {can_approve}, Can reject: {can_reject}"
                self.log_test("Get Notification Details", success, details)
                return result
            else:
                self.log_test("Get Notification Details", False, f"HTTP {response.status_code}: {response.text}")
                return {}
                
        except Exception as e:
            self.log_test("Get Notification Details", False, str(e))
            return {}
    
    def test_notification_stats(self) -> bool:
        """Test getting notification statistics"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/unified-notifications/stats/dashboard"
            )
            
            if response.status_code == 200:
                result = response.json()
                total_notifications = result.get("total_notifications", 0)
                pending_actions = result.get("pending_actions_count", 0)
                
                success = isinstance(total_notifications, int)
                details = f"Total: {total_notifications}, Pending: {pending_actions}"
                self.log_test("Get Notification Stats", success, details)
                return success
            else:
                self.log_test("Get Notification Stats", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Get Notification Stats", False, str(e))
            return False
    
    def run_full_test_suite(self):
        """Run complete test suite for unified notifications"""
        print("🧪 UNIFIED NOTIFICATIONS TEST SUITE")
        print("=" * 50)
        
        # Test 1: API Health
        if not self.test_api_health():
            print("❌ API is not responding. Stopping tests.")
            return
        
        # Test 2: Get initial notifications list
        initial_list = self.test_get_notifications_list()
        
        # Test 3: Create action notification requiring approval
        created_notification = self.test_create_action_notification()
        if not created_notification:
            print("❌ Cannot create notification. Stopping approval tests.")
            return
        
        notification_id = created_notification.get("notification", {}).get("notification_id")
        if not notification_id:
            print("❌ No notification ID found. Stopping approval tests.")
            return
        
        # Test 4: Get notification details with approval buttons
        details = self.test_notification_details(notification_id)
        
        # Test 5: Test approval workflow
        self.test_notification_approval(notification_id)
        
        # Test 6: Create another notification for rejection test
        second_notification = self.test_create_action_notification()
        if second_notification:
            second_id = second_notification.get("notification", {}).get("notification_id")
            if second_id:
                # Test 7: Test rejection workflow
                self.test_notification_rejection(second_id)
        
        # Test 8: Get updated notifications list
        updated_list = self.test_get_notifications_list()
        
        # Test 9: Get notification statistics
        self.test_notification_stats()
        
        # Summary
        print("\n📊 TEST SUMMARY")
        print("=" * 50)
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        print(f"Tests passed: {passed}/{total}")
        print(f"Success rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("🎉 All tests passed! Unified notification system is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the details above.")
            failed_tests = [result["test"] for result in self.test_results if not result["success"]]
            print(f"Failed tests: {', '.join(failed_tests)}")


def main():
    """Run the unified notifications test suite"""
    print("🚀 Starting Unified Notifications Test Suite")
    print(f"Testing against: {BASE_URL}")
    print()
    
    tester = UnifiedNotificationTester()
    tester.run_full_test_suite()
    
    # Save detailed results
    with open("test_results.json", "w") as f:
        json.dump({
            "test_run": datetime.now().isoformat(),
            "base_url": BASE_URL,
            "results": tester.test_results
        }, f, indent=2)
    
    print(f"\n📁 Detailed results saved to: test_results.json")


if __name__ == "__main__":
    main()