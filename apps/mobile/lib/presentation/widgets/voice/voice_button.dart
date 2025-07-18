import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:provider/provider.dart';
import '../../../app/theme/nova_colors.dart';
import '../../providers/voice_provider.dart';
import '../../providers/audio_provider.dart';

/// Central voice button component with Nova TECH styling and animations
/// This is the main interaction point for voice input in the app
class VoiceButton extends StatefulWidget {
  final double size;
  final VoidCallback? onTap;
  final VoidCallback? onLongPress;
  final bool enabled;
  final String? tooltip;

  const VoiceButton({
    super.key,
    this.size = 120.0,
    this.onTap,
    this.onLongPress,
    this.enabled = true,
    this.tooltip,
  });

  @override
  State<VoiceButton> createState() => _VoiceButtonState();
}

class _VoiceButtonState extends State<VoiceButton>
    with TickerProviderStateMixin {
  late AnimationController _pulseController;
  late AnimationController _glowController;
  late AnimationController _waveController;
  late Animation<double> _pulseAnimation;
  late Animation<double> _glowAnimation;
  late Animation<double> _waveAnimation;

  @override
  void initState() {
    super.initState();
    _initializeAnimations();
  }

  void _initializeAnimations() {
    // Pulse animation for idle state
    _pulseController = AnimationController(
      duration: const Duration(seconds: 2),
      vsync: this,
    );
    _pulseAnimation = Tween<double>(
      begin: 1.0,
      end: 1.05,
    ).animate(CurvedAnimation(
      parent: _pulseController,
      curve: Curves.easeInOut,
    ));

    // Glow animation for active state
    _glowController = AnimationController(
      duration: const Duration(milliseconds: 800),
      vsync: this,
    );
    _glowAnimation = Tween<double>(
      begin: 0.0,
      end: 1.0,
    ).animate(CurvedAnimation(
      parent: _glowController,
      curve: Curves.easeInOut,
    ));

    // Wave animation for recording state
    _waveController = AnimationController(
      duration: const Duration(seconds: 1),
      vsync: this,
    );
    _waveAnimation = Tween<double>(
      begin: 0.0,
      end: 1.0,
    ).animate(CurvedAnimation(
      parent: _waveController,
      curve: Curves.easeInOut,
    ));

    // Start idle pulse animation
    _pulseController.repeat(reverse: true);
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _glowController.dispose();
    _waveController.dispose();
    super.dispose();
  }

  void _handleStateChange(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        _pulseController.repeat(reverse: true);
        _glowController.reset();
        _waveController.reset();
        break;
      case VoiceState.listening:
        _pulseController.stop();
        _glowController.forward();
        _waveController.repeat();
        break;
      case VoiceState.processing:
        _pulseController.stop();
        _glowController.forward();
        _waveController.stop();
        break;
      case VoiceState.speaking:
        _pulseController.stop();
        _glowController.forward();
        _waveController.repeat();
        break;
      case VoiceState.error:
        _pulseController.stop();
        _glowController.reset();
        _waveController.stop();
        break;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Consumer2<VoiceProvider, AudioProvider>(
      builder: (context, voiceProvider, audioProvider, child) {
        // Update animations based on voice state
        WidgetsBinding.instance.addPostFrameCallback((_) {
          _handleStateChange(voiceProvider.state);
        });

        return GestureDetector(
          onTap: widget.enabled ? _handleTap : null,
          onLongPress: widget.enabled ? _handleLongPress : null,
          child: Tooltip(
            message: widget.tooltip ?? _getTooltipMessage(voiceProvider.state),
            child: AnimatedBuilder(
              animation: Listenable.merge([
                _pulseAnimation,
                _glowAnimation,
                _waveAnimation,
              ]),
              builder: (context, child) {
                return Transform.scale(
                  scale: voiceProvider.state == VoiceState.idle
                      ? _pulseAnimation.value
                      : 1.0,
                  child: Container(
                    width: widget.size,
                    height: widget.size,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: _getGradient(voiceProvider.state),
                      boxShadow: _getShadows(voiceProvider.state),
                    ),
                    child: Stack(
                      alignment: Alignment.center,
                      children: [
                        // Background glow effect
                        if (voiceProvider.state != VoiceState.idle)
                          Positioned.fill(
                            child: Container(
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                gradient: RadialGradient(
                                  colors: [
                                    _getActiveColor(voiceProvider.state)
                                        .withOpacity(0.3 * _glowAnimation.value),
                                    Colors.transparent,
                                  ],
                                ),
                              ),
                            ),
                          ),
                        
                        // Wave animation for listening/speaking
                        if (_shouldShowWaves(voiceProvider.state))
                          ...List.generate(3, (index) {
                            return Positioned.fill(
                              child: Transform.scale(
                                scale: 1.0 + (index * 0.2) + (_waveAnimation.value * 0.3),
                                child: Container(
                                  decoration: BoxDecoration(
                                    shape: BoxShape.circle,
                                    border: Border.all(
                                      color: _getActiveColor(voiceProvider.state)
                                          .withOpacity(0.3 - (index * 0.1)),
                                      width: 2.0,
                                    ),
                                  ),
                                ),
                              ),
                            );
                          }),

                        // Main icon
                        Icon(
                          _getIcon(voiceProvider.state),
                          size: widget.size * 0.4,
                          color: _getIconColor(voiceProvider.state),
                        ),

                        // Processing indicator
                        if (voiceProvider.state == VoiceState.processing)
                          Positioned.fill(
                            child: CircularProgressIndicator(
                              strokeWidth: 3.0,
                              valueColor: AlwaysStoppedAnimation<Color>(
                                NovaColors.accentBlue,
                              ),
                            ),
                          ),

                        // Error indicator
                        if (voiceProvider.state == VoiceState.error)
                          Positioned(
                            top: 0,
                            right: 0,
                            child: Container(
                              width: 24,
                              height: 24,
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                color: NovaColors.errorRed,
                                border: Border.all(
                                  color: Colors.white,
                                  width: 2,
                                ),
                              ),
                              child: const Icon(
                                Icons.error_outline,
                                size: 16,
                                color: Colors.white,
                              ),
                            ),
                          ),
                      ],
                    ),
                  ),
                );
              },
            ),
          ),
        );
      },
    );
  }

  void _handleTap() {
    final voiceProvider = Provider.of<VoiceProvider>(context, listen: false);
    
    if (widget.onTap != null) {
      widget.onTap!();
    } else {
      // Default behavior: toggle voice recording
      if (voiceProvider.state == VoiceState.idle) {
        voiceProvider.startListening();
      } else if (voiceProvider.state == VoiceState.listening) {
        voiceProvider.stopListening();
      }
    }
  }

  void _handleLongPress() {
    final voiceProvider = Provider.of<VoiceProvider>(context, listen: false);
    
    if (widget.onLongPress != null) {
      widget.onLongPress!();
    } else {
      // Default behavior: continuous recording
      voiceProvider.startContinuousListening();
    }
  }

  String _getTooltipMessage(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return 'Tap to speak, hold for continuous recording';
      case VoiceState.listening:
        return 'Listening... Tap to stop';
      case VoiceState.processing:
        return 'Processing your request...';
      case VoiceState.speaking:
        return 'Nova AI is responding...';
      case VoiceState.error:
        return 'Error occurred. Tap to try again';
    }
  }

  IconData _getIcon(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return Icons.mic;
      case VoiceState.listening:
        return Icons.mic;
      case VoiceState.processing:
        return Icons.hourglass_empty;
      case VoiceState.speaking:
        return Icons.volume_up;
      case VoiceState.error:
        return Icons.mic_off;
    }
  }

  Color _getIconColor(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return Colors.white;
      case VoiceState.listening:
        return Colors.white;
      case VoiceState.processing:
        return Colors.white;
      case VoiceState.speaking:
        return Colors.white;
      case VoiceState.error:
        return Colors.white70;
    }
  }

  Color _getActiveColor(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return NovaColors.primaryBlue;
      case VoiceState.listening:
        return NovaColors.voiceActive;
      case VoiceState.processing:
        return NovaColors.accentBlue;
      case VoiceState.speaking:
        return NovaColors.successGreen;
      case VoiceState.error:
        return NovaColors.errorRed;
    }
  }

  Gradient _getGradient(VoiceState state) {
    final color = _getActiveColor(state);
    return RadialGradient(
      colors: [
        color,
        color.withOpacity(0.8),
      ],
    );
  }

  List<BoxShadow> _getShadows(VoiceState state) {
    final color = _getActiveColor(state);
    final opacity = state == VoiceState.idle ? 0.3 : 0.5;
    
    return [
      BoxShadow(
        color: color.withOpacity(opacity),
        blurRadius: 20,
        spreadRadius: 5,
      ),
      BoxShadow(
        color: color.withOpacity(opacity * 0.5),
        blurRadius: 40,
        spreadRadius: 10,
      ),
    ];
  }

  bool _shouldShowWaves(VoiceState state) {
    return state == VoiceState.listening || state == VoiceState.speaking;
  }
}

/// Smaller version of the voice button for use in navigation or other UI elements
class CompactVoiceButton extends StatelessWidget {
  final VoidCallback? onTap;
  final bool enabled;

  const CompactVoiceButton({
    super.key,
    this.onTap,
    this.enabled = true,
  });

  @override
  Widget build(BuildContext context) {
    return VoiceButton(
      size: 56.0,
      onTap: onTap,
      enabled: enabled,
    );
  }
}

/// Floating action button version of the voice button
class VoiceFloatingActionButton extends StatelessWidget {
  final VoidCallback? onPressed;
  final String? tooltip;

  const VoiceFloatingActionButton({
    super.key,
    this.onPressed,
    this.tooltip,
  });

  @override
  Widget build(BuildContext context) {
    return Consumer<VoiceProvider>(
      builder: (context, voiceProvider, child) {
        return FloatingActionButton(
          onPressed: onPressed ?? () {
            if (voiceProvider.state == VoiceState.idle) {
              voiceProvider.startListening();
            } else if (voiceProvider.state == VoiceState.listening) {
              voiceProvider.stopListening();
            }
          },
          tooltip: tooltip ?? 'Voice Assistant',
          backgroundColor: _getBackgroundColor(voiceProvider.state),
          foregroundColor: Colors.white,
          child: Icon(_getIcon(voiceProvider.state)),
        );
      },
    );
  }

  Color _getBackgroundColor(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return NovaColors.primaryBlue;
      case VoiceState.listening:
        return NovaColors.voiceActive;
      case VoiceState.processing:
        return NovaColors.accentBlue;
      case VoiceState.speaking:
        return NovaColors.successGreen;
      case VoiceState.error:
        return NovaColors.errorRed;
    }
  }

  IconData _getIcon(VoiceState state) {
    switch (state) {
      case VoiceState.idle:
        return Icons.mic;
      case VoiceState.listening:
        return Icons.mic;
      case VoiceState.processing:
        return Icons.hourglass_empty;
      case VoiceState.speaking:
        return Icons.volume_up;
      case VoiceState.error:
        return Icons.mic_off;
    }
  }
}