import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { register, clearError } from '../../store/slices/authSlice';
import { addToast } from '../../store/slices/uiSlice';
import { authService } from '../../services/authService';
import OTPVerification from './OTPVerification';

const Register: React.FC = () => {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { isLoading, error, isAuthenticated } = useAppSelector((state) => state.auth);
  
  const [step, setStep] = useState<'register' | 'verify-email'>('register');
  const [registrationLoading, setRegistrationLoading] = useState(false);
  const [verificationError, setVerificationError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    username: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: '',
    acceptTerms: false,
  });

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [formErrors, setFormErrors] = useState<{[key: string]: string}>({});

  useEffect(() => {
    if (isAuthenticated) {
      navigate('/');
      dispatch(addToast({
        type: 'success',
        title: 'Welcome!',
        message: 'Your account has been created successfully.',
      }));
    }
  }, [isAuthenticated, navigate, dispatch]);

  useEffect(() => {
    if (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Registration Failed',
        message: error,
      }));
      dispatch(clearError());
    }
  }, [error, dispatch]);

  const getPasswordStrength = (password: string): { strength: number; label: string; color: string } => {
    let strength = 0;
    if (password.length >= 8) strength++;
    if (password.match(/[a-z]/) && password.match(/[A-Z]/)) strength++;
    if (password.match(/\d/)) strength++;
    if (password.match(/[^a-zA-Z\d]/)) strength++;

    const levels = [
      { strength: 0, label: 'Very Weak', color: 'bg-error' },
      { strength: 1, label: 'Weak', color: 'bg-error-light' },
      { strength: 2, label: 'Fair', color: 'bg-warning' },
      { strength: 3, label: 'Good', color: 'bg-info' },
      { strength: 4, label: 'Strong', color: 'bg-success' },
    ];

    return levels[strength];
  };

  const validateForm = () => {
    const errors: {[key: string]: string} = {};

    if (!formData.firstName.trim()) errors.firstName = 'First name is required';
    if (!formData.lastName.trim()) errors.lastName = 'Last name is required';
    if (!formData.username.trim()) errors.username = 'Username is required';
    if (formData.username.length < 3) errors.username = 'Username must be at least 3 characters';
    if (!formData.email.trim()) errors.email = 'Email is required';
    if (!/\S+@\S+\.\S+/.test(formData.email)) errors.email = 'Email is invalid';
    if (!formData.phone.trim()) errors.phone = 'Phone number is required';
    
    // Lebanese phone number validation
    const phonePattern = /^(\+961|961|0)?\s?[3-9]\d{1}\s?\d{3}\s?\d{3}$/;
    const cleanPhone = formData.phone.replace(/[\s\-\(\)]/g, '');
    
    if (!phonePattern.test(cleanPhone)) {
      errors.phone = 'Please enter a valid Lebanese phone number (e.g., +961 3 123 456, 03 123 456)';
    }
    if (!formData.password) errors.password = 'Password is required';
    if (formData.password.length < 8) errors.password = 'Password must be at least 8 characters';
    if (formData.password !== formData.confirmPassword) errors.confirmPassword = 'Passwords do not match';
    if (!formData.acceptTerms) errors.acceptTerms = 'You must accept the terms and conditions';

    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    
    // Clear error for this field
    if (formErrors[name]) {
      setFormErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setRegistrationLoading(true);

    try {
      // Step 1: Register the user (without email verification)
      const response = await authService.register({
        firstName: formData.firstName,
        lastName: formData.lastName,
        username: formData.username,
        email: formData.email,
        phone: formData.phone,
        password: formData.password,
        acceptTerms: formData.acceptTerms,
      });

      // Step 2: Send email verification OTP
      await authService.sendEmailVerificationOTP(formData.email);
      
      setStep('verify-email');
      dispatch(addToast({
        type: 'success',
        title: 'Registration Successful',
        message: 'Please check your email for the verification code.',
      }));
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Registration Failed',
        message: error.message || 'Registration failed. Please try again.',
      }));
    } finally {
      setRegistrationLoading(false);
    }
  };

  const handleEmailVerification = async (otp: string) => {
    setVerificationError(null);
    
    try {
      await authService.verifyEmailOTP(formData.email, otp);
      
      // Complete the login process after email verification
      dispatch(register({
        firstName: formData.firstName,
        lastName: formData.lastName,
        username: formData.username,
        email: formData.email,
        phone: formData.phone,
        password: formData.password,
        acceptTerms: formData.acceptTerms,
      }));
    } catch (error: any) {
      setVerificationError(error.message || 'Invalid verification code');
    }
  };

  const handleResendOTP = async () => {
    setVerificationError(null);
    
    try {
      await authService.sendEmailVerificationOTP(formData.email);
      dispatch(addToast({
        type: 'success',
        title: 'Code Resent',
        message: 'A new verification code has been sent to your email.',
      }));
    } catch (error: any) {
      setVerificationError(error.message || 'Failed to resend verification code');
    }
  };

  const passwordStrength = getPasswordStrength(formData.password);

  // Show OTP verification step
  if (step === 'verify-email') {
    return (
      <OTPVerification
        email={formData.email}
        type="email-verification"
        onVerificationSuccess={handleEmailVerification}
        onResendOTP={handleResendOTP}
        isLoading={isLoading}
        error={verificationError}
      />
    );
  }

  return (
    <div className="min-h-screen flex bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] overflow-auto">
      {/* Background with animated elements */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-20 right-10 w-32 h-32 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-full blur-xl animate-floating"></div>
        <div className="absolute top-60 left-20 w-24 h-24 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-neon)]/20 rounded-full blur-lg animate-floating" style={{animationDelay: '1s'}}></div>
        <div className="absolute bottom-40 right-1/4 w-40 h-40 bg-gradient-to-br from-[var(--accent-orange)]/10 to-[var(--accent-pink)]/10 rounded-full blur-2xl animate-floating" style={{animationDelay: '2s'}}></div>
      </div>

      {/* Left side - Registration Form */}
      <div className="w-full lg:w-1/2 flex items-start justify-center p-6 lg:p-12 relative z-10 min-h-screen overflow-y-auto">
        <div className="w-full max-w-md my-8 lg:my-auto">
          {/* Mobile logo */}
          <div className="lg:hidden flex items-center justify-center space-x-3 mb-8">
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
              <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-2">
                Create Account
              </h2>
              <p className="text-[var(--text-secondary)]">
                Join TechNova and discover the future of technology
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Name Fields */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label htmlFor="firstName" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    First Name
                  </label>
                  <input
                    id="firstName"
                    name="firstName"
                    type="text"
                    value={formData.firstName}
                    onChange={handleChange}
                    className={`input-modern w-full ${formErrors.firstName ? 'border-error' : ''}`}
                    placeholder="John"
                  />
                  {formErrors.firstName && (
                    <p className="mt-1 text-sm text-error">{formErrors.firstName}</p>
                  )}
                </div>
                <div>
                  <label htmlFor="lastName" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    Last Name
                  </label>
                  <input
                    id="lastName"
                    name="lastName"
                    type="text"
                    value={formData.lastName}
                    onChange={handleChange}
                    className={`input-modern w-full ${formErrors.lastName ? 'border-error' : ''}`}
                    placeholder="Doe"
                  />
                  {formErrors.lastName && (
                    <p className="mt-1 text-sm text-error">{formErrors.lastName}</p>
                  )}
                </div>
              </div>

              {/* Username */}
              <div>
                <label htmlFor="username" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Username
                </label>
                <div className="relative">
                  <input
                    id="username"
                    name="username"
                    type="text"
                    value={formData.username}
                    onChange={handleChange}
                    className={`input-modern w-full pl-11 ${formErrors.username ? 'border-error' : ''}`}
                    placeholder="johndoe"
                  />
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="w-5 h-5 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                  </div>
                </div>
                {formErrors.username && (
                  <p className="mt-1 text-sm text-error">{formErrors.username}</p>
                )}
              </div>

              {/* Email */}
              <div>
                <label htmlFor="email" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Email Address
                </label>
                <div className="relative">
                  <input
                    id="email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={formData.email}
                    onChange={handleChange}
                    className={`input-modern w-full pl-11 ${formErrors.email ? 'border-error' : ''}`}
                    placeholder="john@example.com"
                  />
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="w-5 h-5 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 12a4 4 0 10-8 0 4 4 0 008 0zm0 0v1.5a2.5 2.5 0 005 0V12a9 9 0 10-9 9m4.5-1.206a8.959 8.959 0 01-4.5 1.207" />
                    </svg>
                  </div>
                </div>
                {formErrors.email && (
                  <p className="mt-1 text-sm text-error">{formErrors.email}</p>
                )}
              </div>

              {/* Phone Number */}
              <div>
                <label htmlFor="phone" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Phone Number
                </label>
                <div className="relative">
                  <input
                    id="phone"
                    name="phone"
                    type="tel"
                    autoComplete="tel"
                    value={formData.phone}
                    onChange={handleChange}
                    className={`input-modern w-full pl-11 ${formErrors.phone ? 'border-error' : ''}`}
                    placeholder="+961 3 123 456"
                  />
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="w-5 h-5 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                    </svg>
                  </div>
                </div>
                {formErrors.phone && (
                  <p className="mt-1 text-sm text-error">{formErrors.phone}</p>
                )}
              </div>

              {/* Password */}
              <div>
                <label htmlFor="password" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Password
                </label>
                <div className="relative">
                  <input
                    id="password"
                    name="password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="new-password"
                    value={formData.password}
                    onChange={handleChange}
                    className={`input-modern w-full pl-11 pr-11 ${formErrors.password ? 'border-error' : ''}`}
                    placeholder="Create a strong password"
                  />
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="w-5 h-5 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                  </div>
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute inset-y-0 right-0 pr-3 flex items-center text-[var(--text-secondary)] hover:text-[var(--text-secondary)] transition-colors"
                  >
                    {showPassword ? (
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.878 9.878L3 3m6.878 6.878L21 21" />
                      </svg>
                    ) : (
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                      </svg>
                    )}
                  </button>
                </div>
                
                {/* Password Strength Indicator */}
                {formData.password && (
                  <div className="mt-2">
                    <div className="flex items-center space-x-2">
                      <div className="flex-1 bg-border-secondary rounded-full h-2">
                        <div
                          className={`h-2 rounded-full transition-all duration-300 ${passwordStrength.color}`}
                          style={{ width: `${(passwordStrength.strength / 4) * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-xs text-[var(--text-secondary)] font-medium">{passwordStrength.label}</span>
                    </div>
                  </div>
                )}
                
                {formErrors.password && (
                  <p className="mt-1 text-sm text-error">{formErrors.password}</p>
                )}
              </div>

              {/* Confirm Password */}
              <div>
                <label htmlFor="confirmPassword" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Confirm Password
                </label>
                <div className="relative">
                  <input
                    id="confirmPassword"
                    name="confirmPassword"
                    type={showConfirmPassword ? 'text' : 'password'}
                    autoComplete="new-password"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    className={`input-modern w-full pl-11 pr-11 ${formErrors.confirmPassword ? 'border-error' : ''}`}
                    placeholder="Confirm your password"
                  />
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <svg className="w-5 h-5 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="absolute inset-y-0 right-0 pr-3 flex items-center text-[var(--text-secondary)] hover:text-[var(--text-secondary)] transition-colors"
                  >
                    {showConfirmPassword ? (
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.878 9.878L3 3m6.878 6.878L21 21" />
                      </svg>
                    ) : (
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                      </svg>
                    )}
                  </button>
                </div>
                {formErrors.confirmPassword && (
                  <p className="mt-1 text-sm text-error">{formErrors.confirmPassword}</p>
                )}
              </div>

              {/* Terms and Conditions */}
              <div>
                <div className="flex items-start">
                  <input
                    id="acceptTerms"
                    name="acceptTerms"
                    type="checkbox"
                    checked={formData.acceptTerms}
                    onChange={handleChange}
                    className={`h-4 w-4 text-accent-electric focus:ring-accent-electric border-border-primary rounded bg-bg-glass mt-1 ${formErrors.acceptTerms ? 'border-error' : ''}`}
                  />
                  <label htmlFor="acceptTerms" className="ml-3 block text-sm text-[var(--text-secondary)]">
                    I agree to the{' '}
                    <Link to="/terms" className="text-accent-electric hover:text-accent-purple transition-colors font-medium">
                      Terms of Service
                    </Link>{' '}
                    and{' '}
                    <Link to="/privacy" className="text-accent-electric hover:text-accent-purple transition-colors font-medium">
                      Privacy Policy
                    </Link>
                  </label>
                </div>
                {formErrors.acceptTerms && (
                  <p className="mt-1 text-sm text-error">{formErrors.acceptTerms}</p>
                )}
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={registrationLoading}
                className="btn-primary w-full py-3 text-base font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {registrationLoading ? (
                  <div className="flex items-center justify-center">
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                    Creating account...
                  </div>
                ) : (
                  <span className="flex items-center justify-center">
                    <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
                    </svg>
                    Create Account
                  </span>
                )}
              </button>
            </form>

            {/* Sign in link */}
            <div className="text-center mt-6 pt-6 border-t border-border-primary">
              <p className="text-[var(--text-secondary)]">
                Already have an account?{' '}
                <Link
                  to="/login"
                  className="text-accent-electric hover:text-accent-purple transition-colors font-semibold"
                >
                  Sign in here
                </Link>
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Right side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 relative">
        <div className="w-full flex flex-col justify-center items-center p-12 relative z-10">
          <div className="max-w-lg text-center space-y-8">
            {/* Logo */}
            <div className="flex items-center justify-center space-x-4 mb-8">
              <div className="relative">
                <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-2xl flex items-center justify-center transform hover:rotate-12 transition-all duration-500">
                  <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-2xl blur-xl opacity-50 animate-pulse"></div>
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gradient">TechNova</h1>
                <p className="text-[var(--text-secondary)] text-sm -mt-1">Premium Technology Experience</p>
              </div>
            </div>

            <div className="space-y-6">
              <h2 className="text-3xl font-bold text-[var(--text-primary)]">
                Join the Tech Revolution
              </h2>
              <p className="text-lg text-[var(--text-secondary)] leading-relaxed">
                Create your account and become part of an exclusive community that values cutting-edge technology and premium experiences.
              </p>
            </div>

            {/* Benefits */}
            <div className="grid grid-cols-1 gap-4 mt-8">
              <div className="flex items-center space-x-3 text-[var(--text-secondary)]">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-[var(--accent-purple)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
                  </svg>
                </div>
                <span>Exclusive access to premium products</span>
              </div>
              <div className="flex items-center space-x-3 text-[var(--text-secondary)]">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-neon)]/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <span>Early access to new releases</span>
              </div>
              <div className="flex items-center space-x-3 text-[var(--text-secondary)]">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[var(--accent-orange)]/20 to-[var(--accent-pink)]/20 flex items-center justify-center">
                  <svg className="w-4 h-4 text-[var(--accent-orange)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                  </svg>
                </div>
                <span>VIP customer support</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Register;