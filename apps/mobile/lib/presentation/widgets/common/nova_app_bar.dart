import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';

/// Custom app bar with Nova TECH styling and consistent branding
class NovaAppBar extends StatelessWidget implements PreferredSizeWidget {
  final String? title;
  final Widget? titleWidget;
  final List<Widget>? actions;
  final Widget? leading;
  final bool centerTitle;
  final bool showBackButton;
  final VoidCallback? onBackPressed;
  final Color? backgroundColor;
  final Color? foregroundColor;
  final double elevation;
  final bool showGradient;

  const NovaAppBar({
    super.key,
    this.title,
    this.titleWidget,
    this.actions,
    this.leading,
    this.centerTitle = false,
    this.showBackButton = true,
    this.onBackPressed,
    this.backgroundColor,
    this.foregroundColor,
    this.elevation = 0,
    this.showGradient = true,
  });

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    final canPop = Navigator.of(context).canPop();
    final shouldShowBack = showBackButton && canPop;

    return Container(
      decoration: showGradient ? _buildGradientDecoration() : null,
      child: AppBar(
        title: titleWidget ?? (title != null ? _buildTitle() : null),
        centerTitle: centerTitle,
        backgroundColor: backgroundColor ?? 
          (showGradient ? Colors.transparent : NovaColors.backgroundDark),
        foregroundColor: foregroundColor ?? Colors.white,
        elevation: elevation,
        leading: shouldShowBack ? _buildLeading(context) : leading,
        actions: actions,
        automaticallyImplyLeading: false,
      ),
    );
  }

  Widget _buildTitle() {
    return Text(
      title!,
      style: NovaTextStyles.heading3.copyWith(
        color: foregroundColor ?? Colors.white,
        fontWeight: FontWeight.w600,
      ),
    );
  }

  Widget _buildLeading(BuildContext context) {
    return IconButton(
      icon: Icon(
        Icons.arrow_back_ios,
        color: foregroundColor ?? Colors.white,
      ),
      onPressed: onBackPressed ?? () => Navigator.of(context).pop(),
    );
  }

  BoxDecoration _buildGradientDecoration() {
    return BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [
          NovaColors.primaryBlue.withOpacity(0.8),
          NovaColors.backgroundDark.withOpacity(0.9),
        ],
      ),
    );
  }
}

/// App bar variant with Nova TECH logo and branding
class NovaLogoAppBar extends StatelessWidget implements PreferredSizeWidget {
  final List<Widget>? actions;
  final bool showLogo;
  final VoidCallback? onLogoTap;

  const NovaLogoAppBar({
    super.key,
    this.actions,
    this.showLogo = true,
    this.onLogoTap,
  });

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            NovaColors.primaryBlue.withOpacity(0.8),
            NovaColors.backgroundDark.withOpacity(0.9),
          ],
        ),
      ),
      child: AppBar(
        title: showLogo ? _buildLogo() : null,
        centerTitle: true,
        backgroundColor: Colors.transparent,
        elevation: 0,
        actions: actions,
        automaticallyImplyLeading: false,
      ),
    );
  }

  Widget _buildLogo() {
    return GestureDetector(
      onTap: onLogoTap,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 32,
            height: 32,
            decoration: BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  NovaColors.primaryBlue,
                  NovaColors.accentBlue,
                ],
              ),
              borderRadius: BorderRadius.circular(8),
            ),
            child: const Icon(
              Icons.smart_toy,
              color: Colors.white,
              size: 20,
            ),
          ),
          const SizedBox(width: 12),
          Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'NOVA',
                style: NovaTextStyles.heading3.copyWith(
                  color: Colors.white,
                  fontWeight: FontWeight.w800,
                  fontSize: 18,
                  letterSpacing: 1.2,
                ),
              ),
              Text(
                'TECH',
                style: NovaTextStyles.caption.copyWith(
                  color: NovaColors.accentBlue,
                  fontWeight: FontWeight.w600,
                  fontSize: 10,
                  letterSpacing: 2.0,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

/// Transparent app bar for overlays
class NovaTransparentAppBar extends StatelessWidget implements PreferredSizeWidget {
  final List<Widget>? actions;
  final Widget? leading;
  final String? title;

  const NovaTransparentAppBar({
    super.key,
    this.actions,
    this.leading,
    this.title,
  });

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: title != null ? Text(
        title!,
        style: NovaTextStyles.heading3.copyWith(
          color: Colors.white,
          shadows: [
            Shadow(
              color: Colors.black.withOpacity(0.5),
              blurRadius: 2,
            ),
          ],
        ),
      ) : null,
      backgroundColor: Colors.transparent,
      elevation: 0,
      leading: leading,
      actions: actions,
      iconTheme: const IconThemeData(
        color: Colors.white,
      ),
    );
  }
}

/// App bar with search functionality
class NovaSearchAppBar extends StatefulWidget implements PreferredSizeWidget {
  final String? title;
  final String hintText;
  final Function(String)? onChanged;
  final Function(String)? onSubmitted;
  final VoidCallback? onClear;
  final List<Widget>? actions;

  const NovaSearchAppBar({
    super.key,
    this.title,
    this.hintText = 'Search...',
    this.onChanged,
    this.onSubmitted,
    this.onClear,
    this.actions,
  });

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  State<NovaSearchAppBar> createState() => _NovaSearchAppBarState();
}

class _NovaSearchAppBarState extends State<NovaSearchAppBar> {
  final TextEditingController _searchController = TextEditingController();
  bool _isSearchActive = false;

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  void _toggleSearch() {
    setState(() {
      _isSearchActive = !_isSearchActive;
      if (!_isSearchActive) {
        _searchController.clear();
        widget.onClear?.call();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            NovaColors.primaryBlue.withOpacity(0.8),
            NovaColors.backgroundDark.withOpacity(0.9),
          ],
        ),
      ),
      child: AppBar(
        title: _isSearchActive ? _buildSearchField() : _buildTitle(),
        backgroundColor: Colors.transparent,
        elevation: 0,
        actions: [
          IconButton(
            icon: Icon(_isSearchActive ? Icons.close : Icons.search),
            onPressed: _toggleSearch,
          ),
          ...?widget.actions,
        ],
      ),
    );
  }

  Widget _buildTitle() {
    return Text(
      widget.title ?? 'Nova Search',
      style: NovaTextStyles.heading3.copyWith(
        color: Colors.white,
        fontWeight: FontWeight.w600,
      ),
    );
  }

  Widget _buildSearchField() {
    return TextField(
      controller: _searchController,
      style: NovaTextStyles.bodyLarge.copyWith(color: Colors.white),
      decoration: InputDecoration(
        hintText: widget.hintText,
        hintStyle: NovaTextStyles.bodyLarge.copyWith(
          color: Colors.white.withOpacity(0.7),
        ),
        border: InputBorder.none,
        contentPadding: const EdgeInsets.symmetric(horizontal: 16),
      ),
      onChanged: widget.onChanged,
      onSubmitted: widget.onSubmitted,
      autofocus: true,
    );
  }
}