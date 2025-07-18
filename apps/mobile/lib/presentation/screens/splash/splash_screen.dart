import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../app/router/route_names.dart';
import '../../providers/auth_provider.dart';
import '../../widgets/common/nova_futuristic_components.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    _initializeApp();
  }

  Future<void> _initializeApp() async {
    // Wait for a minimum splash duration
    await Future.delayed(const Duration(seconds: 2));
    
    if (!mounted) return;
    
    final authProvider = context.read<AuthProvider>();
    
    // Check authentication state and navigate accordingly
    if (authProvider.isFirstTime) {
      Navigator.of(context).pushReplacementNamed(RouteNames.onboarding);
    } else if (authProvider.isAuthenticated) {
      Navigator.of(context).pushReplacementNamed(RouteNames.main);
    } else {
      Navigator.of(context).pushReplacementNamed(RouteNames.login);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: NovaColors.backgroundGradient,
        ),
        child: Stack(
          children: [
            // Particle field background
            const NovaParticleField(
              width: double.infinity,
              height: double.infinity,
              particleCount: 150,
              particleColor: NovaColors.accentCyan,
            ),
            
            // Scanline effect
            const NovaScanlineEffect(
              intensity: 0.05,
              scanlineColor: NovaColors.accentCyan,
              child: SizedBox.expand(),
            ),
            
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  // Nova TECH Logo with intense glow
                  NovaGlowingCard(
                    width: 160,
                    height: 160,
                    padding: EdgeInsets.zero,
                    glowColor: NovaColors.accentCyan,
                    glowIntensity: 0.8,
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(16),
                      child: Image.asset(
                        'assets/images/nova_tech_logo.jpg',
                        fit: BoxFit.cover,
                      ),
                    ),
                  ),
            
            const SizedBox(height: 32),
            
                  // App Name with holographic effect
                  const NovaHolographicText(
                    text: 'NOVA TECH',
                    style: TextStyle(
                      fontSize: 42,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 2.0,
                    ),
                    glowColor: NovaColors.accentCyan,
                    glowIntensity: 1.0,
                  ),
            
            const SizedBox(height: 8),
            
                  // Subtitle with gradient effect
                  Text(
                    'Business Intelligence',
                    style: NovaTextStyles.bodyLarge.copyWith(
                      color: NovaColors.accentCyan,
                      fontSize: 20,
                      fontWeight: FontWeight.w600,
                      letterSpacing: 1.0,
                      shadows: [
                        Shadow(
                          color: NovaColors.accentCyan.withOpacity(0.5),
                          offset: const Offset(0, 0),
                          blurRadius: 10,
                        ),
                      ],
                    ),
                  ),
            
            const SizedBox(height: 64),
            
                  // Loading Indicator with glow
                  Container(
                    width: 50,
                    height: 50,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(25),
                      boxShadow: [
                        BoxShadow(
                          color: NovaColors.accentCyan.withOpacity(0.5),
                          blurRadius: 20,
                          spreadRadius: 2,
                        ),
                      ],
                    ),
                    child: const CircularProgressIndicator(
                      strokeWidth: 3,
                      valueColor: AlwaysStoppedAnimation<Color>(NovaColors.accentCyan),
                      backgroundColor: NovaColors.surfaceDark,
                    ),
                  ),
            
            const SizedBox(height: 16),
            
                  Text(
                    'Initializing AI Assistant...',
                    style: NovaTextStyles.bodyMedium.copyWith(
                      color: NovaColors.accentCyan.withOpacity(0.8),
                      fontSize: 16,
                      fontWeight: FontWeight.w500,
                      letterSpacing: 0.5,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}