import 'package:flutter/material.dart';
import 'nova_colors.dart';

class NovaTextStyles {
  static const String fontFamily = 'Inter'; // Modern, clean font
  
  // Futuristic Headings with enhanced styling
  static const TextStyle heading1 = TextStyle(
    fontSize: 32,
    fontWeight: FontWeight.w800,
    color: NovaColors.textPrimary,
    letterSpacing: 1.5,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 10,
      ),
    ],
  );
  
  static const TextStyle heading2 = TextStyle(
    fontSize: 24,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: 1.2,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 8,
      ),
    ],
  );
  
  static const TextStyle heading3 = TextStyle(
    fontSize: 20,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: 1.0,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 6,
      ),
    ],
  );
  
  static const TextStyle heading4 = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.w600,
    color: NovaColors.textPrimary,
    letterSpacing: 0.8,
    fontFamily: fontFamily,
  );
  
  // Enhanced Body Text with subtle glow
  static const TextStyle bodyLarge = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w500,
    color: NovaColors.textPrimary,
    height: 1.5,
    letterSpacing: 0.3,
    fontFamily: fontFamily,
  );
  
  static const TextStyle bodyMedium = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w500,
    color: NovaColors.textSecondary,
    height: 1.4,
    letterSpacing: 0.2,
    fontFamily: fontFamily,
  );
  
  static const TextStyle bodySmall = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.w500,
    color: NovaColors.textMuted,
    height: 1.3,
    letterSpacing: 0.2,
    fontFamily: fontFamily,
  );
  
  // Labels
  static const TextStyle labelLarge = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w500,
    color: NovaColors.textPrimary,
    letterSpacing: 0.1,
    fontFamily: fontFamily,
  );
  
  static const TextStyle labelMedium = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.w500,
    color: NovaColors.textSecondary,
    letterSpacing: 0.5,
    fontFamily: fontFamily,
  );
  
  static const TextStyle labelSmall = TextStyle(
    fontSize: 11,
    fontWeight: FontWeight.w500,
    color: NovaColors.textMuted,
    letterSpacing: 0.5,
    fontFamily: fontFamily,
  );
  
  // Voice Interface Specific
  static const TextStyle voiceStatus = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.w500,
    color: NovaColors.accentCyan,
    letterSpacing: 0.5,
    fontFamily: fontFamily,
  );
  
  static const TextStyle voiceStatusLarge = TextStyle(
    fontSize: 20,
    fontWeight: FontWeight.w600,
    color: NovaColors.voiceActive,
    letterSpacing: 0.3,
    fontFamily: fontFamily,
  );
  
  static const TextStyle aiThinking = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w500,
    color: NovaColors.voiceThinking,
    letterSpacing: 0.2,
    fontFamily: fontFamily,
    fontStyle: FontStyle.italic,
  );
  
  // Enhanced Button Text with futuristic styling
  static const TextStyle buttonLarge = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: 1.2,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 4,
      ),
    ],
  );
  
  static const TextStyle buttonMedium = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: 1.0,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 3,
      ),
    ],
  );
  
  // Caption and Overline
  static const TextStyle caption = TextStyle(
    fontSize: 12,
    fontWeight: FontWeight.w400,
    color: NovaColors.textMuted,
    letterSpacing: 0.4,
    fontFamily: fontFamily,
  );
  
  static const TextStyle overline = TextStyle(
    fontSize: 10,
    fontWeight: FontWeight.w400,
    color: NovaColors.textMuted,
    letterSpacing: 1.5,
    fontFamily: fontFamily,
  );
  
  // Display Text (for large elements)
  static const TextStyle displayLarge = TextStyle(
    fontSize: 57,
    fontWeight: FontWeight.w400,
    color: NovaColors.textPrimary,
    letterSpacing: -0.25,
    fontFamily: fontFamily,
  );
  
  static const TextStyle displayMedium = TextStyle(
    fontSize: 45,
    fontWeight: FontWeight.w400,
    color: NovaColors.textPrimary,
    letterSpacing: 0,
    fontFamily: fontFamily,
  );
  
  static const TextStyle displaySmall = TextStyle(
    fontSize: 36,
    fontWeight: FontWeight.w400,
    color: NovaColors.textPrimary,
    letterSpacing: 0,
    fontFamily: fontFamily,
  );

  // Futuristic Special Text Styles
  static const TextStyle holographic = TextStyle(
    fontSize: 20,
    fontWeight: FontWeight.w700,
    color: NovaColors.textPrimary,
    letterSpacing: 2.0,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 15,
      ),
      Shadow(
        color: NovaColors.accentBlue,
        offset: Offset(0, 0),
        blurRadius: 30,
      ),
    ],
  );
  
  static const TextStyle neonGlow = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w600,
    color: NovaColors.textPrimary,
    letterSpacing: 1.5,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 20,
      ),
      Shadow(
        color: NovaColors.accentCyan,
        offset: Offset(0, 0),
        blurRadius: 40,
      ),
    ],
  );
  
  static const TextStyle quantumText = TextStyle(
    fontSize: 14,
    fontWeight: FontWeight.w500,
    color: NovaColors.accentGreen,
    letterSpacing: 0.8,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentGreen,
        offset: Offset(0, 0),
        blurRadius: 8,
      ),
    ],
  );
  
  static const TextStyle energyText = TextStyle(
    fontSize: 16,
    fontWeight: FontWeight.w600,
    color: NovaColors.accentOrange,
    letterSpacing: 1.0,
    fontFamily: fontFamily,
    shadows: [
      Shadow(
        color: NovaColors.accentOrange,
        offset: Offset(0, 0),
        blurRadius: 10,
      ),
    ],
  );

  // Alias text styles for backwards compatibility
  static const TextStyle headlineLarge = heading1;
  static const TextStyle headlineMedium = heading2;
  static const TextStyle headlineSmall = heading3;
  static const TextStyle titleMedium = heading4;
  static const TextStyle titleSmall = labelLarge;
  static const TextStyle bodyText1 = bodyLarge;
  static const TextStyle bodyText2 = bodyMedium;
}