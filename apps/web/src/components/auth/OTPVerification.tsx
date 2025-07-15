import React, { useState, useEffect, useRef } from 'react';
import { Button } from '../shared';

interface OTPVerificationProps {
  email: string;
  type: 'email-verification' | 'password-reset';
  onVerificationSuccess: (otp: string) => void;
  onResendOTP: () => void;
  isLoading?: boolean;
  error?: string | null;
}

const OTPVerification: React.FC<OTPVerificationProps> = ({
  email,
  type,
  onVerificationSuccess,
  onResendOTP,
  isLoading = false,
  error = null
}) => {
  const [otp, setOtp] = useState(['', '', '', '', '', '']);
  const [timeLeft, setTimeLeft] = useState(300); // 5 minutes
  const [canResend, setCanResend] = useState(false);
  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  useEffect(() => {
    // Start countdown timer
    const timer = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          setCanResend(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const handleInputChange = (index: number, value: string) => {
    // Only allow digits
    if (!/^\d*$/.test(value)) return;

    const newOtp = [...otp];
    newOtp[index] = value;
    setOtp(newOtp);

    // Auto-focus next input
    if (value && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }

    // Submit when all fields are filled
    if (newOtp.every(digit => digit !== '') && newOtp.join('').length === 6) {
      onVerificationSuccess(newOtp.join(''));
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent) => {
    if (e.key === 'Backspace' && !otp[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e: React.ClipboardEvent) => {
    e.preventDefault();
    const pasteData = e.clipboardData.getData('text');
    const digits = pasteData.replace(/\D/g, '').slice(0, 6);
    
    if (digits.length === 6) {
      const newOtp = digits.split('');
      setOtp(newOtp);
      onVerificationSuccess(digits);
    }
  };

  const handleResend = () => {
    setTimeLeft(300);
    setCanResend(false);
    setOtp(['', '', '', '', '', '']);
    onResendOTP();
    inputRefs.current[0]?.focus();
  };

  const handleManualVerify = () => {
    const otpString = otp.join('');
    if (otpString.length === 6) {
      onVerificationSuccess(otpString);
    }
  };

  const isComplete = otp.every(digit => digit !== '');

  return (
    <div className="min-h-screen flex bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      {/* Background with animated elements */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-20 left-10 w-32 h-32 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-full blur-xl animate-floating"></div>
        <div className="absolute top-60 right-20 w-24 h-24 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-full blur-lg animate-floating" style={{animationDelay: '1s'}}></div>
        <div className="absolute bottom-40 left-1/4 w-40 h-40 bg-gradient-to-br from-[var(--accent-neon)]/10 to-[var(--accent-electric)]/10 rounded-full blur-2xl animate-floating" style={{animationDelay: '2s'}}></div>
      </div>

      <div className="w-full flex items-center justify-center p-6 relative z-10">
        <div className="w-full max-w-md">
          {/* Mobile logo */}
          <div className="flex items-center justify-center space-x-3 mb-8">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gradient">TechNova</h1>
            </div>
          </div>

          <div className="glass rounded-3xl p-8 backdrop-blur-xl border border-white/10">
            <div className="text-center mb-8">
              <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-2">
                {type === 'email-verification' ? 'Verify Your Email' : 'Reset Your Password'}
              </h2>
              <p className="text-[var(--text-secondary)] mb-4">
                {type === 'email-verification' 
                  ? 'We\'ve sent a 6-digit verification code to your email address.'
                  : 'We\'ve sent a 6-digit code to reset your password.'
                }
              </p>
              <p className="text-sm text-[var(--accent-electric)] font-medium">
                {email}
              </p>
            </div>

            {/* OTP Input Fields */}
            <div className="space-y-6">
              <div className="flex justify-center space-x-3">
                {otp.map((digit, index) => (
                  <input
                    key={index}
                    ref={(el) => (inputRefs.current[index] = el)}
                    type="text"
                    maxLength={1}
                    value={digit}
                    onChange={(e) => handleInputChange(index, e.target.value)}
                    onKeyDown={(e) => handleKeyDown(index, e)}
                    onPaste={handlePaste}
                    className="w-12 h-12 text-center text-xl font-bold glass rounded-xl border border-white/20 focus:border-[var(--accent-electric)] focus:ring-2 focus:ring-[var(--accent-electric)]/20 transition-all duration-300"
                    autoComplete="off"
                  />
                ))}
              </div>

              {/* Error Message */}
              {error && (
                <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-xl">
                  <p className="text-red-400 text-sm text-center">{error}</p>
                </div>
              )}

              {/* Timer */}
              <div className="text-center">
                <p className="text-[var(--text-secondary)] text-sm">
                  {timeLeft > 0 ? (
                    <>Code expires in <span className="font-semibold text-[var(--accent-electric)]">{formatTime(timeLeft)}</span></>
                  ) : (
                    <span className="text-red-400">Code has expired</span>
                  )}
                </p>
              </div>

              {/* Verify Button */}
              <Button
                onClick={handleManualVerify}
                disabled={!isComplete || isLoading}
                isLoading={isLoading}
                className="w-full"
                variant="primary"
              >
                {type === 'email-verification' ? 'Verify Email' : 'Verify Code'}
              </Button>

              {/* Resend Code */}
              <div className="text-center">
                <p className="text-[var(--text-secondary)] text-sm mb-2">
                  Didn't receive the code?
                </p>
                <button
                  onClick={handleResend}
                  disabled={!canResend}
                  className={`text-sm font-semibold transition-colors ${
                    canResend 
                      ? 'text-[var(--accent-electric)] hover:text-[var(--accent-purple)] cursor-pointer' 
                      : 'text-[var(--text-secondary)] cursor-not-allowed'
                  }`}
                >
                  Resend Code
                </button>
              </div>
            </div>

            {/* Security Info */}
            <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/20 rounded-xl">
              <div className="flex items-start space-x-3">
                <svg className="w-5 h-5 text-blue-400 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
                <div>
                  <h4 className="text-blue-400 font-semibold text-sm mb-1">Security Note</h4>
                  <p className="text-blue-300 text-xs leading-relaxed">
                    For your security, this code is valid for 5 minutes only. Never share this code with anyone.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OTPVerification;