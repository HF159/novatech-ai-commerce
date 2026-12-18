import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';

class ConversationListScreen extends StatelessWidget {
  const ConversationListScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      body: Center(
        child: Text(
          'ConversationList - Coming Soon',
          style: NovaTextStyles.heading2,
        ),
      ),
    );
  }
}
