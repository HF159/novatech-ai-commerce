import 'package:flutter/material.dart';

class NovaColors {
  // Primary Nova TECH Blue Palette (Space Theme)
  static const Color primaryBlue = Color(0xFF2563EB);      // NOVA tech blue
  static const Color primaryBlueDark = Color(0xFF1E40AF);  // Darker shade
  static const Color primaryBlueLight = Color(0xFF60A5FA); // Lighter accent
  
  // Supporting Colors (Deep Space Theme)
  static const Color backgroundDark = Color(0xFF0A0A0F);    // Deep space black
  static const Color surfaceDark = Color(0xFF1A1B23);       // Card/surface
  static const Color surfaceLight = Color(0xFF2A2D3A);      // Elevated surface
  static const Color surfaceGlow = Color(0xFF3A3D4A);       // Glowing surface
  
  // Accent Colors (Cosmic Theme) - Adjusted for better readability
  static const Color accentCyan = Color(0xFF4ADE80);        // Softer green-cyan
  static const Color accentBlue = Color(0xFF22C55E);        // Green-blue
  static const Color accentPurple = Color(0xFF8B5CF6);      // Purple accent
  static const Color accentPink = Color(0xFFEC4899);        // Cosmic pink
  static const Color accentOrange = Color(0xFFFF6B35);      // Nebula orange
  static const Color accentGreen = Color(0xFF16A34A);       // Subtle green
  
  // Status Colors
  static const Color successGreen = Color(0xFF10B981);      // Success states
  static const Color warningAmber = Color(0xFFF59E0B);      // Warning states
  static const Color errorRed = Color(0xFFEF4444);          // Error states
  
  // Text Colors
  static const Color textPrimary = Color(0xFFF8FAFC);       // Primary text
  static const Color textSecondary = Color(0xFFCBD5E1);     // Secondary text
  static const Color textMuted = Color(0xFF64748B);         // Muted text
  
  // Border Colors
  static const Color borderColor = Color(0xFF334155);       // Border/divider color
  
  // Voice Interface Colors
  static const Color voiceActive = Color(0xFF06B6D4);       // Recording state
  static const Color voiceThinking = Color(0xFF8B5CF6);     // AI thinking
  static const Color voiceReady = Color(0xFF10B981);        // Ready state

  // Alias colors for backwards compatibility
  static const Color primary = primaryBlue;                 // Alias for primaryBlue
  static const Color background = backgroundDark;           // Alias for backgroundDark
  static const Color surface = surfaceDark;                 // Alias for surfaceDark
  static const Color error = errorRed;                      // Alias for errorRed
  static const Color success = successGreen;                // Alias for successGreen
  static const Color warning = warningAmber;                // Alias for warningAmber
  static const Color border = borderColor;                  // Alias for borderColor
  static const Color cardDark = surfaceDark;                // Alias for card background
  static const Color cardDarkUnread = Color(0xFF2D3748);    // Unread card background
  
  // Creative Gradient Helpers
  static const LinearGradient primaryGradient = LinearGradient(
    colors: [primaryBlue, primaryBlueDark],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  static const LinearGradient accentGradient = LinearGradient(
    colors: [accentGreen, accentCyan],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  // Cosmic Gradients
  static const LinearGradient cosmicGradient = LinearGradient(
    colors: [primaryBlue, accentPurple, accentPink],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  static const LinearGradient nebulaGradient = LinearGradient(
    colors: [accentGreen, accentCyan, Color(0xFF059669)],
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
  );
  
  static const LinearGradient quantumGradient = LinearGradient(
    colors: [accentGreen, Color(0xFF059669)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  static const LinearGradient energyGradient = LinearGradient(
    colors: [accentOrange, accentPink, accentPurple],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  // Animated Gradients (for shimmer effects)
  static const LinearGradient shimmerGradient = LinearGradient(
    colors: [
      Color(0xFF1A1B23),
      Color(0xFF2A2D3A),
      Color(0xFF3A3D4A),
      Color(0xFF2A2D3A),
      Color(0xFF1A1B23),
    ],
    stops: [0.0, 0.25, 0.5, 0.75, 1.0],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  // Glow Effects
  static const RadialGradient glowGradient = RadialGradient(
    colors: [
      Color(0x40235BEB),
      Color(0x20235BEB),
      Color(0x00235BEB),
    ],
    stops: [0.0, 0.5, 1.0],
  );
  
  // Voice Interface Gradients
  static const LinearGradient voiceActiveGradient = LinearGradient(
    colors: [voiceActive, accentCyan, accentGreen],
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
  );
  
  static const LinearGradient voiceThinkingGradient = LinearGradient(
    colors: [voiceThinking, accentPurple, accentPink],
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
  );
  
  static const LinearGradient voiceReadyGradient = LinearGradient(
    colors: [voiceReady, successGreen, accentGreen],
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
  );
  
  // Background Gradients
  static const LinearGradient backgroundGradient = LinearGradient(
    colors: [
      Color(0xFF0A0A0F),
      Color(0xFF1A1B23),
      Color(0xFF0A0A0F),
    ],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
  
  static const RadialGradient cardGlowGradient = RadialGradient(
    colors: [
      Color(0xFF1F2937),
      Color(0xFF111827),
      Color(0xFF0A0A0F),
    ],
    stops: [0.0, 0.7, 1.0],
  );
  
  // Surface Gradient for UI elements
  static const LinearGradient surfaceGradient = LinearGradient(
    colors: [
      Color(0xFF2A2D3A),
      Color(0xFF1A1B23),
    ],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
}