import 'package:flutter/material.dart';
import '../../app/theme/nova_colors.dart';
import '../../app/theme/nova_text_styles.dart';
import '../../data/models/voice_model.dart';
import '../../data/services/voice_settings_service.dart';

/// Widget for selecting voice preferences in settings
class VoiceSelectionWidget extends StatefulWidget {
  final VoidCallback? onVoiceChanged;

  const VoiceSelectionWidget({
    super.key,
    this.onVoiceChanged,
  });

  @override
  State<VoiceSelectionWidget> createState() => _VoiceSelectionWidgetState();
}

class _VoiceSelectionWidgetState extends State<VoiceSelectionWidget> {
  final VoiceSettingsService _voiceService = VoiceSettingsService();
  
  VoicesResponse? _voicesResponse;
  String? _selectedVoiceId;
  bool _isLoading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadVoiceData();
  }

  Future<void> _loadVoiceData() async {
    try {
      setState(() {
        _isLoading = true;
        _error = null;
      });

      // Load voices and current selection in parallel
      final futures = await Future.wait([
        _voiceService.getAvailableVoices(),
        _voiceService.getSelectedVoiceId(),
      ]);

      final voicesResponse = futures[0] as VoicesResponse;
      final selectedId = futures[1] as String;

      setState(() {
        _voicesResponse = voicesResponse;
        _selectedVoiceId = selectedId;
        _isLoading = false;
      });

    } catch (e) {
      setState(() {
        _error = 'Failed to load voice options: ${e.toString()}';
        _isLoading = false;
      });
    }
  }

  Future<void> _selectVoice(String voiceId) async {
    try {
      setState(() {
        _selectedVoiceId = voiceId;
      });

      await _voiceService.setSelectedVoiceId(voiceId);
      
      // Notify parent about voice change
      widget.onVoiceChanged?.call();

      // Show feedback
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const Icon(Icons.check_circle, color: Colors.white),
                const SizedBox(width: 8),
                Text('Voice updated to ${_getVoiceName(voiceId)}'),
              ],
            ),
            backgroundColor: NovaColors.successGreen,
            duration: const Duration(seconds: 2),
          ),
        );
      }

    } catch (e) {
      // Revert UI state on error
      final oldSelection = await _voiceService.getSelectedVoiceId();
      setState(() {
        _selectedVoiceId = oldSelection;
      });

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to update voice: ${e.toString()}'),
            backgroundColor: NovaColors.errorRed,
            duration: const Duration(seconds: 3),
          ),
        );
      }
    }
  }

  String _getVoiceName(String voiceId) {
    final voice = _voicesResponse?.getVoiceById(voiceId);
    return voice?.name ?? voiceId;
  }

  Widget _buildVoiceOption(VoiceModel voice) {
    final isSelected = _selectedVoiceId == voice.id;
    final isRecommended = _voicesResponse?.recommendedVoices.containsValue(voice.id) ?? false;

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: isSelected 
            ? const Color(0xFF10A37F).withOpacity(0.1)
            : const Color(0xFF21262D),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: isSelected 
              ? const Color(0xFF10A37F)
              : Colors.white.withOpacity(0.1),
          width: isSelected ? 2 : 1,
        ),
      ),
      child: InkWell(
        onTap: () => _selectVoice(voice.id),
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              // Voice icon
              Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  color: isSelected 
                      ? const Color(0xFF10A37F)
                      : const Color(0xFF2F3349),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Icon(
                  Icons.record_voice_over,
                  color: Colors.white,
                  size: 20,
                ),
              ),
              
              const SizedBox(width: 16),
              
              // Voice details
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Text(
                          voice.name,
                          style: NovaTextStyles.bodyMedium.copyWith(
                            color: Colors.white,
                            fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
                          ),
                        ),
                        if (isRecommended) ...[ 
                          const SizedBox(width: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                            decoration: BoxDecoration(
                              color: const Color(0xFF10A37F).withOpacity(0.2),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(
                              'RECOMMENDED',
                              style: NovaTextStyles.caption.copyWith(
                                color: const Color(0xFF10A37F),
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ),
                        ],
                      ],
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
              
              // Selection indicator
              if (isSelected)
                Container(
                  width: 24,
                  height: 24,
                  decoration: BoxDecoration(
                    color: const Color(0xFF10A37F),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.check,
                    color: Colors.white,
                    size: 16,
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildRecommendations() {
    if (_voicesResponse?.recommendedVoices.isEmpty ?? true) return const SizedBox();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Quick Recommendations',
          style: NovaTextStyles.bodyMedium.copyWith(
            color: Colors.white,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: _voicesResponse!.recommendedVoices.entries.map((entry) {
            final category = entry.key;
            final voiceId = entry.value;
            final voice = _voicesResponse!.getVoiceById(voiceId);
            
            if (voice == null) return const SizedBox();
            
            return InkWell(
              onTap: () => _selectVoice(voiceId),
              borderRadius: BorderRadius.circular(20),
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                decoration: BoxDecoration(
                  color: _selectedVoiceId == voiceId
                      ? const Color(0xFF10A37F)
                      : const Color(0xFF2F3349),
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(
                    color: _selectedVoiceId == voiceId
                        ? const Color(0xFF10A37F)
                        : Colors.white.withOpacity(0.2),
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(
                      _getCategoryIcon(category),
                      size: 16,
                      color: Colors.white,
                    ),
                    const SizedBox(width: 6),
                    Text(
                      '${_capitalizeFirst(category)} (${voice.name})',
                      style: NovaTextStyles.bodySmall.copyWith(
                        color: Colors.white,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ],
                ),
              ),
            );
          }).toList(),
        ),
        const SizedBox(height: 24),
      ],
    );
  }

  IconData _getCategoryIcon(String category) {
    switch (category.toLowerCase()) {
      case 'business':
        return Icons.business;
      case 'friendly':
        return Icons.mood;
      case 'professional':
        return Icons.work;
      default:
        return Icons.person;
    }
  }

  String _capitalizeFirst(String text) {
    return text.isEmpty ? text : text[0].toUpperCase() + text.substring(1);
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: const Color(0xFF161B22),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: Colors.white.withOpacity(0.1),
          width: 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Row(
            children: [
              Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  color: const Color(0xFF10A37F).withOpacity(0.2),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Icon(
                  Icons.voice_over_off,
                  color: Color(0xFF10A37F),
                  size: 18,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Voice Selection',
                      style: NovaTextStyles.headlineSmall.copyWith(
                        color: Colors.white,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    Text(
                      'Choose your preferred AI voice',
                      style: NovaTextStyles.bodySmall.copyWith(
                        color: Colors.white.withOpacity(0.7),
                      ),
                    ),
                  ],
                ),
              ),
              if (_isLoading)
                const SizedBox(
                  width: 20,
                  height: 20,
                  child: CircularProgressIndicator(
                    strokeWidth: 2,
                    valueColor: AlwaysStoppedAnimation<Color>(Color(0xFF10A37F)),
                  ),
                ),
            ],
          ),
          
          const SizedBox(height: 24),
          
          // Content
          if (_isLoading)
            const Center(
              child: Padding(
                padding: EdgeInsets.all(20),
                child: Column(
                  children: [
                    CircularProgressIndicator(
                      valueColor: AlwaysStoppedAnimation<Color>(Color(0xFF10A37F)),
                    ),
                    SizedBox(height: 16),
                    Text(
                      'Loading available voices...',
                      style: TextStyle(color: Colors.white70),
                    ),
                  ],
                ),
              ),
            )
          else if (_error != null)
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: NovaColors.errorRed.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(
                  color: NovaColors.errorRed.withOpacity(0.3),
                ),
              ),
              child: Column(
                children: [
                  Row(
                    children: [
                      Icon(Icons.error_outline, color: NovaColors.errorRed),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          _error!,
                          style: NovaTextStyles.bodySmall.copyWith(
                            color: NovaColors.errorRed,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton.icon(
                      onPressed: _loadVoiceData,
                      icon: const Icon(Icons.refresh),
                      label: const Text('Retry'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFF10A37F),
                        foregroundColor: Colors.white,
                      ),
                    ),
                  ),
                ],
              ),
            )
          else if (_voicesResponse != null) ...[
            // Quick recommendations
            _buildRecommendations(),
            
            // Voice options list
            Text(
              'All Available Voices',
              style: NovaTextStyles.bodyMedium.copyWith(
                color: Colors.white,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 12),
            
            ...(_voicesResponse!.voices.map(_buildVoiceOption)),
            
            // Refresh button
            const SizedBox(height: 16),
            Center(
              child: TextButton.icon(
                onPressed: () => _loadVoiceData(),
                icon: const Icon(Icons.refresh, size: 16),
                label: const Text('Refresh Voices'),
                style: TextButton.styleFrom(
                  foregroundColor: const Color(0xFF10A37F),
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}