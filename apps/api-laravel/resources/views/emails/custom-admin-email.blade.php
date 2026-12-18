<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ $subject ?? 'Message from Admin' }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }
        .email-container {
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 2px solid #4f46e5;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #4f46e5;
            margin: 0;
            font-size: 24px;
        }
        .greeting {
            font-size: 18px;
            color: #555;
            margin-bottom: 20px;
        }
        .message-content {
            background-color: #f9f9f9;
            padding: 20px;
            border-radius: 5px;
            border-left: 4px solid #4f46e5;
            margin: 20px 0;
            white-space: pre-wrap;
            word-wrap: break-word;
        }
        .coupon-section {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            margin: 25px 0;
            text-align: center;
        }
        .coupon-code {
            font-size: 24px;
            font-weight: bold;
            letter-spacing: 2px;
            background-color: rgba(255,255,255,0.2);
            padding: 10px 20px;
            border-radius: 5px;
            margin: 10px 0;
            display: inline-block;
        }
        .coupon-details {
            font-size: 14px;
            margin-top: 10px;
            opacity: 0.9;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            color: #666;
            font-size: 12px;
        }
        .warning {
            background-color: #fff3cd;
            color: #856404;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #ffeaa7;
            margin: 15px 0;
        }
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <h1>{{ config('app.name', 'Laravel E-commerce') }}</h1>
            <p>Admin Message</p>
        </div>

        <div class="greeting">
            Hello {{ $recipientName }}!
        </div>

        <div class="message-content">
            {{ $messageContent }}
        </div>

        @if($coupon)
        <div class="coupon-section">
            <h3 style="margin-top: 0;">🎉 Special Offer Just For You!</h3>
            <div class="coupon-code">{{ $coupon->code }}</div>
            <div class="coupon-details">
                <strong>
                    @if($coupon->discount_type === 'percentage')
                        {{ $coupon->discount_amount }}% OFF
                    @else
                        ${{ number_format($coupon->discount_amount, 2) }} OFF
                    @endif
                </strong>
                <br>
                @if($coupon->expires_at)
                    Valid until: {{ $coupon->expires_at->format('M j, Y') }}
                @endif
                @if($coupon->usage_limit)
                    <br>Limited to {{ $coupon->usage_limit }} uses
                @endif
            </div>
            @if($coupon->description)
                <p style="margin-top: 15px; font-style: italic;">{{ $coupon->description }}</p>
            @endif
        </div>
        @endif

        <div class="warning">
            <strong>Important:</strong> This email was sent by an administrator. If you did not expect this email or believe it was sent in error, please contact our support team immediately.
        </div>

        <div class="footer">
            <p>This email was sent from {{ config('app.name', 'Laravel E-commerce') }}</p>
            <p>If you have any questions, please contact our support team.</p>
            <p>&copy; {{ date('Y') }} {{ config('app.name', 'Laravel E-commerce') }}. All rights reserved.</p>
        </div>
    </div>
</body>
</html>