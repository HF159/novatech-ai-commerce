# Email System & Coupon Management - Complete API Documentation

## Overview
This documentation covers the complete email system and coupon management functionality for the Laravel e-commerce backend. The system provides AI-powered email capabilities with dynamic coupon creation for customer service, marketing campaigns, and business communications.

---

## 📧 Email System Architecture

### Available Email Templates
1. **`CustomBusinessEmail`** - Clean, professional emails for any recipient
2. **`CustomAdminEmail`** - Feature-rich emails for users with coupon integration
3. **`PasswordResetNotification`** - System password reset emails
4. **`OrderConfirmation`** - Order confirmation emails

### Email Storage Locations
- **Mailable Classes**: `/app/Mail/`
- **Email Templates**: `/resources/views/emails/`
- **Controller**: `/app/Http/Controllers/Api/Admin/AdminEmailController.php`

---

## 🎯 Email Endpoints

### 1. Fully Custom Email (Any Recipient)
**Perfect for: Business communications, customer service, partnerships**

#### Endpoint
```
POST /api/admin/send-custom-email
```

#### Headers
```
Authorization: Bearer {admin_token}
Content-Type: application/json
```

#### Request Body
```json
{
  "to_email": "string (required) - Recipient email address",
  "to_name": "string (optional) - Recipient name",
  "subject": "string (required) - Email subject (max 255 chars)",
  "message": "string (required) - Email content (max 10,000 chars)",
  "from_name": "string (optional) - Sender name"
}
```

#### Field Details
- **`to_email`**: Any valid email address (not restricted to existing users)
- **`to_name`**: Display name for recipient (defaults to "Valued Customer")
- **`subject`**: Email subject line (fully customizable)
- **`message`**: Email body content (supports line breaks with \n)
- **`from_name`**: Sender display name (defaults to app name)

#### Example Request
```json
{
  "to_email": "partner@techcompany.com",
  "to_name": "Sarah Johnson",
  "subject": "Partnership Opportunity - AI-Powered E-commerce Platform",
  "message": "Dear Sarah,\n\nI hope this email finds you well. I'm reaching out regarding a potential partnership opportunity between our companies.\n\nOur AI-powered e-commerce platform has been experiencing significant growth, with over 10,000 active customers and $2M in monthly revenue. We believe there could be valuable synergies with your logistics solutions.\n\nSpecifically, I'd like to discuss:\n- Integration opportunities for your shipping API\n- Potential revenue sharing models\n- Co-marketing initiatives\n\nWould you be available for a 30-minute call next week to explore this further?\n\nBest regards,\nJohn Smith\nBusiness Development Director",
  "from_name": "John Smith - Business Development"
}
```

#### Example Response
```json
{
  "message": "Email sent successfully to partner@techcompany.com",
  "recipient": "partner@techcompany.com",
  "subject": "Partnership Opportunity - AI-Powered E-commerce Platform"
}
```

#### Generated Email Output
```
Subject: Partnership Opportunity - AI-Powered E-commerce Platform
From: John Smith - Business Development

Dear Sarah,

I hope this email finds you well. I'm reaching out regarding a potential partnership opportunity between our companies.

Our AI-powered e-commerce platform has been experiencing significant growth, with over 10,000 active customers and $2M in monthly revenue. We believe there could be valuable synergies with your logistics solutions.

Specifically, I'd like to discuss:
- Integration opportunities for your shipping API
- Potential revenue sharing models
- Co-marketing initiatives

Would you be available for a 30-minute call next week to explore this further?

Best regards,
John Smith
Business Development Director

---
Sent from Laravel E-commerce
© 2024 Laravel E-commerce
```

---

### 2. Email to Existing User (With Optional Coupon)
**Perfect for: Customer service, personalized support, individual offers**

#### Endpoint
```
POST /api/admin/send-email-to-user
```

#### Request Body
```json
{
  "user_id": "integer (optional) - Target user ID",
  "user_email": "string (optional) - Alternative to user_id",
  "subject": "string (required) - Email subject (max 255 chars)",
  "message": "string (required) - Email content (max 10,000 chars)",
  "include_coupon": "boolean (optional) - Include personalized coupon",
  "coupon_discount": "number (optional) - Discount amount if creating coupon",
  "coupon_type": "string (optional) - 'percentage' or 'fixed'"
}
```

#### Example Request
```json
{
  "user_email": "john.doe@gmail.com",
  "subject": "Thank you for your inquiry about gaming laptops!",
  "message": "Hi John!\n\nThank you for reaching out about our gaming laptop selection. I understand you're looking for a high-performance laptop under $1,500 for gaming and streaming.\n\nBased on your requirements, I'd highly recommend our MSI Gaming GF63 Thin, which is currently $1,299 and offers:\n- Intel Core i7 processor\n- NVIDIA GTX 1650 graphics\n- 16GB RAM\n- 512GB SSD\n\nAs a thank you for your interest, I've created a special 10% discount just for you that's valid for the next 48 hours.\n\nFeel free to reach out if you have any other questions!\n\nBest regards,\nSarah - Customer Support Team",
  "include_coupon": true,
  "coupon_discount": 10,
  "coupon_type": "percentage"
}
```

#### Example Response
```json
{
  "message": "Email sent successfully to john.doe@gmail.com",
  "coupon_created": {
    "id": 15,
    "code": "AB7K9M2X",
    "discount_type": "percentage",
    "discount_amount": 10.00,
    "usage_limit": 1,
    "expires_at": "2024-07-17 14:30:00",
    "description": "Personalized coupon for John Doe",
    "is_active": true,
    "used_count": 0
  }
}
```

#### Generated Email Output
```
Subject: Thank you for your inquiry about gaming laptops!
To: john.doe@gmail.com

Hello John!

Thank you for reaching out about our gaming laptop selection. I understand you're looking for a high-performance laptop under $1,500 for gaming and streaming.

Based on your requirements, I'd highly recommend our MSI Gaming GF63 Thin, which is currently $1,299 and offers:
- Intel Core i7 processor
- NVIDIA GTX 1650 graphics
- 16GB RAM
- 512GB SSD

As a thank you for your interest, I've created a special 10% discount just for you that's valid for the next 48 hours.

Feel free to reach out if you have any other questions!

Best regards,
Sarah - Customer Support Team

[COUPON SECTION - Styled with gradient background]
🎉 Special Offer Just For You!
AB7K9M2X
10% OFF
Valid until: Jul 17, 2024
Limited to 1 use
Personalized coupon for John Doe

Important: This email was sent by an administrator. If you did not expect this email or believe it was sent in error, please contact our support team immediately.

---
This email was sent from Laravel E-commerce
© 2024 Laravel E-commerce. All rights reserved.
```

---

### 3. Mass Email with Dynamic Coupon Creation
**Perfect for: Marketing campaigns, announcements, promotional offers**

#### Endpoint
```
POST /api/admin/send-email
```

#### Request Body
```json
{
  "subject": "string (required) - Email subject",
  "message": "string (required) - Email content",
  "recipients": "array (optional) - Array of user IDs",
  "send_to_all": "boolean (optional) - Send to all users",
  "coupon_id": "integer (optional) - Use existing coupon",
  "create_coupon": {
    "code": "string (optional) - Custom coupon code",
    "discount_type": "string (required) - 'percentage' or 'fixed'",
    "discount_amount": "number (required) - Discount amount",
    "usage_limit": "integer (optional) - Usage limit (default: 1)",
    "expires_in_hours": "integer (optional) - Hours until expiration (default: 24)",
    "description": "string (optional) - Coupon description"
  }
}
```

#### Example Request
```json
{
  "subject": "🎮 Gaming Week Special - 48 Hours Only!",
  "message": "Attention Gaming Enthusiasts!\n\nOur AI has analyzed your purchase history and identified you as a gaming enthusiast. We're excited to offer you an exclusive 25% discount on ALL gaming products during our Gaming Week celebration!\n\nThis incredible offer includes:\n- Gaming laptops and desktops\n- Gaming keyboards and mice\n- Gaming headsets and accessories\n- Gaming monitors and chairs\n\nDon't miss out - this offer expires in just 48 hours!\n\nHappy Gaming!\nThe Gaming Team",
  "recipients": [1, 5, 12, 23, 45, 67, 89],
  "create_coupon": {
    "code": "GAMING25",
    "discount_type": "percentage",
    "discount_amount": 25,
    "usage_limit": 1,
    "expires_in_hours": 48,
    "description": "Gaming Week 25% discount - AI targeted promotion"
  }
}
```

#### Example Response
```json
{
  "message": "Email sent successfully to 7 users",
  "sent_count": 7,
  "failed_count": 0,
  "failed_emails": [],
  "coupon_created": {
    "id": 16,
    "code": "GAMING25",
    "discount_type": "percentage",
    "discount_amount": 25.00,
    "usage_limit": 1,
    "expires_at": "2024-07-17 14:30:00",
    "description": "Gaming Week 25% discount - AI targeted promotion",
    "is_active": true,
    "used_count": 0
  }
}
```

---

## 🎟️ Coupon Management System

### Coupon Database Schema
```sql
CREATE TABLE coupons (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(50) UNIQUE NOT NULL,
    discount_type ENUM('percentage', 'fixed') DEFAULT 'percentage',
    discount_amount DECIMAL(10,2) NOT NULL,
    usage_limit INT NULL,
    used_count INT DEFAULT 0,
    expires_at DATETIME NULL,
    is_active BOOLEAN DEFAULT TRUE,
    description TEXT NULL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

### Coupon Model Methods
```php
// Check if coupon is valid
$coupon->isValid()

// Check if coupon is expired
$coupon->isExpired()

// Increment usage count
$coupon->incrementUsage()

// Get related orders
$coupon->orders()
```

---

## 🏪 Coupon Endpoints

### 1. Create Custom Coupon
**Perfect for: Creating specific coupons with full control**

#### Endpoint
```
POST /api/admin/coupons/create
```

#### Request Body
```json
{
  "code": "string (optional) - Custom coupon code",
  "discount_type": "string (required) - 'percentage' or 'fixed'",
  "discount_amount": "number (required) - Discount amount",
  "usage_limit": "integer (optional) - Number of uses",
  "expires_at": "datetime (optional) - Expiration date",
  "description": "string (optional) - Coupon description"
}
```

#### Example Request
```json
{
  "code": "NEWCUSTOMER20",
  "discount_type": "percentage",
  "discount_amount": 20,
  "usage_limit": 100,
  "expires_at": "2024-12-31 23:59:59",
  "description": "New customer welcome discount - 20% off first purchase"
}
```

#### Example Response
```json
{
  "message": "Coupon created successfully",
  "coupon": {
    "id": 17,
    "code": "NEWCUSTOMER20",
    "discount_type": "percentage",
    "discount_amount": 20.00,
    "usage_limit": 100,
    "used_count": 0,
    "expires_at": "2024-12-31 23:59:59",
    "is_active": true,
    "description": "New customer welcome discount - 20% off first purchase",
    "created_at": "2024-07-15 14:30:00",
    "updated_at": "2024-07-15 14:30:00"
  }
}
```

---

### 2. Quick Create Coupon
**Perfect for: AI-generated single-use coupons**

#### Endpoint
```
POST /api/admin/coupons/quick-create
```

#### Request Body
```json
{
  "discount_amount": "number (required) - Discount amount",
  "discount_type": "string (optional) - 'percentage' or 'fixed' (default: percentage)",
  "expires_in_hours": "integer (optional) - Hours until expiration (default: 24)",
  "description": "string (optional) - Coupon description"
}
```

#### Example Request
```json
{
  "discount_amount": 15,
  "discount_type": "percentage",
  "expires_in_hours": 72,
  "description": "AI-generated customer service discount"
}
```

#### Example Response
```json
{
  "message": "Quick coupon created successfully",
  "coupon": {
    "id": 18,
    "code": "X9K2M7P4",
    "discount_type": "percentage",
    "discount_amount": 15.00,
    "usage_limit": 1,
    "used_count": 0,
    "expires_at": "2024-07-18 14:30:00",
    "is_active": true,
    "description": "AI-generated customer service discount",
    "created_at": "2024-07-15 14:30:00",
    "updated_at": "2024-07-15 14:30:00"
  }
}
```

---

### 3. Get All Coupons
**Perfect for: Viewing and managing existing coupons**

#### Endpoint
```
GET /api/admin/coupons
```

#### Query Parameters
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 15)
- `status`: Filter by status ('active', 'expired', 'used_up')

#### Example Request
```
GET /api/admin/coupons?status=active&per_page=10
```

#### Example Response
```json
{
  "coupons": {
    "data": [
      {
        "id": 17,
        "code": "NEWCUSTOMER20",
        "discount_type": "percentage",
        "discount_amount": 20.00,
        "usage_limit": 100,
        "used_count": 15,
        "expires_at": "2024-12-31 23:59:59",
        "is_active": true,
        "description": "New customer welcome discount",
        "created_at": "2024-07-15 14:30:00"
      }
    ],
    "current_page": 1,
    "per_page": 10,
    "total": 25,
    "last_page": 3
  }
}
```

---

### 4. Delete Coupon
**Perfect for: Removing invalid or expired coupons**

#### Endpoint
```
DELETE /api/admin/coupons/{id}
```

#### Example Request
```
DELETE /api/admin/coupons/17
```

#### Example Response
```json
{
  "message": "Coupon deleted successfully"
}
```

---

## 🔍 Utility Endpoints

### Get Users for Email Selection
**Perfect for: Getting user list for targeted campaigns**

#### Endpoint
```
GET /api/admin/users/for-email
```

#### Query Parameters
- `search`: Search by name or email
- `limit`: Number of users to return (default: 50)

#### Example Request
```
GET /api/admin/users/for-email?search=john&limit=20
```

#### Example Response
```json
{
  "users": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john.doe@gmail.com",
      "created_at": "2024-07-01 10:00:00"
    },
    {
      "id": 5,
      "name": "John Smith",
      "email": "john.smith@yahoo.com",
      "created_at": "2024-07-02 11:30:00"
    }
  ],
  "total_users": 150
}
```

---

## 🤖 AI Integration Examples

### Scenario 1: Customer Service Response
**Context**: Customer asks about laptop recommendations via chat

```json
{
  "endpoint": "POST /api/admin/send-email-to-user",
  "payload": {
    "user_email": "customer@example.com",
    "subject": "Gaming Laptop Recommendations - As Requested",
    "message": "Hi there!\n\nThank you for your interest in our gaming laptops. Based on our conversation, here are my top recommendations for your $1,200 budget:\n\n1. **MSI GF63 Thin** - $1,199\n   - Intel i7-11800H\n   - RTX 3050 Ti 4GB\n   - 16GB RAM, 512GB SSD\n   - Perfect for AAA gaming\n\n2. **ASUS TUF Gaming F15** - $1,149\n   - Intel i5-11400H\n   - RTX 3050 4GB\n   - 16GB RAM, 512GB SSD\n   - Great build quality\n\nI've also included a 10% discount code as a thank you for your interest. It's valid for 48 hours!\n\nFeel free to ask if you need any clarification!\n\nBest regards,\nAI Assistant",
    "include_coupon": true,
    "coupon_discount": 10,
    "coupon_type": "percentage"
  }
}
```

### Scenario 2: Business Partnership Outreach
**Context**: AI identifies potential business partner

```json
{
  "endpoint": "POST /api/admin/send-custom-email",
  "payload": {
    "to_email": "partnerships@logistics-company.com",
    "to_name": "Partnership Team",
    "subject": "Strategic Partnership Opportunity - E-commerce & Logistics",
    "message": "Dear Partnership Team,\n\nI hope this email finds you well. I'm reaching out from our AI-powered e-commerce platform to explore potential collaboration opportunities.\n\nOur platform currently serves 15,000+ customers monthly with $3M+ in transaction volume. We've identified your logistics solutions as a perfect fit for our expansion plans.\n\nKey partnership opportunities:\n• Integration of your shipping API with our platform\n• Preferred shipping rates for our merchants\n• Co-branded logistics solutions\n• Joint marketing initiatives\n\nOur AI analysis shows 40% of our customers would benefit from your expedited shipping options.\n\nWould you be interested in a brief call to discuss this opportunity further?\n\nBest regards,\nBusiness Development Team\nAI E-commerce Platform",
    "from_name": "AI E-commerce Platform - Business Development"
  }
}
```

### Scenario 3: Targeted Marketing Campaign
**Context**: AI identifies gaming enthusiasts for promotion

```json
{
  "endpoint": "POST /api/admin/send-email",
  "payload": {
    "subject": "🎮 AI-Curated Gaming Deals - Just for You!",
    "message": "Hello Gaming Enthusiast!\n\nOur AI has analyzed your browsing and purchase history and identified you as a passionate gamer. We've curated special deals just for you!\n\n🎯 **AI-Selected Deals:**\n• Gaming Keyboards: Up to 30% off\n• Gaming Mice: Up to 25% off  \n• Gaming Headsets: Up to 35% off\n• Gaming Monitors: Up to 20% off\n\nPlus, we're including an exclusive 20% discount code that works on ALL gaming products!\n\nThis AI-curated offer expires in 48 hours - don't miss out!\n\n🎮 Happy Gaming!\nThe AI Team",
    "recipients": [1, 5, 12, 23, 45, 67, 89, 101, 134, 156],
    "create_coupon": {
      "code": "AIGAMING20",
      "discount_type": "percentage",
      "discount_amount": 20,
      "usage_limit": 1,
      "expires_in_hours": 48,
      "description": "AI-curated gaming promotion for identified gaming enthusiasts"
    }
  }
}
```

---

## 🛡️ Security & Validation

### Authentication
- All endpoints require admin authentication via Laravel Sanctum
- Token must be included in Authorization header: `Bearer {token}`

### Validation Rules
- **Email addresses**: Must be valid format, no length restrictions
- **Coupon codes**: Max 50 characters, must be unique
- **Discount amounts**: Must be positive numbers
- **Percentage discounts**: Cannot exceed 100%
- **Message content**: Max 10,000 characters
- **Subject lines**: Max 255 characters

### Error Responses
```json
{
  "message": "Validation error",
  "errors": {
    "to_email": ["The to email field is required."],
    "discount_amount": ["The discount amount must be a number."]
  }
}
```

---

## 📊 Complete Endpoint Summary

### Email Endpoints
1. **`POST /api/admin/send-custom-email`** - Send to any email address
2. **`POST /api/admin/send-email-to-user`** - Send to existing user with coupon
3. **`POST /api/admin/send-email`** - Mass email with dynamic coupon
4. **`GET /api/admin/users/for-email`** - Get users for targeting

### Coupon Endpoints
1. **`POST /api/admin/coupons/create`** - Create custom coupon
2. **`POST /api/admin/coupons/quick-create`** - Quick single-use coupon
3. **`GET /api/admin/coupons`** - List all coupons
4. **`DELETE /api/admin/coupons/{id}`** - Delete coupon

### Base URL
```
http://localhost:8000/api/admin
```

### Required Headers
```
Authorization: Bearer {admin_token}
Content-Type: application/json
```

---

## 🎯 Best Practices for AI Integration

### 1. Email Content Guidelines
- Use clear, professional language
- Include specific product details when relevant
- Personalize messages with user names
- Keep messages concise but informative
- Use line breaks (\n) for better formatting

### 2. Coupon Creation Strategy
- Use descriptive coupon descriptions
- Set appropriate expiration times (24-48 hours for urgency)
- Single-use coupons for personalized offers
- Multi-use coupons for campaigns
- Track coupon performance via the API

### 3. Error Handling
- Always check response status codes
- Handle validation errors gracefully
- Implement retry logic for failed emails
- Log failed attempts for debugging

### 4. Performance Optimization
- Use mass email endpoint for bulk sending
- Batch user targeting for better performance
- Monitor email delivery success rates
- Implement rate limiting for API calls

---

## 🔧 Implementation Examples

### PHP Implementation
```php
// Send custom email
$response = Http::withHeaders([
    'Authorization' => 'Bearer ' . $adminToken,
    'Content-Type' => 'application/json'
])->post('http://localhost:8000/api/admin/send-custom-email', [
    'to_email' => 'customer@example.com',
    'subject' => 'Thank you for your inquiry',
    'message' => 'Hello! Thanks for reaching out...'
]);

if ($response->successful()) {
    $result = $response->json();
    echo "Email sent to: " . $result['recipient'];
}
```

### JavaScript Implementation
```javascript
// Send email to user with coupon
const response = await fetch('http://localhost:8000/api/admin/send-email-to-user', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${adminToken}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        user_email: 'customer@example.com',
        subject: 'Special offer just for you!',
        message: 'Hello! We have a special offer...',
        include_coupon: true,
        coupon_discount: 15,
        coupon_type: 'percentage'
    })
});

const result = await response.json();
if (response.ok) {
    console.log('Email sent successfully');
    console.log('Coupon created:', result.coupon_created);
}
```

### Python Implementation
```python
import requests

# Quick create coupon
response = requests.post(
    'http://localhost:8000/api/admin/coupons/quick-create',
    headers={
        'Authorization': f'Bearer {admin_token}',
        'Content-Type': 'application/json'
    },
    json={
        'discount_amount': 20,
        'expires_in_hours': 24,
        'description': 'AI-generated quick discount'
    }
)

if response.status_code == 201:
    coupon = response.json()['coupon']
    print(f"Coupon created: {coupon['code']}")
```

This comprehensive documentation provides all the details needed for AI integration and API implementation of the email and coupon management system.