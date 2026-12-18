import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../app/theme/nova_colors.dart';

class NovaGlowingCard extends StatelessWidget {
  final Widget child;
  final EdgeInsets? padding;
  final double? width;
  final double? height;
  final Color? glowColor;
  final double glowIntensity;
  final bool animated;

  const NovaGlowingCard({
    super.key,
    required this.child,
    this.padding,
    this.width,
    this.height,
    this.glowColor,
    this.glowIntensity = 0.3,
    this.animated = true,
  });

  @override
  Widget build(BuildContext context) {
    final effectiveGlowColor = glowColor ?? NovaColors.primaryBlue;
    
    Widget card = Container(
      width: width,
      height: height,
      padding: padding ?? const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: NovaColors.cardGlowGradient,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: effectiveGlowColor.withOpacity(0.3),
          width: 1,
        ),
        boxShadow: [
          BoxShadow(
            color: effectiveGlowColor.withOpacity(glowIntensity),
            blurRadius: 20,
            spreadRadius: 2,
          ),
          BoxShadow(
            color: effectiveGlowColor.withOpacity(glowIntensity * 0.5),
            blurRadius: 40,
            spreadRadius: 4,
          ),
        ],
      ),
      child: child,
    );

    if (animated) {
      return card
          .animate(onPlay: (controller) => controller.repeat())
          .shimmer(
            duration: 3000.ms,
            color: effectiveGlowColor.withOpacity(0.1),
          )
          .animate(onPlay: (controller) => controller.repeat())
          .scaleXY(
            begin: 1.0,
            end: 1.02,
            duration: 2000.ms,
            curve: Curves.easeInOut,
          );
    }

    return card;
  }
}

class NovaHolographicButton extends StatefulWidget {
  final Widget child;
  final VoidCallback? onPressed;
  final double? width;
  final double? height;
  final Gradient? gradient;
  final bool enabled;

  const NovaHolographicButton({
    super.key,
    required this.child,
    this.onPressed,
    this.width,
    this.height,
    this.gradient,
    this.enabled = true,
  });

  @override
  State<NovaHolographicButton> createState() => _NovaHolographicButtonState();
}

class _NovaHolographicButtonState extends State<NovaHolographicButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _scaleAnimation;
  late Animation<double> _glowAnimation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 200),
      vsync: this,
    );
    _scaleAnimation = Tween<double>(begin: 1.0, end: 0.95).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
    _glowAnimation = Tween<double>(begin: 0.3, end: 0.6).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTapDown: widget.enabled ? (_) => _controller.forward() : null,
      onTapUp: widget.enabled ? (_) => _controller.reverse() : null,
      onTapCancel: widget.enabled ? () => _controller.reverse() : null,
      onTap: widget.enabled ? widget.onPressed : null,
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) {
          return Transform.scale(
            scale: _scaleAnimation.value,
            child: Container(
              width: widget.width,
              height: widget.height ?? 48,
              decoration: BoxDecoration(
                gradient: widget.gradient ?? NovaColors.cosmicGradient,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: NovaColors.accentCyan.withOpacity(0.5),
                  width: 1,
                ),
                boxShadow: [
                  BoxShadow(
                    color: NovaColors.primaryBlue.withOpacity(_glowAnimation.value),
                    blurRadius: 20,
                    spreadRadius: 2,
                  ),
                  BoxShadow(
                    color: NovaColors.accentCyan.withOpacity(_glowAnimation.value * 0.5),
                    blurRadius: 40,
                    spreadRadius: 4,
                  ),
                ],
              ),
              child: Center(child: widget.child),
            ),
          );
        },
      ),
    );
  }
}

class NovaParticleField extends StatefulWidget {
  final double width;
  final double height;
  final int particleCount;
  final Color particleColor;

  const NovaParticleField({
    super.key,
    required this.width,
    required this.height,
    this.particleCount = 50,
    this.particleColor = NovaColors.accentCyan,
  });

  @override
  State<NovaParticleField> createState() => _NovaParticleFieldState();
}

class _NovaParticleFieldState extends State<NovaParticleField>
    with TickerProviderStateMixin {
  late AnimationController _controller;
  late List<Particle> particles;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(seconds: 20),
      vsync: this,
    )..repeat();
    
    particles = List.generate(widget.particleCount, (index) => Particle(
      x: (index * 137.5) % widget.width,
      y: (index * 73.2) % widget.height,
      size: 1 + (index % 3),
      speed: 0.5 + (index % 4) * 0.25,
      opacity: 0.3 + (index % 5) * 0.1,
    ));
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: widget.width,
      height: widget.height,
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) {
          return CustomPaint(
            painter: ParticleFieldPainter(
              particles: particles,
              animation: _controller,
              color: widget.particleColor,
              canvasSize: Size(widget.width, widget.height),
            ),
          );
        },
      ),
    );
  }
}

class Particle {
  double x;
  double y;
  final double size;
  final double speed;
  final double opacity;

  Particle({
    required this.x,
    required this.y,
    required this.size,
    required this.speed,
    required this.opacity,
  });
}

class ParticleFieldPainter extends CustomPainter {
  final List<Particle> particles;
  final Animation<double> animation;
  final Color color;
  final Size canvasSize;

  ParticleFieldPainter({
    required this.particles,
    required this.animation,
    required this.color,
    required this.canvasSize,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = color
      ..style = PaintingStyle.fill;

    for (var particle in particles) {
      // Update particle position
      particle.y += particle.speed;
      if (particle.y > canvasSize.height + 10) {
        particle.y = -10;
        particle.x = (particle.x + 50) % canvasSize.width;
      }

      // Draw particle with glow effect
      paint.color = color.withOpacity(particle.opacity);
      canvas.drawCircle(
        Offset(particle.x, particle.y),
        particle.size,
        paint,
      );

      // Draw glow
      paint.color = color.withOpacity(particle.opacity * 0.3);
      canvas.drawCircle(
        Offset(particle.x, particle.y),
        particle.size * 2,
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}

class NovaHolographicText extends StatelessWidget {
  final String text;
  final TextStyle? style;
  final Color? glowColor;
  final double glowIntensity;

  const NovaHolographicText({
    super.key,
    required this.text,
    this.style,
    this.glowColor,
    this.glowIntensity = 0.8,
  });

  @override
  Widget build(BuildContext context) {
    final effectiveGlowColor = glowColor ?? NovaColors.accentCyan;
    final effectiveStyle = style ?? const TextStyle(
      fontSize: 24,
      fontWeight: FontWeight.bold,
      color: Colors.white,
    );

    return Stack(
      children: [
        // Glow effect
        Text(
          text,
          style: effectiveStyle.copyWith(
            foreground: Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = 2
              ..color = effectiveGlowColor.withOpacity(glowIntensity),
          ),
        ),
        // Main text
        Text(
          text,
          style: effectiveStyle.copyWith(
            color: Colors.white,
            shadows: [
              Shadow(
                color: effectiveGlowColor.withOpacity(0.5),
                offset: const Offset(0, 0),
                blurRadius: 10,
              ),
              Shadow(
                color: effectiveGlowColor.withOpacity(0.3),
                offset: const Offset(0, 0),
                blurRadius: 20,
              ),
            ],
          ),
        ),
      ],
    )
    .animate(onPlay: (controller) => controller.repeat())
    .shimmer(
      duration: 2000.ms,
      color: effectiveGlowColor.withOpacity(0.3),
    );
  }
}

class NovaScanlineEffect extends StatelessWidget {
  final Widget child;
  final double intensity;
  final Color scanlineColor;

  const NovaScanlineEffect({
    super.key,
    required this.child,
    this.intensity = 0.1,
    this.scanlineColor = NovaColors.accentCyan,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        child,
        Positioned.fill(
          child: Container(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: List.generate(50, (index) {
                  return index % 2 == 0
                      ? scanlineColor.withOpacity(intensity)
                      : Colors.transparent;
                }),
              ),
            ),
          ),
        ),
      ],
    );
  }
}