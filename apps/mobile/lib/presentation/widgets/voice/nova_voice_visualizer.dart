import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'dart:math' as math;
import '../../../app/theme/nova_colors.dart';

class NovaVoiceVisualizer extends StatefulWidget {
  final bool isRecording;
  final bool isProcessing;
  final bool isPlaying;
  final double size;
  final VoidCallback? onTap;

  const NovaVoiceVisualizer({
    super.key,
    required this.isRecording,
    required this.isProcessing,
    required this.isPlaying,
    this.size = 200,
    this.onTap,
  });

  @override
  State<NovaVoiceVisualizer> createState() => _NovaVoiceVisualizerState();
}

class _NovaVoiceVisualizerState extends State<NovaVoiceVisualizer>
    with TickerProviderStateMixin {
  late AnimationController _pulseController;
  late AnimationController _rippleController;
  late AnimationController _orbitController;
  late AnimationController _breathingController;
  
  late Animation<double> _pulseAnimation;
  late Animation<double> _rippleAnimation;
  late Animation<double> _orbitAnimation;
  late Animation<double> _breathingAnimation;

  @override
  void initState() {
    super.initState();
    _initializeAnimations();
  }

  void _initializeAnimations() {
    _pulseController = AnimationController(
      duration: const Duration(milliseconds: 1500),
      vsync: this,
    );
    
    _rippleController = AnimationController(
      duration: const Duration(milliseconds: 2000),
      vsync: this,
    );
    
    _orbitController = AnimationController(
      duration: const Duration(milliseconds: 4000),
      vsync: this,
    );
    
    _breathingController = AnimationController(
      duration: const Duration(milliseconds: 3000),
      vsync: this,
    );

    _pulseAnimation = Tween<double>(begin: 0.8, end: 1.2).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeInOut),
    );
    
    _rippleAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _rippleController, curve: Curves.easeOut),
    );
    
    _orbitAnimation = Tween<double>(begin: 0.0, end: 2 * math.pi).animate(
      CurvedAnimation(parent: _orbitController, curve: Curves.linear),
    );
    
    _breathingAnimation = Tween<double>(begin: 0.9, end: 1.1).animate(
      CurvedAnimation(parent: _breathingController, curve: Curves.easeInOut),
    );

    // Start appropriate animations based on state
    _updateAnimations();
  }

  void _updateAnimations() {
    _pulseController.stop();
    _rippleController.stop();
    _orbitController.stop();
    _breathingController.stop();

    if (widget.isRecording) {
      _pulseController.repeat(reverse: true);
      _rippleController.repeat();
      _orbitController.repeat();
    } else if (widget.isProcessing) {
      _breathingController.repeat(reverse: true);
      _orbitController.repeat();
    } else if (widget.isPlaying) {
      _pulseController.repeat(reverse: true);
      _breathingController.repeat(reverse: true);
    } else {
      _breathingController.repeat(reverse: true);
    }
  }

  @override
  void didUpdateWidget(NovaVoiceVisualizer oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isRecording != widget.isRecording ||
        oldWidget.isProcessing != widget.isProcessing ||
        oldWidget.isPlaying != widget.isPlaying) {
      _updateAnimations();
    }
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _rippleController.dispose();
    _orbitController.dispose();
    _breathingController.dispose();
    super.dispose();
  }

  Color _getMainColor() {
    if (widget.isRecording) return NovaColors.accentGreen;
    if (widget.isProcessing) return NovaColors.accentPurple;
    if (widget.isPlaying) return NovaColors.accentOrange;
    return NovaColors.accentCyan;
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: widget.onTap,
      child: SizedBox(
        width: widget.size,
        height: widget.size,
        child: AnimatedBuilder(
          animation: Listenable.merge([
            _pulseAnimation,
            _rippleAnimation,
            _orbitAnimation,
            _breathingAnimation,
          ]),
          builder: (context, child) {
            return CustomPaint(
              painter: NovaVoiceVisualizerPainter(
                isRecording: widget.isRecording,
                isProcessing: widget.isProcessing,
                isPlaying: widget.isPlaying,
                pulseValue: _pulseAnimation.value,
                rippleValue: _rippleAnimation.value,
                orbitValue: _orbitAnimation.value,
                breathingValue: _breathingAnimation.value,
                mainColor: _getMainColor(),
              ),
              child: Container(
                width: widget.size,
                height: widget.size,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  gradient: RadialGradient(
                    colors: [
                      _getMainColor().withOpacity(0.3),
                      _getMainColor().withOpacity(0.1),
                      Colors.transparent,
                    ],
                    stops: const [0.3, 0.7, 1.0],
                  ),
                ),
                child: Icon(
                  _getIcon(),
                  size: widget.size * 0.3,
                  color: Colors.white,
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  IconData _getIcon() {
    if (widget.isRecording) return Icons.stop_circle;
    if (widget.isProcessing) return Icons.sync;
    if (widget.isPlaying) return Icons.volume_up;
    return Icons.mic;
  }
}

class NovaVoiceVisualizerPainter extends CustomPainter {
  final bool isRecording;
  final bool isProcessing;
  final bool isPlaying;
  final double pulseValue;
  final double rippleValue;
  final double orbitValue;
  final double breathingValue;
  final Color mainColor;

  NovaVoiceVisualizerPainter({
    required this.isRecording,
    required this.isProcessing,
    required this.isPlaying,
    required this.pulseValue,
    required this.rippleValue,
    required this.orbitValue,
    required this.breathingValue,
    required this.mainColor,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2;

    // Draw outer ripple rings
    if (isRecording) {
      _drawRippleRings(canvas, center, radius);
    }

    // Draw orbiting particles
    if (isRecording || isProcessing) {
      _drawOrbitingParticles(canvas, center, radius);
    }

    // Draw main energy circle
    _drawMainEnergyCircle(canvas, center, radius);

    // Draw inner core
    _drawInnerCore(canvas, center, radius);

    // Draw frequency bars for recording
    if (isRecording) {
      _drawFrequencyBars(canvas, center, radius);
    }

    // Draw processing spiral
    if (isProcessing) {
      _drawProcessingSpiral(canvas, center, radius);
    }

    // Draw sound waves for playing
    if (isPlaying) {
      _drawSoundWaves(canvas, center, radius);
    }
  }

  void _drawRippleRings(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;

    for (int i = 0; i < 3; i++) {
      final ringRadius = radius * (0.6 + i * 0.3) * rippleValue;
      final opacity = (1.0 - rippleValue) * (1.0 - i * 0.3);
      
      paint.color = mainColor.withOpacity(opacity);
      canvas.drawCircle(center, ringRadius, paint);
    }
  }

  void _drawOrbitingParticles(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.fill;

    for (int i = 0; i < 8; i++) {
      final angle = (orbitValue + i * math.pi / 4) % (2 * math.pi);
      final orbitRadius = radius * 0.7 * breathingValue;
      
      final x = center.dx + orbitRadius * math.cos(angle);
      final y = center.dy + orbitRadius * math.sin(angle);
      
      paint.color = mainColor.withOpacity(0.6);
      canvas.drawCircle(Offset(x, y), 3, paint);
      
      // Draw trailing glow
      paint.color = mainColor.withOpacity(0.2);
      canvas.drawCircle(Offset(x, y), 6, paint);
    }
  }

  void _drawMainEnergyCircle(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3;

    final mainRadius = radius * 0.5 * breathingValue;
    
    // Outer glow
    paint.color = mainColor.withOpacity(0.3);
    paint.strokeWidth = 8;
    canvas.drawCircle(center, mainRadius, paint);
    
    // Main ring
    paint.color = mainColor.withOpacity(0.8);
    paint.strokeWidth = 3;
    canvas.drawCircle(center, mainRadius, paint);
    
    // Inner glow
    paint.color = mainColor.withOpacity(0.5);
    paint.strokeWidth = 1;
    canvas.drawCircle(center, mainRadius * 0.9, paint);
  }

  void _drawInnerCore(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.fill;

    final coreRadius = radius * 0.3 * pulseValue;
    
    // Core gradient effect
    paint.shader = RadialGradient(
      colors: [
        mainColor.withOpacity(0.8),
        mainColor.withOpacity(0.4),
        Colors.transparent,
      ],
      stops: const [0.0, 0.7, 1.0],
    ).createShader(Rect.fromCircle(center: center, radius: coreRadius));
    
    canvas.drawCircle(center, coreRadius, paint);
  }

  void _drawFrequencyBars(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.fill
      ..color = mainColor.withOpacity(0.6);

    final barCount = 16;
    final barWidth = 2.0;
    final barRadius = radius * 0.8;

    for (int i = 0; i < barCount; i++) {
      final angle = (i * 2 * math.pi / barCount) + orbitValue;
      final barHeight = 20 + (math.sin(rippleValue * 2 * math.pi + i) * 15);
      
      final x1 = center.dx + barRadius * math.cos(angle);
      final y1 = center.dy + barRadius * math.sin(angle);
      final x2 = center.dx + (barRadius + barHeight) * math.cos(angle);
      final y2 = center.dy + (barRadius + barHeight) * math.sin(angle);
      
      canvas.drawLine(Offset(x1, y1), Offset(x2, y2), paint..strokeWidth = barWidth);
    }
  }

  void _drawProcessingSpiral(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2
      ..color = mainColor.withOpacity(0.6);

    final spiralRadius = radius * 0.6;
    final spiralTurns = 3;
    final points = 100;

    final path = Path();
    bool first = true;

    for (int i = 0; i <= points; i++) {
      final t = i / points;
      final angle = orbitValue + t * spiralTurns * 2 * math.pi;
      final r = spiralRadius * (1 - t);
      
      final x = center.dx + r * math.cos(angle);
      final y = center.dy + r * math.sin(angle);
      
      if (first) {
        path.moveTo(x, y);
        first = false;
      } else {
        path.lineTo(x, y);
      }
    }

    canvas.drawPath(path, paint);
  }

  void _drawSoundWaves(Canvas canvas, Offset center, double radius) {
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;

    for (int i = 0; i < 4; i++) {
      final waveRadius = radius * (0.4 + i * 0.15) * pulseValue;
      final opacity = (1.0 - i * 0.2) * breathingValue;
      
      paint.color = mainColor.withOpacity(opacity);
      canvas.drawCircle(center, waveRadius, paint);
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}

class NovaVoiceWaveform extends StatefulWidget {
  final bool isActive;
  final double height;
  final Color color;
  final int barCount;

  const NovaVoiceWaveform({
    super.key,
    required this.isActive,
    this.height = 60,
    this.color = NovaColors.accentCyan,
    this.barCount = 20,
  });

  @override
  State<NovaVoiceWaveform> createState() => _NovaVoiceWaveformState();
}

class _NovaVoiceWaveformState extends State<NovaVoiceWaveform>
    with TickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 1000),
      vsync: this,
    );
    _animation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );

    if (widget.isActive) {
      _controller.repeat(reverse: true);
    }
  }

  @override
  void didUpdateWidget(NovaVoiceWaveform oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isActive != widget.isActive) {
      if (widget.isActive) {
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
        return CustomPaint(
          size: Size(double.infinity, widget.height),
          painter: NovaVoiceWaveformPainter(
            animationValue: _animation.value,
            color: widget.color,
            barCount: widget.barCount,
            isActive: widget.isActive,
          ),
        );
      },
    );
  }
}

class NovaVoiceWaveformPainter extends CustomPainter {
  final double animationValue;
  final Color color;
  final int barCount;
  final bool isActive;

  NovaVoiceWaveformPainter({
    required this.animationValue,
    required this.color,
    required this.barCount,
    required this.isActive,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..style = PaintingStyle.fill;

    final barWidth = size.width / barCount;
    final centerY = size.height / 2;

    for (int i = 0; i < barCount; i++) {
      final normalizedIndex = i / barCount;
      final frequency = 2 + (i % 4);
      final baseHeight = isActive ? 
        (math.sin(animationValue * math.pi * frequency + normalizedIndex * math.pi * 2) * 0.3 + 0.7) :
        0.1;
      
      final barHeight = baseHeight * size.height * 0.8;
      final x = i * barWidth;
      final y = centerY - barHeight / 2;

      // Main bar
      paint.color = color.withOpacity(0.8);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(x, y, barWidth * 0.8, barHeight),
          const Radius.circular(2),
        ),
        paint,
      );

      // Glow effect
      paint.color = color.withOpacity(0.3);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(x - 2, y - 2, barWidth * 0.8 + 4, barHeight + 4),
          const Radius.circular(4),
        ),
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}