import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { register, clearError, login } from '../../store/slices/authSlice';
import { addToast } from '../../store/slices/uiSlice';
import { authService } from '../../services/authService';
import OTPVerification from './OTPVerification';

const Register: React.FC = () => {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { isLoading, error, isAuthenticated } = useAppSelector((state) => state.auth);
  
  const [step, setStep] = useState<'register' | 'verify-email'>('register');
  const [verificationError, setVerificationError] = useState<string | null>(null);
  const [registrationResponse, setRegistrationResponse] = useState<any>(null);

  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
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
    if (password.length >= 6) strength++;
    if (password.length >= 8) strength++;
    if (password.match(/[a-z]/) && password.match(/[A-Z]/)) strength++;
    if (password.match(/\d/)) strength++;

    const levels = [
      { strength: 0, label: 'Very Weak', color: 'bg-red-500' },
      { strength: 1, label: 'Weak', color: 'bg-orange-500' },
      { strength: 2, label: 'Fair', color: 'bg-yellow-500' },
      { strength: 3, label: 'Good', color: 'bg-blue-500' },
      { strength: 4, label: 'Strong', color: 'bg-green-500' },
    ];

    return levels[strength];
  };

  const validateForm = () => {
    const errors: {[key: string]: string} = {};

    console.log('=== FORM VALIDATION ===');
    console.log('Form data being validated:', formData);

    if (!formData.firstName.trim()) errors.firstName = 'First name is required';
    if (!formData.lastName.trim()) errors.lastName = 'Last name is required';
    
    if (!formData.email.trim()) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Please enter a valid email address';
    }
    
    if (!formData.phone.trim()) {
      errors.phone = 'Phone number is required';
    } else if (formData.phone.length < 8) {
      errors.phone = 'Please enter a valid phone number';
    }
    
    if (!formData.password) {
      errors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      errors.password = 'Password must be at least 6 characters long';
    }
    
    if (!formData.confirmPassword) {
      errors.confirmPassword = 'Please confirm your password';
    } else if (formData.password !== formData.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }
    
    if (!formData.acceptTerms) {
      errors.acceptTerms = 'You must accept the terms and conditions to continue';
    }

    console.log('Validation errors:', errors);
    setFormErrors(errors);
    const isValid = Object.keys(errors).length === 0;
    console.log('Form is valid:', isValid);
    return isValid;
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
    
    console.log('=== REGISTRATION FORM SUBMISSION ===');
    console.log('Form data:', formData);
    console.log('isLoading:', isLoading);
    console.log('Current step:', step);
    
    if (!validateForm()) {
      console.log('Form validation failed');
      console.log('Form errors:', formErrors);
      return;
    }

    console.log('Form validation passed, starting registration...');

    // Always proceed to OTP verification step
    console.log('Proceeding to OTP verification step...');
    setStep('verify-email');
    
    dispatch(addToast({
      type: 'success',
      title: 'Please Verify Your Email',
      message: 'Please check your email for the verification code.',
    }));

    // Try to register and send OTP in the background
    try {
      console.log('Step 1: Registering user (unverified)...');
      // Step 1: Register the user (will be unverified initially)
      const response = await authService.register({
        firstName: formData.firstName,
        lastName: formData.lastName,
        email: formData.email,
        phone: formData.phone,
        password: formData.password,
        confirmPassword: formData.confirmPassword,
        acceptTerms: formData.acceptTerms,
      });

      console.log('Step 1 completed successfully:', response);
      console.log('Step 2: Sending email verification OTP...');
      
      // Store the registration response for later use
      setRegistrationResponse(response);
      
      // Step 2: Send email verification OTP
      await authService.sendEmailVerificationOTP(formData.email);
      
      console.log('Step 2 completed successfully - email sent');
      
      dispatch(addToast({
        type: 'success',
        title: 'Verification Code Sent',
        message: 'Verification code has been sent to your email.',
      }));
      
    } catch (error: any) {
      console.error('Background registration process failed:', error);
      console.error('Error details:', {
        message: error.message,
        status: error.status,
        response: error.response?.data,
        errors: error.errors
      });
      
      // Don't block the user - they're already on the OTP page
      // Just show a toast about the issue
      dispatch(addToast({
        type: 'warning',
        title: 'Registration Issue',
        message: 'There was an issue with registration. Please try again or contact support.',
      }));
    }
  };

  const handleEmailVerification = async (otp: string) => {
    setVerificationError(null);
    
    try {
      console.log('Step 3: Verifying OTP...');
      // Step 3: Verify OTP to complete registration
      await authService.verifyEmailOTP(formData.email, otp);
      
      console.log('Step 3 completed successfully');
      console.log('Email verification successful, completing login...');
      
      // Complete the login process after email verification
      // User is already registered, use the stored registration response
      if (registrationResponse) {
        console.log('Using stored registration response:', registrationResponse);
        
        // Store authentication data
        localStorage.setItem('token', registrationResponse.token);
        localStorage.setItem('user', JSON.stringify(registrationResponse.user));
        
        // Update Redux state with the user data
        dispatch(login.fulfilled(registrationResponse, '', { email: formData.email, password: formData.password }));
        
        console.log('Successfully logged in user, navigating to home...');
        
        // Show success message and navigate
        dispatch(addToast({
          type: 'success',
          title: 'Welcome!',
          message: 'Your account has been verified successfully.',
        }));
        
        navigate('/');
      } else {
        console.error('No registration response found, trying to login with credentials...');
        
        // Fallback: try to login with the provided credentials
        try {
          const loginResponse = await authService.login({
            email: formData.email,
            password: formData.password,
          });
          
          console.log('Login successful:', loginResponse);
          
          // Store authentication data
          localStorage.setItem('token', loginResponse.token);
          localStorage.setItem('user', JSON.stringify(loginResponse.user));
          
          // Update Redux state
          dispatch(login.fulfilled(loginResponse, '', { email: formData.email, password: formData.password }));
          
          dispatch(addToast({
            type: 'success',
            title: 'Welcome!',
            message: 'Your account has been verified successfully.',
          }));
          
          navigate('/');
        } catch (loginError: any) {
          console.error('Login fallback failed:', loginError);
          setVerificationError('Registration successful, but login failed. Please try logging in manually.');
        }
      }
    } catch (error: any) {
      console.error('Email verification failed:', error);
      
      // Check if it's a verification error or if user is already verified
      if (error.status === 422) {
        // Check if the user might already be verified
        if (error.message?.includes('already') || error.message?.includes('verified')) {
          console.log('User might already be verified, attempting login...');
          
          // Try to login since user might already be verified
          try {
            const loginResponse = await authService.login({
              email: formData.email,
              password: formData.password,
            });
            
            console.log('Login successful after verification error:', loginResponse);
            
            // Store authentication data
            localStorage.setItem('token', loginResponse.token);
            localStorage.setItem('user', JSON.stringify(loginResponse.user));
            
            // Update Redux state
            dispatch(login.fulfilled(loginResponse, '', { email: formData.email, password: formData.password }));
            
            dispatch(addToast({
              type: 'success',
              title: 'Welcome!',
              message: 'Your account is already verified. Welcome!',
            }));
            
            navigate('/');
            return; // Exit successfully
          } catch (loginError: any) {
            console.error('Login after verification error failed:', loginError);
            setVerificationError('Account may be verified but login failed. Please try logging in manually.');
            return;
          }
        }
        
        setVerificationError(error.message || 'Invalid or expired verification code. Please try again.');
      } else if (error.status === 500) {
        setVerificationError('Server error. Your account may already be verified. Please try logging in.');
      } else {
        setVerificationError(error.message || 'Verification failed. Please try again.');
      }
    }
  };

  const handleResendOTP = async () => {
    setVerificationError(null);
    
    try {
      // If we don't have a registration response, try to register first
      if (!registrationResponse) {
        console.log('No registration response, attempting registration first...');
        const response = await authService.register({
          firstName: formData.firstName,
          lastName: formData.lastName,
          email: formData.email,
          phone: formData.phone,
          password: formData.password,
          confirmPassword: formData.confirmPassword,
          acceptTerms: formData.acceptTerms,
        });
        setRegistrationResponse(response);
      }
      
      await authService.sendEmailVerificationOTP(formData.email);
      dispatch(addToast({
        type: 'success',
        title: 'Code Resent',
        message: 'A new verification code has been sent to your email.',
      }));
    } catch (error: any) {
      console.error('Failed to resend OTP:', error);
      setVerificationError(error.message || 'Failed to resend verification code');
    }
  };

  const passwordStrength = getPasswordStrength(formData.password);

  // Show OTP verification step
  console.log('Register component rendering, current step:', step);
  if (step === 'verify-email') {
    console.log('Rendering OTP verification component');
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

  console.log('Rendering registration form, step:', step);
  
  return (
    <div className="min-h-screen flex bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] overflow-auto">
      {/* Debug info */}
      <div className="fixed top-4 left-4 bg-black/50 text-white p-2 rounded z-50 text-xs">
        Current Step: {step} | Form Valid: {Object.keys(formErrors).length === 0 ? 'Yes' : 'No'}
      </div>
      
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
              {/* Error Alert */}
              {error && (
                <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 flex items-start space-x-3">
                  <div className="flex-shrink-0">
                    <svg className="w-5 h-5 text-red-500 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <div className="flex-1">
                    <h3 className="text-sm font-medium text-red-500">Registration Failed</h3>
                    <p className="text-sm text-red-400 mt-1">{error}</p>
                  </div>
                </div>
              )}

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


              {/* Email */}
              <div>
                <label htmlFor="email" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Email Address
                </label>
                <input
                  id="email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  value={formData.email}
                  onChange={handleChange}
                  className={`input-modern w-full ${formErrors.email ? 'border-error' : ''}`}
                  placeholder="john@example.com"
                />
                {formErrors.email && (
                  <p className="mt-1 text-sm text-error">{formErrors.email}</p>
                )}
              </div>

              {/* Phone Number */}
              <div>
                <label htmlFor="phone" className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                  Phone Number
                </label>
                <input
                  id="phone"
                  name="phone"
                  type="tel"
                  autoComplete="tel"
                  value={formData.phone || ''}
                  onChange={handleChange}
                  className={`input-modern w-full ${formErrors.phone ? 'border-error' : ''}`}
                  placeholder="Enter your phone number"
                />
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
                    className={`input-modern w-full pr-11 ${formErrors.password ? 'border-error' : ''}`}
                    placeholder="Create a strong password"
                  />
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
                    className={`input-modern w-full pr-11 ${formErrors.confirmPassword ? 'border-error' : ''}`}
                    placeholder="Confirm your password"
                  />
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
                disabled={isLoading}
                className="btn-primary w-full py-3 text-base font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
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