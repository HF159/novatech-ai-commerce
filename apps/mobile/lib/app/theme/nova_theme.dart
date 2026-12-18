import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'nova_colors.dart';
import 'nova_text_styles.dart';

class NovaTheme {
  static ThemeData get darkTheme => ThemeData(
    brightness: Brightness.dark,
    primaryColor: NovaColors.primaryBlue,
    primaryColorDark: NovaColors.primaryBlueDark,
    primaryColorLight: NovaColors.primaryBlueLight,
    scaffoldBackgroundColor: NovaColors.backgroundDark,
    canvasColor: NovaColors.backgroundDark,
    cardColor: NovaColors.surfaceDark,
    dividerColor: NovaColors.surfaceLight,
    highlightColor: NovaColors.primaryBlue.withOpacity(0.2),
    splashColor: NovaColors.primaryBlue.withOpacity(0.1),
    unselectedWidgetColor: NovaColors.textMuted,
    disabledColor: NovaColors.textMuted.withOpacity(0.6),
    focusColor: NovaColors.primaryBlue.withOpacity(0.3),
    hoverColor: NovaColors.primaryBlue.withOpacity(0.1),
    fontFamily: NovaTextStyles.fontFamily,
    
    // Color Scheme
    colorScheme: const ColorScheme.dark(
      brightness: Brightness.dark,
      primary: NovaColors.primaryBlue,
      onPrimary: NovaColors.textPrimary,
      primaryContainer: NovaColors.primaryBlueDark,
      onPrimaryContainer: NovaColors.textPrimary,
      secondary: NovaColors.accentCyan,
      onSecondary: NovaColors.backgroundDark,
      secondaryContainer: NovaColors.accentBlue,
      onSecondaryContainer: NovaColors.textPrimary,
      tertiary: NovaColors.accentPurple,
      onTertiary: NovaColors.textPrimary,
      error: NovaColors.errorRed,
      onError: NovaColors.textPrimary,
      errorContainer: Color(0x33EF4444), // NovaColors.errorRed with 20% opacity
      onErrorContainer: NovaColors.errorRed,
      background: NovaColors.backgroundDark,
      onBackground: NovaColors.textPrimary,
      surface: NovaColors.surfaceDark,
      onSurface: NovaColors.textPrimary,
      surfaceVariant: NovaColors.surfaceLight,
      onSurfaceVariant: NovaColors.textSecondary,
      outline: NovaColors.textMuted,
      outlineVariant: NovaColors.surfaceLight,
      shadow: Color(0x4D000000), // Black with 30% opacity
      scrim: Color(0xCC000000), // Black with 80% opacity
      inverseSurface: NovaColors.textPrimary,
      onInverseSurface: NovaColors.backgroundDark,
      inversePrimary: NovaColors.primaryBlueLight,
      surfaceTint: NovaColors.primaryBlue,
    ),
    
    // Text Theme
    textTheme: const TextTheme(
      displayLarge: NovaTextStyles.displayLarge,
      displayMedium: NovaTextStyles.displayMedium,
      displaySmall: NovaTextStyles.displaySmall,
      headlineLarge: NovaTextStyles.heading1,
      headlineMedium: NovaTextStyles.heading2,
      headlineSmall: NovaTextStyles.heading3,
      titleLarge: NovaTextStyles.heading4,
      titleMedium: NovaTextStyles.labelLarge,
      titleSmall: NovaTextStyles.labelMedium,
      bodyLarge: NovaTextStyles.bodyLarge,
      bodyMedium: NovaTextStyles.bodyMedium,
      bodySmall: NovaTextStyles.bodySmall,
      labelLarge: NovaTextStyles.labelLarge,
      labelMedium: NovaTextStyles.labelMedium,
      labelSmall: NovaTextStyles.labelSmall,
    ),
    
    // App Bar Theme
    appBarTheme: const AppBarTheme(
      backgroundColor: NovaColors.surfaceDark,
      foregroundColor: NovaColors.textPrimary,
      elevation: 0,
      centerTitle: false,
      titleTextStyle: NovaTextStyles.heading3,
      iconTheme: IconThemeData(
        color: NovaColors.textPrimary,
        size: 24,
      ),
      actionsIconTheme: IconThemeData(
        color: NovaColors.textPrimary,
        size: 24,
      ),
      systemOverlayStyle: SystemUiOverlayStyle(
        statusBarColor: Colors.transparent,
        statusBarIconBrightness: Brightness.light,
        statusBarBrightness: Brightness.dark,
      ),
    ),
    
    // Card Theme
    cardTheme: CardThemeData(
      color: NovaColors.surfaceDark,
      shadowColor: Color(0x4D000000), // Black with 30% opacity
      elevation: 8,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      clipBehavior: Clip.antiAlias,
      margin: const EdgeInsets.all(8),
    ),
    
    // Button Themes
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: NovaColors.primaryBlue,
        foregroundColor: NovaColors.textPrimary,
        disabledBackgroundColor: NovaColors.textMuted.withOpacity(0.2),
        disabledForegroundColor: NovaColors.textMuted,
        elevation: 4,
        shadowColor: Colors.black.withOpacity(0.3),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
        ),
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
        textStyle: NovaTextStyles.buttonMedium,
      ),
    ),
    
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: NovaColors.primaryBlue,
        disabledForegroundColor: NovaColors.textMuted,
        side: const BorderSide(color: NovaColors.primaryBlue, width: 2),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
        ),
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
        textStyle: NovaTextStyles.buttonMedium,
      ),
    ),
    
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: NovaColors.primaryBlue,
        disabledForegroundColor: NovaColors.textMuted,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(8),
        ),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        textStyle: NovaTextStyles.buttonMedium,
      ),
    ),
    
    // Floating Action Button Theme
    floatingActionButtonTheme: const FloatingActionButtonThemeData(
      backgroundColor: NovaColors.primaryBlue,
      foregroundColor: NovaColors.textPrimary,
      elevation: 8,
      focusElevation: 12,
      hoverElevation: 10,
      highlightElevation: 16,
      shape: CircleBorder(),
    ),
    
    // Input Decoration Theme
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: NovaColors.surfaceLight,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: NovaColors.surfaceLight),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: NovaColors.surfaceLight),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: NovaColors.primaryBlue, width: 2),
      ),
      errorBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: NovaColors.errorRed, width: 2),
      ),
      focusedErrorBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: NovaColors.errorRed, width: 2),
      ),
      labelStyle: NovaTextStyles.bodyMedium,
      hintStyle: NovaTextStyles.bodyMedium.copyWith(
        color: NovaColors.textMuted,
      ),
      errorStyle: NovaTextStyles.bodySmall.copyWith(
        color: NovaColors.errorRed,
      ),
      helperStyle: NovaTextStyles.bodySmall,
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
    ),
    
    // Switch Theme
    switchTheme: SwitchThemeData(
      thumbColor: MaterialStateProperty.resolveWith((states) {
        if (states.contains(MaterialState.selected)) {
          return NovaColors.textPrimary;
        }
        return NovaColors.textMuted;
      }),
      trackColor: MaterialStateProperty.resolveWith((states) {
        if (states.contains(MaterialState.selected)) {
          return NovaColors.primaryBlue;
        }
        return NovaColors.surfaceLight;
      }),
    ),
    
    // Bottom Navigation Bar Theme
    bottomNavigationBarTheme: const BottomNavigationBarThemeData(
      backgroundColor: NovaColors.surfaceDark,
      selectedItemColor: NovaColors.primaryBlue,
      unselectedItemColor: NovaColors.textMuted,
      type: BottomNavigationBarType.fixed,
      elevation: 8,
      showSelectedLabels: true,
      showUnselectedLabels: true,
      selectedLabelStyle: NovaTextStyles.labelSmall,
      unselectedLabelStyle: NovaTextStyles.labelSmall,
    ),
    
    // Tab Bar Theme
    tabBarTheme: const TabBarThemeData(
      labelColor: NovaColors.primaryBlue,
      unselectedLabelColor: NovaColors.textMuted,
      labelStyle: NovaTextStyles.labelLarge,
      unselectedLabelStyle: NovaTextStyles.labelMedium,
      indicator: UnderlineTabIndicator(
        borderSide: BorderSide(color: NovaColors.primaryBlue, width: 3),
      ),
    ),
    
    // Dialog Theme
    dialogTheme: DialogThemeData(
      backgroundColor: NovaColors.surfaceDark,
      elevation: 16,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      titleTextStyle: NovaTextStyles.heading3,
      contentTextStyle: NovaTextStyles.bodyMedium,
    ),
    
    // Snack Bar Theme
    snackBarTheme: SnackBarThemeData(
      backgroundColor: NovaColors.surfaceLight,
      contentTextStyle: NovaTextStyles.bodyMedium,
      actionTextColor: NovaColors.primaryBlue,
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(8),
      ),
    ),
    
    // Progress Indicator Theme
    progressIndicatorTheme: const ProgressIndicatorThemeData(
      color: NovaColors.primaryBlue,
      linearTrackColor: NovaColors.surfaceLight,
      circularTrackColor: NovaColors.surfaceLight,
    ),
    
    // Slider Theme
    sliderTheme: SliderThemeData(
      activeTrackColor: NovaColors.primaryBlue,
      inactiveTrackColor: NovaColors.surfaceLight,
      thumbColor: NovaColors.primaryBlue,
      overlayColor: NovaColors.primaryBlue.withOpacity(0.2),
      valueIndicatorColor: NovaColors.primaryBlue,
      valueIndicatorTextStyle: NovaTextStyles.bodySmall,
    ),
    
    // Chip Theme
    chipTheme: ChipThemeData(
      backgroundColor: NovaColors.surfaceLight,
      selectedColor: NovaColors.primaryBlue,
      disabledColor: NovaColors.textMuted.withOpacity(0.2),
      labelStyle: NovaTextStyles.bodySmall,
      secondaryLabelStyle: NovaTextStyles.bodySmall,
      brightness: Brightness.dark,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
    ),
    
    // Divider Theme
    dividerTheme: const DividerThemeData(
      color: NovaColors.surfaceLight,
      thickness: 1,
      space: 1,
    ),
    
    // Icon Theme
    iconTheme: const IconThemeData(
      color: NovaColors.textPrimary,
      size: 24,
    ),
    
    primaryIconTheme: const IconThemeData(
      color: NovaColors.textPrimary,
      size: 24,
    ),
  );
  
  // Helper method to get text theme with custom colors
  static TextTheme getTextTheme({Color? primaryColor, Color? secondaryColor}) {
    return NovaTheme.darkTheme.textTheme.copyWith(
      headlineLarge: NovaTextStyles.heading1.copyWith(color: primaryColor),
      headlineMedium: NovaTextStyles.heading2.copyWith(color: primaryColor),
      bodyLarge: NovaTextStyles.bodyLarge.copyWith(color: secondaryColor),
      bodyMedium: NovaTextStyles.bodyMedium.copyWith(color: secondaryColor),
    );
  }
}