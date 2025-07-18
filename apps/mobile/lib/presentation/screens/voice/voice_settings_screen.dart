import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../data/services/voice_settings_service.dart';
import '../../../data/models/voice_model.dart';

class VoiceSettingsScreen extends StatefulWidget {
  const VoiceSettingsScreen({super.key});

  @override
  State<VoiceSettingsScreen> createState() => _VoiceSettingsScreenState();
}

class _VoiceSettingsScreenState extends State<VoiceSettingsScreen> {
  final VoiceSettingsService _voiceSettingsService = VoiceSettingsService();
  
  List<VoiceModel> _availableVoices = [];
  String _selectedVoiceId = 'alloy';
  bool _isLoading = true;
  bool _isTestingVoice = false;
  
  @override
  void initState() {
    super.initState();
    _loadSettings();
  }

  Future<void> _loadSettings() async {
    try {
      final selectedVoice = await _voiceSettingsService.getSelectedVoiceId();
      final voicesResponse = await _voiceSettingsService.getAvailableVoices();
      
      setState(() {
        _selectedVoiceId = selectedVoice;
        _availableVoices = voicesResponse.voices;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to load voice settings: $e'),
            backgroundColor: NovaColors.errorRed,
          ),
        );
      }
    }
  }

  Future<void> _selectVoice(String voiceId) async {
    try {
      await _voiceSettingsService.setSelectedVoiceId(voiceId);
      setState(() {
        _selectedVoiceId = voiceId;
      });
      
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Voice updated successfully'),
            backgroundColor: NovaColors.accentGreen,
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to update voice: $e'),
            backgroundColor: NovaColors.errorRed,
          ),
        );
      }
    }
  }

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
              // Custom App Bar
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  gradient: NovaColors.cardGlowGradient,
                  border: Border(
                    bottom: BorderSide(
                      color: NovaColors.accentCyan.withOpacity(0.2),
                      width: 1,
                    ),
                  ),
                ),
                child: Row(
                  children: [
                    IconButton(
                      icon: const Icon(Icons.arrow_back, color: Colors.white),
                      onPressed: () => Navigator.pop(context, true),
                    ),
                    const SizedBox(width: 12),
                    Container(
                      width: 40,
                      height: 40,
                      decoration: BoxDecoration(
                        gradient: NovaColors.primaryGradient,
                        borderRadius: BorderRadius.circular(20),
                        boxShadow: [
                          BoxShadow(
                            color: NovaColors.accentGreen.withOpacity(0.2),
                            blurRadius: 6,
                            spreadRadius: 0,
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.settings_voice,
                        color: Colors.white,
                        size: 20,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Voice Settings',
                            style: NovaTextStyles.neonGlow.copyWith(
                              fontSize: 20,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          Text(
                            'Configure your AI assistant voice',
                            style: TextStyle(
                              color: NovaColors.accentGreen.withOpacity(0.8),
                              fontSize: 12,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              
              // Settings Content
              Expanded(
                child: _isLoading
                    ? Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            CircularProgressIndicator(
                              valueColor: AlwaysStoppedAnimation<Color>(
                                NovaColors.accentGreen,
                              ),
                            ),
                            const SizedBox(height: 16),
                            Text(
                              'Loading voice settings...',
                              style: NovaTextStyles.bodyMedium.copyWith(
                                color: Colors.white70,
                              ),
                            ),
                          ],
                        ),
                      )
                    : ListView(
                        padding: const EdgeInsets.all(20),
                        children: [
                          // Voice Selection Section
                          _buildSectionHeader('Voice Selection'),
                          const SizedBox(height: 16),
                          
                          if (_availableVoices.isEmpty)
                            _buildNoVoicesCard()
                          else
                            ..._availableVoices.map((voice) => _buildVoiceCard(voice)),
                          
                          const SizedBox(height: 32),
                          
                          // Additional Settings
                          _buildSectionHeader('Additional Settings'),
                          const SizedBox(height: 16),
                          
                          _buildSettingsCard(
                            'Speech Rate',
                            'Adjust how fast the AI speaks',
                            Icons.speed,
                            widget: Slider(
                              value: 1.0,
                              min: 0.5,
                              max: 2.0,
                              divisions: 6,
                              activeColor: NovaColors.accentGreen,
                              onChanged: (value) {
                                // TODO: Implement speech rate adjustment
                              },
                            ),
                          ),
                          
                          const SizedBox(height: 16),
                          
                          _buildSettingsCard(
                            'Voice Volume',
                            'Adjust the voice output volume',
                            Icons.volume_up,
                            widget: Slider(
                              value: 0.8,
                              min: 0.0,
                              max: 1.0,
                              divisions: 10,
                              activeColor: NovaColors.accentGreen,
                              onChanged: (value) {
                                // TODO: Implement volume adjustment
                              },
                            ),
                          ),
                        ],
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSectionHeader(String title) {
    return Row(
      children: [
        Container(
          width: 4,
          height: 20,
          decoration: BoxDecoration(
            gradient: NovaColors.primaryGradient,
            borderRadius: BorderRadius.circular(2),
          ),
        ),
        const SizedBox(width: 12),
        Text(
          title,
          style: NovaTextStyles.heading3.copyWith(
            color: Colors.white,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }

  Widget _buildVoiceCard(VoiceModel voice) {
    final isSelected = voice.id == _selectedVoiceId;
    
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        gradient: isSelected ? NovaColors.quantumGradient : NovaColors.cardGlowGradient,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: isSelected
              ? NovaColors.accentGreen.withOpacity(0.3)
              : NovaColors.accentGreen.withOpacity(0.1),
          width: 1,
        ),
        boxShadow: [
          BoxShadow(
            color: isSelected
                ? NovaColors.accentGreen.withOpacity(0.1)
                : NovaColors.accentGreen.withOpacity(0.05),
            blurRadius: 6,
            spreadRadius: 0,
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: () => _selectVoice(voice.id),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    gradient: isSelected
                        ? NovaColors.energyGradient
                        : NovaColors.primaryGradient,
                    borderRadius: BorderRadius.circular(24),
                    border: Border.all(
                      color: Colors.white.withOpacity(0.2),
                      width: 1,
                    ),
                  ),
                  child: Icon(
                    isSelected ? Icons.check_circle : Icons.record_voice_over,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        voice.name,
                        style: NovaTextStyles.bodyLarge.copyWith(
                          color: Colors.white,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        voice.description,
                        style: NovaTextStyles.bodySmall.copyWith(
                          color: Colors.white.withOpacity(0.7),
                        ),
                      ),
                    ],
                  ),
                ),
                if (isSelected)
                  Icon(
                    Icons.check_circle,
                    color: NovaColors.accentGreen,
                    size: 24,
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildNoVoicesCard() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: NovaColors.cardGlowGradient,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: NovaColors.accentCyan.withOpacity(0.2),
          width: 1,
        ),
      ),
      child: Column(
        children: [
          Icon(
            Icons.voice_over_off,
            size: 48,
            color: Colors.white.withOpacity(0.5),
          ),
          const SizedBox(height: 16),
          Text(
            'No voices available',
            style: NovaTextStyles.bodyLarge.copyWith(
              color: Colors.white.withOpacity(0.8),
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Check your internet connection and try again',
            style: NovaTextStyles.bodySmall.copyWith(
              color: Colors.white.withOpacity(0.6),
            ),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildSettingsCard(String title, String description, IconData icon, {Widget? widget}) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: NovaColors.cardGlowGradient,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: NovaColors.accentCyan.withOpacity(0.2),
          width: 1,
        ),
      ),
      child: Column(
        children: [
          Row(
            children: [
              Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  gradient: NovaColors.primaryGradient,
                  borderRadius: BorderRadius.circular(20),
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
                      style: NovaTextStyles.bodyLarge.copyWith(
                        color: Colors.white,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      description,
                      style: NovaTextStyles.bodySmall.copyWith(
                        color: Colors.white.withOpacity(0.7),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          if (widget != null) ...[
            const SizedBox(height: 16),
            widget,
          ],
        ],
      ),
    );
  }
}
