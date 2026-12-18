<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Password Reset Code</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #EF4444, #DC2626);
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 8px 8px 0 0;
        }
        .content {
            background-color: #f9f9f9;
            padding: 30px;
            border-radius: 0 0 8px 8px;
        }
        .otp-box {
            background: linear-gradient(135deg, #EF4444, #DC2626);
            color: white;
            font-size: 36px;
            font-weight: bold;
            text-align: center;
            padding: 20px;
            border-radius: 12px;
            letter-spacing: 8px;
            margin: 20px 0;
            box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
        }
        .alert-box {
            background-color: #FEF2F2;
            border: 1px solid #FECACA;
            border-left: 4px solid #EF4444;
            padding: 15px;
            margin: 20px 0;
            border-radius: 6px;
        }
        .info-box {
            background-color: #E8F4FD;
            border: 1px solid #B3D9F7;
            border-left: 4px solid #3B82F6;
            padding: 15px;
            margin: 20px 0;
            border-radius: 6px;
        }
        .security-info {
            background-color: #FFF3CD;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #FFC107;
            margin: 20px 0;
            font-size: 14px;
        }
        .footer {
            text-align: center;
            padding: 20px;
            color: #6b7280;
            font-size: 14px;
        }
        .divider {
            border-top: 1px solid #e5e7eb;
            margin: 30px 0;
        }
        .brand {
            font-size: 24px;
            font-weight: bold;
            background: linear-gradient(135deg, #00F5FF, #8A2BE2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔒 Password Reset Code</h1>
        <div class="brand">TechNova</div>
    </div>

    <div class="content">
        <p>Hi {{ $user->name }},</p>
        
        <p>We received a request to reset the password for your TechNova account. Use the verification code below to complete the password reset process:</p>

        <div class="alert-box">
            <strong>⚠️ Important:</strong> If you did not request a password reset, please ignore this email and contact our support team immediately.
        </div>

        <div class="otp-box">
            {{ $otp }}
        </div>

        <div class="info-box">
            <strong>📱 How to use this code:</strong>
            <ul style="margin: 10px 0; padding-left: 20px;">
                <li>Enter this 6-digit code in the password reset screen</li>
                <li>Create a new, strong password</li>
                <li>This code is valid for <strong>5 minutes only</strong></li>
            </ul>
        </div>

        <div class="security-info">
            <h3 style="margin-top: 0;">🛡️ Security Guidelines</h3>
            <ul style="margin: 10px 0; padding-left: 20px;">
                <li>This password reset code expires in <strong>5 minutes</strong></li>
                <li>Never share this code with anyone, including TechNova staff</li>
                <li>Choose a strong password with at least 8 characters</li>
                <li>Include uppercase, lowercase, numbers, and special characters</li>
                <li>Don't reuse passwords from other accounts</li>
            </ul>
        </div>

        <div class="divider"></div>

        <p><strong>Need help?</strong> If you're having trouble resetting your password or suspect unauthorized access, please contact our security team immediately at security@technova.com</p>

        <p>Best regards,<br>
        The TechNova Security Team</p>
    </div>

    <div class="footer">
        <p>This is an automated security message. Please do not reply to this email.</p>
        <p>If you have any questions about account security, please contact our support team.</p>
        <div style="margin-top: 20px; font-size: 11px;">
            <p>© {{ date('Y') }} TechNova. All rights reserved.</p>
            <p>This email was sent to {{ $user->email }}</p>
            <p>If you didn't request this password reset, your account may be at risk. Please contact us immediately.</p>
        </div>
    </div>
</body>
</html>