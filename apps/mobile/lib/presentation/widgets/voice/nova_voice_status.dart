import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'dart:math' as math;
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../common/nova_futuristic_components.dart';

class NovaVoiceStatus extends StatefulWidget {
  final String status;
  final VoiceStatusType type;
  final bool isAnimated;
  final double size;

  const NovaVoiceStatus({
    super.key,
    required this.status,
    required this.type,
    this.isAnimated = true,
    this.size = 300,
  });

  @override
  State<NovaVoiceStatus> createState() => _NovaVoiceStatusState();
}

class _NovaVoiceStatusState extends State<NovaVoiceStatus>
    with TickerProviderStateMixin {
  late AnimationController _energyController;
  late AnimationController _circuitController;
  late Animation<double> _energyAnimation;
  late Animation<double> _circuitAnimation;

  @override
  void initState() {
    super.initState();
    _initializeAnimations();
  }

  void _initializeAnimations() {
    _energyController = AnimationController(
      duration: const Duration(milliseconds: 2000),
      vsync: this,
    );
    
    _circuitController = AnimationController(
      duration: const Duration(milliseconds: 3000),
      vsync: this,
    );

    _energyAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _energyController, curve: Curves.easeInOut),
    );
    
    _circuitAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _circuitController, curve: Curves.linear),
    );

    if (widget.isAnimated) {
      _energyController.repeat(reverse: true);
      _circuitController.repeat();
    }
  }

  @override
  void didUpdateWidget(NovaVoiceStatus oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isAnimated != widget.isAnimated) {
      if (widget.isAnimated) {
        _energyController.repeat(reverse: true);
        _circuitController.repeat();
      } else {
        _energyController.stop();
        _circuitController.stop();
      }
    }
  }

  @override
  void dispose() {
    _energyController.dispose();
    _circuitController.dispose();
    super.dispose();
  }

  Color _getStatusColor() {
    switch (widget.type) {
      case VoiceStatusType.listening:
        return NovaColors.accentGreen;
      case VoiceStatusType.processing:
        return NovaColors.accentPurple;
      case VoiceStatusType.speaking:
        return NovaColors.accentOrange;
      case VoiceStatusType.idle:
        return NovaColors.accentCyan;
      case VoiceStatusType.error:
        return NovaColors.errorRed;
    }
  }

  IconData _getStatusIcon() {
    switch (widget.type) {
      case VoiceStatusType.listening:
        return Icons.mic;
      case VoiceStatusType.processing:
        return Icons.psychology;
      case VoiceStatusType.speaking:
        return Icons.volume_up;
      case VoiceStatusType.idle:
        return Icons.mic_none;
      case VoiceStatusType.error:
        return Icons.error_outline;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      width: widget.size,
      height: widget.size,
      child: AnimatedBuilder(
        animation: Listenable.merge([_energyAnimation, _circuitAnimation]),
        builder: (context, child) {
          return Stack(
            alignment: Alignment.center,
            children: [
              // Background energy field
              _buildEnergyField(),
              
              // Circuit pattern
              _buildCircuitPattern(),
              
              // Main status display
              _buildMainStatus(),
              
              // Status text
              _buildStatusText(),
            ],
          );
        },
      ),
    );
  }

  Widget _buildEnergyField() {
    return CustomPaint(
      size: Size(widget.size, widget.size),
      painter: NovaEnergyFieldPainter(
        animationValue: _energyAnimation.value,
        color: _getStatusColor(),
        intensity: widget.isAnimated ? 0.8 : 0.3,
      ),
    );
  }

  Widget _buildCircuitPattern() {
    return CustomPaint(
      size: Size(widget.size, widget.size),
      painter: NovaCircuitPatternPainter(
        animationValue: _circuitAnimation.value,
        color: _getStatusColor(),
        isActive: widget.isAnimated,
      ),
    );
  }

  Widget _buildMainStatus() {
    return NovaGlowingCard(
      width: widget.size * 0.4,
      height: widget.size * 0.4,
      padding: EdgeInsets.zero,
      glowColor: _getStatusColor(),
      glowIntensity: widget.isAnimated ? 0.8 : 0.4,
      child: Container(
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          gradient: RadialGradient(
            colors: [
              _getStatusColor().withOpacity(0.3),
              _getStatusColor().withOpacity(0.1),
              Colors.transparent,
            ],
          ),
        ),
        child: Icon(
          _getStatusIcon(),
          size: widget.size * 0.15,
          color: Colors.white,
        ),
      ),
    );
  }

  Widget _buildStatusText() {
    return Positioned(
      bottom: widget.size * 0.15,
      child: NovaHolographicText(
        text: widget.status,
        style: NovaTextStyles.neonGlow.copyWith(
          fontSize: widget.size * 0.04,
        ),
        glowColor: _getStatusColor(),
      ),
    );
  }
}

enum VoiceStatusType {
  listening,
  processing,
  speaking,
  idle,
  error,
}

class NovaEnergyFieldPainter extends CustomPainter {
  final double animationValue;
  final Color color;
  final double intensity;

  NovaEnergyFieldPainter({
    required this.animationValue,
    required this.color,
    required this.intensity,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2;

    // Draw energy rings
    for (int i = 0; i < 5; i++) {
      final ringRadius = radius * (0.3 + i * 0.15) * (0.8 + animationValue * 0.4);
      final opacity = intensity * (1.0 - i * 0.15) * (0.5 + animationValue * 0.5);
      
      final paint = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2
        ..color = color.withOpacity(opacity);
      
      canvas.drawCircle(center, ringRadius, paint);
    }

    // Draw energy particles
    for (int i = 0; i < 12; i++) {
      final angle = (i * 2 * math.pi / 12) + (animationValue * 2 * math.pi);
      final particleRadius = radius * (0.6 + math.sin(animationValue * 2 * math.pi + i) * 0.1);
      
      final x = center.dx + particleRadius * math.cos(angle);
      final y = center.dy + particleRadius * math.sin(angle);
      
      final paint = Paint()
        ..style = PaintingStyle.fill
        ..color = color.withOpacity(intensity * 0.8);
      
      canvas.drawCircle(Offset(x, y), 2, paint);
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}

class NovaCircuitPatternPainter extends CustomPainter {
  final double animationValue;
  final Color color;
  final bool isActive;

  NovaCircuitPatternPainter({
    required this.animationValue,
    required this.color,
    required this.isActive,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2;

    if (!isActive) return;

    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1
      ..color = color.withOpacity(0.6);

    // Draw circuit lines
    for (int i = 0; i < 8; i++) {
      final angle = i * math.pi / 4;
      final progress = (animationValue + i * 0.125) % 1.0;
      
      final startRadius = radius * 0.2;
      final endRadius = radius * 0.8;
      final currentRadius = startRadius + (endRadius - startRadius) * progress;
      
      final x1 = center.dx + startRadius * math.cos(angle);
      final y1 = center.dy + startRadius * math.sin(angle);
      final x2 = center.dx + currentRadius * math.cos(angle);
      final y2 = center.dy + currentRadius * math.sin(angle);
      
      canvas.drawLine(Offset(x1, y1), Offset(x2, y2), paint);
      
      // Draw circuit nodes
      paint.style = PaintingStyle.fill;
      canvas.drawCircle(Offset(x2, y2), 3, paint);
      paint.style = PaintingStyle.stroke;
    }

    // Draw hexagonal pattern
    _drawHexagonalPattern(canvas, center, radius * 0.3, paint);
  }

  void _drawHexagonalPattern(Canvas canvas, Offset center, double radius, Paint paint) {
    final path = Path();
    
    for (int i = 0; i < 6; i++) {
      final angle = i * math.pi / 3;
      final x = center.dx + radius * math.cos(angle);
      final y = center.dy + radius * math.sin(angle);
      
      if (i == 0) {
        path.moveTo(x, y);
      } else {
        path.lineTo(x, y);
      }
    }
    
    path.close();
    canvas.drawPath(path, paint);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}

class NovaVoiceEnergyBar extends StatefulWidget {
  final double value;
  final double height;
  final Color color;
  final bool isAnimated;

  const NovaVoiceEnergyBar({
    super.key,
    required this.value,
    this.height = 20,
    this.color = NovaColors.accentCyan,
    this.isAnimated = true,
  });

  @override
  State<NovaVoiceEnergyBar> createState() => _NovaVoiceEnergyBarState();
}

class _NovaVoiceEnergyBarState extends State<NovaVoiceEnergyBar>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 1500),
      vsync: this,
    );
    _animation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );

    if (widget.isAnimated) {
      _controller.repeat(reverse: true);
    }
  }

  @override
  void didUpdateWidget(NovaVoiceEnergyBar oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isAnimated != widget.isAnimated) {
      if (widget.isAnimated) {
        _controller.repeat(reverse: true);
      } else {
        _controller.stop();
      }
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _animation,
      builder: (context, child) {
        return Container(
          height: widget.height,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(widget.height / 2),
            border: Border.all(
              color: widget.color.withOpacity(0.5),
              width: 1,
            ),
          ),
          child: ClipRRect(
            borderRadius: BorderRadius.circular(widget.height / 2),
            child: Stack(
              children: [
                // Background
                Container(
                  color: widget.color.withOpacity(0.1),
                ),
                
                // Energy fill
                FractionallySizedBox(
                  widthFactor: widget.value,
                  child: Container(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        colors: [
                          widget.color.withOpacity(0.6),
                          widget.color,
                          widget.color.withOpacity(0.8),
                        ],
                        stops: [0.0, 0.5, 1.0],
                      ),
                    ),
                  ),
                ),
                
                // Animated glow overlay
                if (widget.isAnimated)
                  FractionallySizedBox(
                    widthFactor: widget.value,
                    child: Container(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          colors: [
                            Colors.transparent,
                            widget.color.withOpacity(0.3 * _animation.value),
                            Colors.transparent,
                          ],
                          stops: [0.0, 0.5, 1.0],
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
        );
      },
    );
  }
}