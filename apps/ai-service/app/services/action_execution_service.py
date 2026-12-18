"""
Action Execution Service

Handles execution of approved AI actions including coupon creation,
email campaigns, and report generation using existing Laravel APIs.
"""

import logging
import asyncio
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from app.models.ai_actions import (
    AIAction, ActionType, ActionStatus, CouponAction, EmailAction, 
    ReportAction, ChainedAction, SavedReport, ReportData, ReportType
)
from app.models.unified_notifications import UnifiedNotification
from app.services.laravel_integration import laravel_client
from app.database.mongodb import get_mongodb
from app.config.settings_simple import settings

logger = logging.getLogger(__name__)


class ActionExecutionService:
    """
    Service for executing approved AI actions
    """
    
    def __init__(self):
        self.execution_timeout = 300  # 5 minutes max execution time
    
    async def execute_action(self, action_id: str) -> Dict[str, Any]:
        """
        Execute an approved AI action
        """
        try:
            db = await get_mongodb()
            
            # Get action
            action_data = await db.ai_actions.find_one({
                "action_id": action_id,
                "status": ActionStatus.APPROVED.value
            })
            
            if not action_data:
                return {"success": False, "error": "Action not found or not approved"}
            
            action = AIAction(**action_data)
            
            # Update status to executing
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {"$set": {"status": "executing", "executed_at": datetime.now()}}
            )
            
            result = None
            
            # Execute based on action type
            if action.action_type == ActionType.CREATE_COUPON:
                result = await self._execute_coupon_creation(action)
            
            elif action.action_type == ActionType.SEND_EMAIL:
                result = await self._execute_email_campaign(action)
            
            elif action.action_type == ActionType.GENERATE_REPORT:
                result = await self._execute_report_generation(action)
            
            elif action.action_type == ActionType.CHAINED_ACTION:
                result = await self._execute_chained_actions(action)
            
            # Update action with result
            final_status = ActionStatus.COMPLETED if result["success"] else ActionStatus.FAILED
            
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {
                    "$set": {
                        "status": final_status.value,
                        "execution_result": result,
                        "execution_error": result.get("error") if not result["success"] else None
                    }
                }
            )
            
            # Send completion notification
            await self._send_completion_notification(action, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to execute action {action_id}: {str(e)}")
            
            # Update action as failed
            try:
                await db.ai_actions.update_one(
                    {"action_id": action_id},
                    {
                        "$set": {
                            "status": ActionStatus.FAILED.value,
                            "execution_error": str(e)
                        }
                    }
                )
            except:
                pass
            
            return {"success": False, "error": str(e)}
    
    async def _execute_coupon_creation(self, action: AIAction) -> Dict[str, Any]:
        """
        Execute coupon creation action
        """
        try:
            coupon_action = action.action_data
            params = coupon_action.parameters
            
            # Generate coupon code if not provided
            coupon_code = params.code or f"AI{datetime.now().strftime('%Y%m%d%H%M')}"
            
            # Prepare Laravel API request
            coupon_data = {
                "code": coupon_code,
                "type": "percentage",  # Based on your requirement
                "value": params.discount_value,
                "minimum_amount": params.minimum_order_amount or 0,
                "usage_limit": params.usage_limit,
                "expires_at": params.expires_at.isoformat() if params.expires_at else None,
                "description": params.description or f"AI Generated {params.discount_value}% Discount",
                "is_active": True,
                "created_by_ai": True,
                "ai_action_id": action.action_id
            }
            
            # Call Laravel API to create coupon
            response = await laravel_client.create_coupon(coupon_data)
            
            if response.get("success"):
                return {
                    "success": True,
                    "coupon_id": response["data"]["id"],
                    "coupon_code": coupon_code,
                    "coupon_data": response["data"],
                    "message": f"Coupon '{coupon_code}' created successfully"
                }
            else:
                return {
                    "success": False,
                    "error": f"Laravel API error: {response.get('message', 'Unknown error')}"
                }
            
        except Exception as e:
            logger.error(f"Failed to execute coupon creation: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_email_campaign(self, action: AIAction) -> Dict[str, Any]:
        """
        Execute email campaign action
        """
        try:
            email_action = action.action_data
            targeting = email_action.targeting
            content = email_action.content
            
            # Get target customer emails
            target_emails = await self._get_target_emails(targeting)
            
            if not target_emails:
                return {"success": False, "error": "No target customers found"}
            
            # Prepare email campaign data
            campaign_data = {
                "subject": content.subject,
                "body": content.body,
                "target_emails": target_emails,
                "include_coupon": content.include_coupon,
                "coupon_code": content.coupon_code,
                "call_to_action": content.call_to_action,
                "created_by_ai": True,
                "ai_action_id": action.action_id,
                "send_immediately": email_action.send_immediately,
                "scheduled_at": email_action.scheduled_at.isoformat() if email_action.scheduled_at else None
            }
            
            # Call Laravel API to send email campaign
            response = await laravel_client.send_email_campaign(campaign_data)
            
            if response.get("success"):
                return {
                    "success": True,
                    "campaign_id": response["data"]["id"],
                    "emails_sent": len(target_emails),
                    "campaign_data": response["data"],
                    "message": f"Email campaign sent to {len(target_emails)} customers"
                }
            else:
                return {
                    "success": False,
                    "error": f"Laravel API error: {response.get('message', 'Unknown error')}"
                }
            
        except Exception as e:
            logger.error(f"Failed to execute email campaign: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_report_generation(self, action: AIAction) -> Dict[str, Any]:
        """
        Execute report generation action
        """
        try:
            report_action = action.action_data
            params = report_action.parameters
            
            # Generate report based on type
            report_data = await self._generate_report_data(params, action.owner_id)
            
            if report_data:
                # Save report to database
                saved_report = SavedReport(
                    owner_id=action.owner_id,
                    action_id=action.action_id,
                    title=report_data.title,
                    content=report_data.summary,
                    data=report_data.data,
                    report_type=params.report_type,
                    conversation_context=params.conversation_context,
                    tags=self._generate_report_tags(params.report_type, report_data)
                )
                
                # Save to database
                db = await get_mongodb()
                await db.saved_reports.insert_one(saved_report.dict())
                
                return {
                    "success": True,
                    "report_id": saved_report.report_id,
                    "report_title": report_data.title,
                    "report_summary": report_data.summary,
                    "insights_count": len(report_data.insights),
                    "recommendations_count": len(report_data.recommendations),
                    "message": f"Report '{report_data.title}' generated and saved"
                }
            else:
                return {"success": False, "error": "Failed to generate report data"}
            
        except Exception as e:
            logger.error(f"Failed to execute report generation: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_chained_actions(self, action: AIAction) -> Dict[str, Any]:
        """
        Execute chained actions in specified order
        """
        try:
            chained_action = action.action_data
            results = []
            
            for i, sub_action in enumerate(chained_action.actions):
                try:
                    # Create temporary action for execution
                    temp_action = AIAction(
                        owner_id=action.owner_id,
                        conversation_id=action.conversation_id,
                        action_type=sub_action.action_type,
                        action_data=sub_action,
                        status=ActionStatus.APPROVED
                    )
                    
                    # Execute sub-action
                    if sub_action.action_type == ActionType.CREATE_COUPON:
                        result = await self._execute_coupon_creation(temp_action)
                    elif sub_action.action_type == ActionType.SEND_EMAIL:
                        result = await self._execute_email_campaign(temp_action)
                    elif sub_action.action_type == ActionType.GENERATE_REPORT:
                        result = await self._execute_report_generation(temp_action)
                    else:
                        result = {"success": False, "error": "Unknown action type"}
                    
                    results.append({
                        "action_index": i,
                        "action_type": sub_action.action_type.value,
                        "result": result
                    })
                    
                    # Stop on failure if configured
                    if not result["success"] and chained_action.stop_on_failure:
                        break
                        
                except Exception as e:
                    logger.error(f"Failed to execute chained action {i}: {str(e)}")
                    results.append({
                        "action_index": i,
                        "action_type": sub_action.action_type.value,
                        "result": {"success": False, "error": str(e)}
                    })
                    
                    if chained_action.stop_on_failure:
                        break
            
            # Calculate overall success
            successful_actions = sum(1 for r in results if r["result"]["success"])
            total_actions = len(results)
            
            return {
                "success": successful_actions > 0,
                "total_actions": total_actions,
                "successful_actions": successful_actions,
                "failed_actions": total_actions - successful_actions,
                "results": results,
                "message": f"Executed {successful_actions}/{total_actions} actions successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to execute chained actions: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _get_target_emails(self, targeting) -> List[str]:
        """
        Get target customer emails based on targeting parameters
        """
        try:
            target_type = targeting.target_type
            
            if target_type == "specific_emails":
                return targeting.specific_emails or []
            
            # Call Laravel API to get customer segments
            segment_data = {
                "segment_type": target_type.value,
                "date_range": targeting.date_range,
                "custom_filters": targeting.custom_filters
            }
            
            response = await laravel_client.get_customer_segment(segment_data)
            
            if response.get("success"):
                return [customer["email"] for customer in response["data"]["customers"]]
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to get target emails: {str(e)}")
            return []
    
    async def _generate_report_data(self, params, owner_id: str) -> Optional[ReportData]:
        """
        Generate report data based on parameters
        """
        try:
            report_type = params.report_type
            
            # Get data from Laravel and AI databases
            laravel_data = await self._get_laravel_report_data(params)
            ai_data = await self._get_ai_report_data(params, owner_id)
            
            # Generate report based on type
            if report_type == ReportType.SALES_SUMMARY:
                return await self._generate_sales_report(laravel_data, ai_data, params)
            elif report_type == ReportType.CUSTOMER_ANALYSIS:
                return await self._generate_customer_report(laravel_data, ai_data, params)
            elif report_type == ReportType.PRODUCT_PERFORMANCE:
                return await self._generate_product_report(laravel_data, ai_data, params)
            elif report_type == ReportType.INVENTORY_STATUS:
                return await self._generate_inventory_report(laravel_data, ai_data, params)
            elif report_type == ReportType.CONVERSATION_INSIGHTS:
                return await self._generate_conversation_report(ai_data, params)
            elif report_type == ReportType.CUSTOM_QUERY:
                return await self._generate_custom_report(laravel_data, ai_data, params)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to generate report data: {str(e)}")
            return None
    
    async def _get_laravel_report_data(self, params) -> Dict[str, Any]:
        """Get report data from Laravel APIs"""
        try:
            data = {}
            
            # Get basic business data
            if params.date_range:
                start_date = params.date_range["start_date"]
                end_date = params.date_range["end_date"]
            else:
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)
            
            # Get sales data
            sales_response = await laravel_client.get_sales_analytics({
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            })
            if sales_response.get("success"):
                data["sales"] = sales_response["data"]
            
            # Get customer data
            customers_response = await laravel_client.get_customer_analytics({
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            })
            if customers_response.get("success"):
                data["customers"] = customers_response["data"]
            
            # Get product data
            products_response = await laravel_client.get_product_analytics({
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            })
            if products_response.get("success"):
                data["products"] = products_response["data"]
            
            return data
            
        except Exception as e:
            logger.error(f"Failed to get Laravel report data: {str(e)}")
            return {}
    
    async def _get_ai_report_data(self, params, owner_id: str) -> Dict[str, Any]:
        """Get report data from AI database"""
        try:
            db = await get_mongodb()
            data = {}
            
            # Get conversation data
            if params.date_range:
                start_date = params.date_range["start_date"]
                end_date = params.date_range["end_date"]
            else:
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)
            
            # Get user interactions
            interactions = await db.user_events.find({
                "timestamp": {"$gte": start_date, "$lte": end_date}
            }).to_list(length=None)
            data["interactions"] = interactions
            
            # Get AI actions history
            actions = await db.ai_actions.find({
                "owner_id": owner_id,
                "created_at": {"$gte": start_date, "$lte": end_date}
            }).to_list(length=None)
            data["ai_actions"] = actions
            
            # Get conversation analytics
            conversations = await db.conversations.find({
                "updated_at": {"$gte": start_date, "$lte": end_date}
            }).to_list(length=None)
            data["conversations"] = conversations
            
            return data
            
        except Exception as e:
            logger.error(f"Failed to get AI report data: {str(e)}")
            return {}
    
    async def _generate_sales_report(self, laravel_data: Dict, ai_data: Dict, params) -> ReportData:
        """Generate sales summary report"""
        sales_data = laravel_data.get("sales", {})
        
        # Calculate key metrics
        total_revenue = sales_data.get("total_revenue", 0)
        total_orders = sales_data.get("total_orders", 0)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        # Generate insights
        insights = [
            f"Total revenue: ${total_revenue:,.2f}",
            f"Total orders: {total_orders:,}",
            f"Average order value: ${avg_order_value:.2f}"
        ]
        
        # Generate recommendations
        recommendations = []
        if avg_order_value < 50:
            recommendations.append("Consider implementing order minimum promotions")
        if total_orders < 100:
            recommendations.append("Focus on customer acquisition strategies")
        
        return ReportData(
            title="Sales Performance Summary",
            summary=f"Sales analysis for the requested period shows {total_orders} orders generating ${total_revenue:,.2f} in revenue.",
            data=sales_data,
            insights=insights,
            recommendations=recommendations,
            data_sources=["Laravel Database"]
        )
    
    async def _generate_customer_report(self, laravel_data: Dict, ai_data: Dict, params) -> ReportData:
        """Generate customer analysis report"""
        customer_data = laravel_data.get("customers", {})
        
        total_customers = customer_data.get("total_customers", 0)
        new_customers = customer_data.get("new_customers", 0)
        returning_customers = customer_data.get("returning_customers", 0)
        
        insights = [
            f"Total customers: {total_customers:,}",
            f"New customers: {new_customers:,}",
            f"Returning customers: {returning_customers:,}"
        ]
        
        recommendations = []
        if new_customers < returning_customers:
            recommendations.append("Focus on customer retention strategies")
        else:
            recommendations.append("Strengthen acquisition channels")
        
        return ReportData(
            title="Customer Analysis Report",
            summary=f"Customer analysis shows {total_customers} total customers with {new_customers} new acquisitions.",
            data=customer_data,
            insights=insights,
            recommendations=recommendations,
            data_sources=["Laravel Database", "AI Analytics"]
        )
    
    async def _generate_product_report(self, laravel_data: Dict, ai_data: Dict, params) -> ReportData:
        """Generate product performance report"""
        product_data = laravel_data.get("products", {})
        
        return ReportData(
            title="Product Performance Report",
            summary="Product performance analysis for the requested period.",
            data=product_data,
            insights=["Product analysis completed"],
            recommendations=["Optimize underperforming products"],
            data_sources=["Laravel Database"]
        )
    
    async def _generate_inventory_report(self, laravel_data: Dict, ai_data: Dict, params) -> ReportData:
        """Generate inventory status report"""
        product_data = laravel_data.get("products", {})
        
        return ReportData(
            title="Inventory Status Report",
            summary="Current inventory status and stock levels.",
            data=product_data,
            insights=["Inventory analysis completed"],
            recommendations=["Restock low inventory items"],
            data_sources=["Laravel Database"]
        )
    
    async def _generate_conversation_report(self, ai_data: Dict, params) -> ReportData:
        """Generate conversation insights report"""
        conversations = ai_data.get("conversations", [])
        
        total_conversations = len(conversations)
        
        return ReportData(
            title="Conversation Insights Report",
            summary=f"Analysis of {total_conversations} customer conversations.",
            data={"conversations": conversations},
            insights=[f"Total conversations: {total_conversations}"],
            recommendations=["Improve response quality based on conversation patterns"],
            data_sources=["AI Database"]
        )
    
    async def _generate_custom_report(self, laravel_data: Dict, ai_data: Dict, params) -> ReportData:
        """Generate custom query report"""
        return ReportData(
            title=f"Custom Report: {params.custom_query[:50]}...",
            summary=f"Custom analysis based on query: {params.custom_query}",
            data={"laravel_data": laravel_data, "ai_data": ai_data},
            insights=["Custom analysis completed"],
            recommendations=["Review findings and take appropriate action"],
            data_sources=["Laravel Database", "AI Database"]
        )
    
    def _generate_report_tags(self, report_type: ReportType, report_data: ReportData) -> List[str]:
        """Generate tags for report categorization"""
        tags = [report_type.value]
        
        if "revenue" in report_data.summary.lower():
            tags.append("revenue")
        if "customer" in report_data.summary.lower():
            tags.append("customer")
        if "product" in report_data.summary.lower():
            tags.append("product")
        
        return tags
    
    async def _send_completion_notification(self, action: AIAction, result: Dict[str, Any]):
        """Send notification about action completion"""
        try:
            db = await get_mongodb()
            
            # Create completion notification
            notification_data = {
                "notification_id": f"completion_{action.action_id}",
                "owner_id": action.owner_id,
                "action_id": action.action_id,
                "title": f"Action Completed: {action.action_type.value}",
                "message": result.get("message", "Action executed successfully" if result["success"] else "Action failed"),
                "notification_type": "action_completion",
                "result_data": result,
                "sent_at": datetime.now()
            }
            
            await db.action_notifications.insert_one(notification_data)
            
            # Here you would also send push notification to mobile app
            
        except Exception as e:
            logger.error(f"Failed to send completion notification: {str(e)}")
    
    async def generate_detailed_preview(self, action_id: str) -> Dict[str, Any]:
        """Generate detailed preview for action before approval"""
        try:
            db = await get_mongodb()
            
            action_data = await db.ai_actions.find_one({"action_id": action_id})
            if not action_data:
                return {"error": "Action not found"}
            
            action = AIAction(**action_data)
            
            # Generate preview based on action type
            preview_data = {}
            
            if action.action_type == ActionType.CREATE_COUPON:
                coupon_params = action.action_data.parameters
                preview_data = {
                    "coupon_code": f"AI{datetime.now().strftime('%Y%m%d%H%M')}",
                    "discount_value": f"{coupon_params.discount_value}%",
                    "minimum_order": f"${coupon_params.minimum_order_amount or 0}",
                    "usage_limit": coupon_params.usage_limit,
                    "expires_at": coupon_params.expires_at.isoformat() if coupon_params.expires_at else "No expiration"
                }
            
            elif action.action_type == ActionType.SEND_EMAIL:
                email_data = action.action_data
                estimated_recipients = await self._estimate_email_recipients(email_data.targeting)
                preview_data = {
                    "subject": email_data.content.subject,
                    "body_preview": email_data.content.body[:300] + "...",
                    "estimated_recipients": estimated_recipients,
                    "target_type": email_data.targeting.target_type.value
                }
            
            elif action.action_type == ActionType.GENERATE_REPORT:
                report_params = action.action_data.parameters
                preview_data = {
                    "report_type": report_params.report_type.value,
                    "format": report_params.format_preference,
                    "estimated_time": "30-60 seconds",
                    "data_sources": ["Laravel Database", "AI Database"]
                }
            
            # Update action with preview
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {"$set": {"preview_data": preview_data, "preview_generated": True}}
            )
            
            return preview_data
            
        except Exception as e:
            logger.error(f"Failed to generate detailed preview: {str(e)}")
            return {"error": str(e)}
    
    async def _estimate_email_recipients(self, targeting) -> int:
        """Estimate email recipients for preview"""
        try:
            # This would call Laravel API for actual counts
            estimates = {
                "all_customers": 1000,
                "recent_buyers": 150,
                "cart_abandoners": 75,
                "one_time_buyers": 300,
                "frequent_buyers": 50
            }
            
            return estimates.get(targeting.target_type.value, 100)
        except:
            return 100
    
    async def execute_action_from_notification(self, notification: UnifiedNotification) -> Dict[str, Any]:
        """
        Execute action from unified notification
        """
        try:
            if not notification.action_type or not notification.action_data:
                return {"success": False, "error": "Invalid action data in notification"}
            
            # Convert action data based on type
            if notification.action_type == ActionType.CREATE_COUPON:
                result = await self._execute_coupon_from_data(notification.action_data, notification.owner_id)
            elif notification.action_type == ActionType.SEND_EMAIL:
                result = await self._execute_email_from_data(notification.action_data, notification.owner_id)
            elif notification.action_type == ActionType.GENERATE_REPORT:
                result = await self._execute_report_from_data(notification.action_data, notification.owner_id)
            else:
                return {"success": False, "error": f"Unsupported action type: {notification.action_type}"}
            
            logger.info(f"Executed action {notification.action_type} for notification {notification.notification_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to execute action from notification: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_coupon_from_data(self, action_data: Dict[str, Any], owner_id: str) -> Dict[str, Any]:
        """Execute coupon creation from notification data"""
        try:
            # Extract coupon parameters
            coupon_data = {
                "code": action_data.get("coupon_code", f"AI-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                "discount_type": action_data.get("discount_type", "percentage"),
                "discount_amount": action_data.get("discount_value", 10),
                "description": action_data.get("description", "AI-generated coupon"),
                "usage_limit": action_data.get("usage_limit", 1),
                "minimum_order_amount": action_data.get("minimum_order_amount"),
                "expires_at": action_data.get("expires_at")
            }
            
            # Call Laravel API
            response = await laravel_client.create_coupon(coupon_data)
            
            if response.get("success"):
                return {
                    "success": True,
                    "coupon_code": coupon_data["code"],
                    "discount_amount": coupon_data["discount_amount"],
                    "message": f"Coupon '{coupon_data['code']}' created successfully"
                }
            else:
                return {
                    "success": False,
                    "error": response.get("error", "Failed to create coupon")
                }
                
        except Exception as e:
            logger.error(f"Failed to execute coupon creation: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_email_from_data(self, action_data: Dict[str, Any], owner_id: str) -> Dict[str, Any]:
        """Execute email campaign from notification data"""
        try:
            # Extract email parameters
            email_data = {
                "subject": action_data.get("subject_line", "Special Offer"),
                "message": action_data.get("email_content", ""),
                "target_segment": action_data.get("target_segment", "all_customers"),
                "specific_emails": action_data.get("specific_emails", []),
                "include_coupon": action_data.get("include_coupon", False),
                "coupon_value": action_data.get("coupon_value")
            }
            
            # Call Laravel API
            response = await laravel_client.send_email_campaign(email_data)
            
            if response.get("success"):
                return {
                    "success": True,
                    "recipients_count": response.get("recipients_count", 0),
                    "email_subject": email_data["subject"],
                    "message": f"Email campaign '{email_data['subject']}' sent successfully"
                }
            else:
                return {
                    "success": False,
                    "error": response.get("error", "Failed to send email campaign")
                }
                
        except Exception as e:
            logger.error(f"Failed to execute email campaign: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _execute_report_from_data(self, action_data: Dict[str, Any], owner_id: str) -> Dict[str, Any]:
        """Execute report generation from notification data"""
        try:
            # Extract report parameters
            report_type = action_data.get("report_type", "sales_summary")
            date_range_days = action_data.get("date_range_days", 30)
            
            # Generate simple report data
            report_data = {
                "title": f"Business Report - {report_type.title()}",
                "summary": f"Generated {report_type} report for the last {date_range_days} days",
                "data": {
                    "report_type": report_type,
                    "date_range": f"Last {date_range_days} days",
                    "generated_at": datetime.now().isoformat(),
                    "owner_id": owner_id
                },
                "insights": [
                    "Report generated successfully",
                    f"Data covers {date_range_days} day period"
                ],
                "recommendations": [
                    "Review key metrics regularly",
                    "Consider trends for future planning"
                ]
            }
            
            # Save report
            db = await get_mongodb()
            saved_report = {
                "report_id": f"report_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "owner_id": owner_id,
                "title": report_data["title"],
                "content": report_data["summary"],
                "data": report_data["data"],
                "report_type": report_type,
                "created_at": datetime.now()
            }
            
            await db.saved_reports.insert_one(saved_report)
            
            return {
                "success": True,
                "report_id": saved_report["report_id"],
                "report_title": report_data["title"],
                "message": f"Report '{report_data['title']}' generated successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to execute report generation: {str(e)}")
            return {"success": False, "error": str(e)}


# Global instance
action_execution_service = ActionExecutionService()