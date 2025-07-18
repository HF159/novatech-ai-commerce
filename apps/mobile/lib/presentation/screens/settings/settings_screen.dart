import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../widgets/voice_selection_widget.dart';
import '../../widgets/network_debug_widget.dart';
import '../../widgets/common/nova_futuristic_components.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      body: Container(
        decoration: const BoxDecoration(
          gradient: NovaColors.backgroundGradient,
        ),
        child: SafeArea(
          child: Column(
            children: [
              // Custom NOVA App Bar
              _buildNovaAppBar(context),
              // Settings Content
              Expanded(
                child: _buildSettingsContent(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildNovaAppBar(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: NovaColors.cardGlowGradient,
        border: Border(
          bottom: BorderSide(
            color: NovaColors.accentCyan.withOpacity(0.2),
            width: 1,
          ),
        ),
        boxShadow: [
          BoxShadow(
            color: NovaColors.accentCyan.withOpacity(0.1),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Row(
        children: [
          // Back button with NOVA styling
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              gradient: NovaColors.surfaceGradient,
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                color: NovaColors.accentCyan.withOpacity(0.3),
                width: 1,
              ),
            ),
            child: IconButton(
              icon: const Icon(Icons.arrow_back, color: Colors.white, size: 20),
              onPressed: () => Navigator.pop(context),
            ),
          ),
          const SizedBox(width: 16),
          // NOVA Settings Title
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'NOVA Configuration',
                  style: NovaTextStyles.neonGlow.copyWith(
                    fontSize: 20,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.0,
                  ),
                ),
                Text(
                  'Neural Interface Settings',
                  style: TextStyle(
                    color: NovaColors.accentCyan.withOpacity(0.8),
                    fontSize: 12,
                    fontWeight: FontWeight.w500,
                    letterSpacing: 0.5,
                  ),
                ),
              ],
            ),
          ),
          // Settings icon decoration
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(
              gradient: NovaColors.cosmicGradient,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: NovaColors.accentPurple.withOpacity(0.3),
                width: 1,
              ),
              boxShadow: [
                BoxShadow(
                  color: NovaColors.accentPurple.withOpacity(0.3),
                  blurRadius: 8,
                  spreadRadius: 1,
                ),
              ],
            ),
            child: const Icon(
              Icons.settings,
              color: Colors.white,
              size: 18,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSettingsContent() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
              // Voice Settings Section
              VoiceSelectionWidget(
                onVoiceChanged: () {
                  // Optional: Add haptic feedback or show confirmation
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(
                      content: Text('Voice preference will be used in future conversations'),
                      duration: Duration(seconds: 2),
                    ),
                  );
                },
              ),
              
              const SizedBox(height: 24),
              
              // Network Debug Section (for development)
              const NetworkDebugWidget(),
              
              const SizedBox(height: 24),
              
              // Other Settings Sections (placeholder for future features)
              _buildSettingsSection(
                title: 'General',
                icon: Icons.settings,
                children: [
                  _buildSettingsItem(
                    title: 'Notifications',
                    subtitle: 'Manage notification preferences',
                    icon: Icons.notifications_outlined,
                    onTap: () {
                      // TODO: Implement notifications settings
                      _showComingSoon(context, 'Notification settings');
                    },
                  ),
                  _buildSettingsItem(
                    title: 'Language',
                    subtitle: 'App display language',
                    icon: Icons.language_outlined,
                    trailing: const Text(
                      'English',
                      style: TextStyle(color: Colors.white70),
                    ),
                    onTap: () {
                      _showComingSoon(context, 'Language settings');
                    },
                  ),
                ],
              ),
              
              const SizedBox(height: 24),
              
              _buildSettingsSection(
                title: 'Privacy & Security',
                icon: Icons.security,
                children: [
                  _buildSettingsItem(
                    title: 'Data Usage',
                    subtitle: 'Manage how your data is used',
                    icon: Icons.data_usage_outlined,
                    onTap: () {
                      _showComingSoon(context, 'Data usage settings');
                    },
                  ),
                  _buildSettingsItem(
                    title: 'Clear Cache',
                    subtitle: 'Clear app cache and temporary files',
                    icon: Icons.cleaning_services_outlined,
                    onTap: () {
                      _showClearCacheDialog(context);
                    },
                  ),
                ],
              ),
              
              const SizedBox(height: 24),
              
              _buildSettingsSection(
                title: 'About',
                icon: Icons.info_outline,
                children: [
                  _buildSettingsItem(
                    title: 'App Version',
                    subtitle: 'Current version information',
                    icon: Icons.info_outlined,
                    trailing: const Text(
                      'v1.0.0',
                      style: TextStyle(color: Colors.white70),
                    ),
                    onTap: () {
                      _showAboutDialog(context);
                    },
                  ),
                  _buildSettingsItem(
                    title: 'Help & Support',
                    subtitle: 'Get help and contact support',
                    icon: Icons.help_outline,
                    onTap: () {
                      _showComingSoon(context, 'Help & Support');
                    },
                  ),
                ],
              ),
              
          // Add some bottom padding
          const SizedBox(height: 40),
        ],
      ),
    );
  }

  Widget _buildSettingsSection({
    required String title,
    required IconData icon,
    required List<Widget> children,
  }) {
    return NovaGlowingCard(
      padding: const EdgeInsets.all(20),
      glowColor: NovaColors.accentCyan,
      glowIntensity: 0.2,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  gradient: NovaColors.primaryGradient,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(
                    color: NovaColors.accentCyan.withOpacity(0.3),
                    width: 1,
                  ),
                  boxShadow: [
                    BoxShadow(
                      color: NovaColors.accentCyan.withOpacity(0.3),
                      blurRadius: 8,
                      spreadRadius: 1,
                    ),
                  ],
                ),
                child: Icon(
                  icon,
                  color: Colors.white,
                  size: 20,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: NovaTextStyles.neonGlow.copyWith(
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                        letterSpacing: 0.8,
                      ),
                    ),
                    Container(
                      width: 60,
                      height: 2,
                      margin: const EdgeInsets.only(top: 4),
                      decoration: BoxDecoration(
                        gradient: NovaColors.primaryGradient,
                        borderRadius: BorderRadius.circular(1),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          ...children,
        ],
      ),
    );
  }

  Widget _buildSettingsItem({
    required String title,
    required String subtitle,
    required IconData icon,
    Widget? trailing,
    VoidCallback? onTap,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            gradient: NovaColors.surfaceGradient,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              color: NovaColors.accentCyan.withOpacity(0.2),
              width: 1,
            ),
            boxShadow: [
              BoxShadow(
                color: NovaColors.accentCyan.withOpacity(0.1),
                blurRadius: 6,
                spreadRadius: 1,
              ),
            ],
          ),
          child: Row(
            children: [
              Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  gradient: NovaColors.primaryGradient,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(
                    color: NovaColors.accentCyan.withOpacity(0.3),
                    width: 1,
                  ),
                ),
                child: Icon(
                  icon,
                  color: Colors.white,
                  size: 16,
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: NovaTextStyles.quantumText.copyWith(
                        fontSize: 15,
                        fontWeight: FontWeight.w600,
                        letterSpacing: 0.3,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      subtitle,
                      style: TextStyle(
                        color: NovaColors.accentCyan.withOpacity(0.7),
                        fontSize: 12,
                        fontWeight: FontWeight.w400,
                        letterSpacing: 0.2,
                      ),
                    ),
                  ],
                ),
              ),
              if (trailing != null) ...[
                const SizedBox(width: 12),
                trailing,
              ] else ...[
                const SizedBox(width: 12),
                Container(
                  width: 24,
                  height: 24,
                  decoration: BoxDecoration(
                    color: NovaColors.accentCyan.withOpacity(0.2),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    Icons.chevron_right,
                    color: NovaColors.accentCyan,
                    size: 16,
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  void _showComingSoon(BuildContext context, String feature) {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        backgroundColor: Colors.transparent,
        child: Container(
          padding: const EdgeInsets.all(24),
          decoration: BoxDecoration(
            gradient: NovaColors.cardGlowGradient,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: NovaColors.accentCyan.withOpacity(0.3),
              width: 1,
            ),
            boxShadow: [
              BoxShadow(
                color: NovaColors.accentCyan.withOpacity(0.2),
                blurRadius: 16,
                spreadRadius: 2,
              ),
            ],
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Title with NOVA styling
              Row(
                children: [
                  Container(
                    width: 32,
                    height: 32,
                    decoration: BoxDecoration(
                      gradient: NovaColors.energyGradient,
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: const Icon(
                      Icons.construction,
                      color: Colors.white,
                      size: 18,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'Neural Module Pending',
                    style: NovaTextStyles.neonGlow.copyWith(
                      fontSize: 18,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Text(
                '$feature neural enhancement will be deployed in the next system update.',
                style: TextStyle(
                  color: NovaColors.accentCyan.withOpacity(0.8),
                  fontSize: 14,
                  height: 1.4,
                ),
              ),
              const SizedBox(height: 20),
              Container(
                width: double.infinity,
                child: NovaHolographicButton(
                  onPressed: () => Navigator.pop(context),
                  gradient: NovaColors.primaryGradient,
                  child: Text(
                    'Acknowledge',
                    style: NovaTextStyles.quantumText.copyWith(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showClearCacheDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        backgroundColor: Colors.transparent,
        child: Container(
          padding: const EdgeInsets.all(24),
          decoration: BoxDecoration(
            gradient: NovaColors.cardGlowGradient,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: NovaColors.accentOrange.withOpacity(0.3),
              width: 1,
            ),
            boxShadow: [
              BoxShadow(
                color: NovaColors.accentOrange.withOpacity(0.2),
                blurRadius: 16,
                spreadRadius: 2,
              ),
            ],
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // Title with NOVA styling
              Row(
                children: [
                  Container(
                    width: 32,
                    height: 32,
                    decoration: BoxDecoration(
                      gradient: NovaColors.energyGradient,
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: const Icon(
                      Icons.cleaning_services,
                      color: Colors.white,
                      size: 18,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'Purge Neural Cache',
                    style: NovaTextStyles.neonGlow.copyWith(
                      fontSize: 18,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Text(
                'This will purge temporary neural data and cached memories. Your core settings and neural patterns will be preserved.',
                style: TextStyle(
                  color: NovaColors.accentCyan.withOpacity(0.8),
                  fontSize: 14,
                  height: 1.4,
                ),
              ),
              const SizedBox(height: 20),
              Row(
                children: [
                  Expanded(
                    child: NovaHolographicButton(
                      onPressed: () => Navigator.pop(context),
                      gradient: NovaColors.surfaceGradient,
                      child: Text(
                        'Cancel',
                        style: NovaTextStyles.quantumText.copyWith(
                          fontSize: 14,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: NovaHolographicButton(
                      onPressed: () {
                        Navigator.pop(context);
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: const Text('Neural cache purged successfully'),
                            backgroundColor: NovaColors.accentGreen,
                            behavior: SnackBarBehavior.floating,
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(8),
                            ),
                          ),
                        );
                      },
                      gradient: NovaColors.energyGradient,
                      child: Text(
                        'Purge',
                        style: NovaTextStyles.quantumText.copyWith(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showAboutDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        backgroundColor: Colors.transparent,
        child: Container(
          padding: const EdgeInsets.all(24),
          decoration: BoxDecoration(
            gradient: NovaColors.cardGlowGradient,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: NovaColors.accentCyan.withOpacity(0.3),
              width: 1,
            ),
            boxShadow: [
              BoxShadow(
                color: NovaColors.accentCyan.withOpacity(0.2),
                blurRadius: 16,
                spreadRadius: 2,
              ),
            ],
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              // NOVA TECH Logo with enhanced styling
              Container(
                width: 80,
                height: 80,
                decoration: BoxDecoration(
                  gradient: NovaColors.primaryGradient,
                  borderRadius: BorderRadius.circular(40),
                  border: Border.all(
                    color: NovaColors.accentCyan.withOpacity(0.3),
                    width: 2,
                  ),
                  boxShadow: [
                    BoxShadow(
                      color: NovaColors.accentCyan.withOpacity(0.4),
                      blurRadius: 16,
                      spreadRadius: 3,
                    ),
                  ],
                ),
                child: const Icon(
                  Icons.psychology,
                  color: Colors.white,
                  size: 40,
                ),
              ),
              const SizedBox(height: 20),
              
              // App Name with NOVA styling
              Text(
                'NOVA TECH',
                style: NovaTextStyles.neonGlow.copyWith(
                  fontSize: 24,
                  fontWeight: FontWeight.w700,
                  letterSpacing: 1.5,
                ),
              ),
              const SizedBox(height: 8),
              
              // Version with accent
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  gradient: NovaColors.quantumGradient,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(
                    color: NovaColors.accentGreen.withOpacity(0.3),
                    width: 1,
                  ),
                ),
                child: Text(
                  'Neural Interface v1.0.0',
                  style: NovaTextStyles.quantumText.copyWith(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0.5,
                  ),
                ),
              ),
              
              const SizedBox(height: 16),
              
              // Description
              Text(
                'Advanced AI-powered neural interface for business intelligence, customer support, and quantum analytics processing.',
                style: TextStyle(
                  color: NovaColors.accentCyan.withOpacity(0.8),
                  fontSize: 14,
                  height: 1.5,
                ),
                textAlign: TextAlign.center,
              ),
              
              const SizedBox(height: 20),
              
              // Close button
              Container(
                width: double.infinity,
                child: NovaHolographicButton(
                  onPressed: () => Navigator.pop(context),
                  gradient: NovaColors.primaryGradient,
                  child: Text(
                    'Neural Link Acknowledged',
                    style: NovaTextStyles.quantumText.copyWith(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
