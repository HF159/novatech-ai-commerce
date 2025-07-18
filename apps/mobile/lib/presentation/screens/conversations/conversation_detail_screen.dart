import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';

class ConversationDetailScreen extends StatelessWidget {
  final String conversationId;
  
  const ConversationDetailScreen({
    super.key,
    required this.conversationId,
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.backgroundDark,
      body: Center(
        child: Text(
          'ConversationDetail - Coming Soon',
          style: NovaTextStyles.heading2,
        ),
      ),
    );
  }
}
