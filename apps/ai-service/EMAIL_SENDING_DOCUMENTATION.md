# Email Sending API Documentation

## Overview
The AI assistant can send emails through the Laravel backend using the admin marketing system. This functionality is integrated into the AI's business tools for sending coupon emails and marketing communications.

## API Endpoint

### Laravel Backend Endpoint
```
POST /api/admin/emails
```

**Base URL:** `http://localhost:8000` (Laravel backend)

**Authentication:** Bearer token (admin privileges required)

## Input Format

### Required Headers
```http
Authorization: Bearer {admin_token}
Content-Type: application/json
```

### Request Body Structure
```json
{
  "to": "string (required)",       // Recipient email address
  "subject": "string (required)",  // Email subject line
  "content": "string (required)",  // Email content/body
  "type": "string (optional)"     // Email type (default: "marketing")
}
```

### Field Validation
- **`to`**: Must be a valid email address
- **`subject`**: Required string, max 255 characters
- **`content`**: Required string, max 10,000 characters
- **`type`**: Optional string, max 100 characters

### Example Request
```json
{
  "to": "user@example.com",
  "subject": "Special offer for your cart items!",
  "content": "Dear John,\n\nWe noticed you have some great items in your cart!\n\nHere's a special 10% discount just for you:\n\n**Coupon Code: CART123456**\n\nThis offer expires soon, so don't miss out!\n\nHappy shopping!\nYour Store Team",
  "type": "coupon_marketing"
}
```

## Output Format

### Success Response (HTTP 200)
```json
{
  "success": true,
  "message": "Email sent successfully",
  "data": {
    "email_id": 456,
    "to": "user@example.com",
    "subject": "Special offer for your cart items!",
    "sent_at": "2025-07-16T18:00:00.000Z"
  }
}
```

### Error Response (HTTP 400)
```json
{
  "success": false,
  "error": "Validation error",
  "errors": {
    "to": ["The to field is required."],
    "subject": ["The subject field is required."]
  }
}
```

### Error Response (HTTP 500)
```json
{
  "success": false,
  "error": "Failed to send email",
  "details": "SMTP connection failed"
}
```

## AI Integration

### 1. FastAPI Integration Path
```
AI Assistant → FastAPI Business Service → Laravel Integration → Laravel Backend → Email Service
```

### 2. AI Function: `send_coupon_emails`

**Function Definition:**
```python
{
    "name": "send_coupon_emails",
    "description": "Send personalized coupon emails to users with their cart/wishlist details",
    "parameters": {
        "type": "object",
        "properties": {
            "email_data": {
                "type": "array",
                "description": "Array of user email data with coupons",
                "items": {
                    "type": "object",
                    "properties": {
                        "email": {"type": "string", "description": "User email address"},
                        "coupon_code": {"type": "string", "description": "Unique coupon code for user"},
                        "name": {"type": "string", "description": "User name"},
                        "cart_items": {
                            "type": "array", 
                            "description": "User's cart items",
                            "items": {"type": "object"}
                        },
                        "wishlist_items": {
                            "type": "array", 
                            "description": "User's wishlist items",
                            "items": {"type": "object"}
                        },
                        "discount_percent": {"type": "number", "description": "Coupon discount percentage"}
                    }
                }
            },
            "subject_template": {"type": "string", "description": "Email subject template", "default": "Special offer for your cart items!"},
            "custom_message": {"type": "string", "description": "Custom message to include in email"}
        },
        "required": ["email_data"]
    }
}
```

**AI Function Input Example:**
```json
{
  "email_data": [
    {
      "email": "hf159hf@gmail.com",
      "coupon_code": "CART123456",
      "name": "John Doe",
      "cart_items": [
        {
          "name": "Laptop",
          "price": 999.99,
          "quantity": 1
        }
      ],
      "wishlist_items": [
        {
          "name": "Wireless Mouse",
          "price": 29.99
        }
      ],
      "discount_percent": 20
    }
  ],
  "subject_template": "Special 20% discount for your cart items!",
  "custom_message": "This is a limited-time offer just for you!"
}
```

**AI Function Output:**
```json
{
  "success": true,
  "sent_emails": [
    {
      "email": "hf159hf@gmail.com",
      "coupon_code": "CART123456",
      "sent": true,
      "error": null
    }
  ],
  "total_requested": 1,
  "successfully_sent": 1,
  "failed_count": 0
}
```

### 3. FastAPI Laravel Integration

**FastAPI Service Call:**
```python
email_result = await laravel_client.send_admin_email({
    "to": "user@example.com",
    "subject": "Special offer for your cart items!",
    "content": email_content,
    "type": "coupon_marketing"
}, admin_token=admin_token)
```

**Laravel Integration Response:**
```python
{
    "success": True,
    "message": "Email sent successfully",
    "data": {
        "email_id": 456,
        "to": "user@example.com",
        "subject": "Special offer for your cart items!",
        "sent_at": "2025-07-16T18:00:00.000Z"
    }
}
```

## Email Content Generation

### Personalized Email Template
The AI automatically generates personalized email content based on user data:

```python
def _generate_coupon_email_content(self, user_data: dict, custom_message: str = None) -> str:
    name = user_data.get("name", "Valued Customer")
    coupon_code = user_data.get("coupon_code")
    discount_percent = user_data.get("discount_percent", 10)
    cart_items = user_data.get("cart_items", [])
    wishlist_items = user_data.get("wishlist_items", [])
    
    content = f"""
    Dear {name},
    
    We noticed you have some great items in your cart and wishlist! 
    
    Here's a special {discount_percent}% discount just for you:
    
    **Coupon Code: {coupon_code}**
    """
    
    if cart_items:
        content += "\n**Items in your cart:**\n"
        for item in cart_items[:3]:  # Show top 3 items
            content += f"• {item.get('name', 'Product')} - ${item.get('price', '0.00')}\n"
    
    if wishlist_items:
        content += "\n**Items in your wishlist:**\n"
        for item in wishlist_items[:3]:  # Show top 3 items
            content += f"• {item.get('name', 'Product')} - ${item.get('price', '0.00')}\n"
    
    if custom_message:
        content += f"\n{custom_message}\n"
    
    content += """
    
    This offer expires soon, so don't miss out!
    
    Happy shopping!
    Your Store Team
    """
    
    return content
```

## Usage Examples

### 1. AI Assistant Command
```
User: "Send a coupon email with 20% discount to hf159hf@gmail.com"
AI: "I'll create a personalized coupon and send it via email."
```

### 2. Direct API Call (cURL)
```bash
curl -X POST "http://localhost:8000/api/admin/emails" \
  -H "Authorization: Bearer {admin_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "user@example.com",
    "subject": "Special offer for your cart items!",
    "content": "Dear John,\n\nHere is your 20% discount coupon: CART123456\n\nBest regards,\nYour Store Team",
    "type": "coupon_marketing"
  }'
```

### 3. FastAPI Integration Test
```python
import httpx

async def test_email_sending():
    headers = {
        "Authorization": "Bearer {admin_token}",
        "Content-Type": "application/json"
    }
    
    data = {
        "to": "test@example.com",
        "subject": "Test Email",
        "content": "This is a test email from the AI system.",
        "type": "test"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/admin/emails",
            headers=headers,
            json=data
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
```

## Email Service Configuration

### Laravel Email Configuration
The Laravel backend uses the configured mail service (SMTP, Mailgun, etc.) defined in:
- `.env` file mail configuration
- `config/mail.php` settings

### Required Environment Variables
```env
MAIL_MAILER=smtp
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_ENCRYPTION=tls
MAIL_FROM_ADDRESS=your-email@gmail.com
MAIL_FROM_NAME="Your Store Name"
```

## Error Handling

### Common Error Scenarios

1. **Authentication Error (401)**
   - Invalid or missing admin token
   - Token expired

2. **Validation Error (400)**
   - Invalid email format
   - Missing required fields
   - Content too long

3. **Email Service Error (500)**
   - SMTP connection failed
   - Invalid email configuration
   - Mail service unavailable

### Error Response Format
```json
{
  "success": false,
  "error": "Error type description",
  "details": "Additional error details",
  "status_code": 500
}
```

## Security Considerations

1. **Admin Authentication**: Only admin tokens can send emails
2. **Email Validation**: All email addresses are validated
3. **Content Filtering**: Email content is sanitized
4. **Rate Limiting**: Consider implementing rate limiting for email sending
5. **Spam Prevention**: Monitor email sending patterns

## Testing

### Test Email Sending
```bash
# Test with valid admin token
curl -X POST "http://localhost:8000/api/admin/emails" \
  -H "Authorization: Bearer 28|LbllJ4DGPasZnwq9MfhI6zAaTllkJBx15eGxrbfQdd51d5fc" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "test@example.com",
    "subject": "Test Email",
    "content": "This is a test email from the AI system.",
    "type": "test"
  }'
```

### Expected Success Response
```json
{
  "success": true,
  "message": "Email sent successfully",
  "data": {
    "email_id": 789,
    "to": "test@example.com",
    "subject": "Test Email",
    "sent_at": "2025-07-16T20:30:00.000Z"
  }
}
```

## Summary

The email sending functionality provides:
- **Automated email generation** with personalized content
- **Integration with AI assistant** for natural language commands
- **Laravel backend integration** for reliable email delivery
- **Comprehensive error handling** and validation
- **Admin-level security** with token authentication

The system can handle various email types including coupon marketing, customer notifications, and business communications through the AI assistant's natural language interface.