import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/conversation_provider.dart';
import '../../widgets/common/nova_app_bar.dart';
import '../../widgets/common/nova_loading_indicator.dart';
import '../../widgets/common/nova_empty_state.dart';
import '../../widgets/conversation/conversation_list_item.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';
import '../../../core/constants/app_constants.dart';

class ConversationsScreen extends StatefulWidget {
  const ConversationsScreen({super.key});

  @override
  State<ConversationsScreen> createState() => _ConversationsScreenState();
}

class _ConversationsScreenState extends State<ConversationsScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ConversationProvider>().loadConversations();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: NovaColors.background,
      appBar: NovaAppBar(
        title: 'Conversations',
        actions: [
          IconButton(
            icon: const Icon(Icons.search, color: NovaColors.textPrimary),
            onPressed: () => _showSearchDialog(context),
          ),
          PopupMenuButton<String>(
            icon: const Icon(Icons.more_vert, color: NovaColors.textPrimary),
            color: NovaColors.surface,
            onSelected: (value) => _handleMenuSelection(context, value),
            itemBuilder: (context) => [
              PopupMenuItem(
                value: 'clear_all',
                child: Row(
                  children: [
                    Icon(Icons.clear_all, color: NovaColors.error, size: 20),
                    const SizedBox(width: 12),
                    Text(
                      'Clear All',
                      style: NovaTextStyles.bodyMedium.copyWith(
                        color: NovaColors.error,
                      ),
                    ),
                  ],
                ),
              ),
              PopupMenuItem(
                value: 'export',
                child: Row(
                  children: [
                    Icon(Icons.download, color: NovaColors.textSecondary, size: 20),
                    const SizedBox(width: 12),
                    Text(
                      'Export Data',
                      style: NovaTextStyles.bodyMedium.copyWith(
                        color: NovaColors.textSecondary,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
      body: Consumer<ConversationProvider>(
        builder: (context, conversationProvider, child) {
          if (conversationProvider.isLoading) {
            return const Center(
              child: NovaLoadingIndicator(
                message: 'Loading conversations...',
              ),
            );
          }

          if (conversationProvider.hasError) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    Icons.error_outline,
                    size: 64,
                    color: NovaColors.error,
                  ),
                  const SizedBox(height: 16),
                  Text(
                    'Failed to load conversations',
                    style: NovaTextStyles.headlineSmall.copyWith(
                      color: NovaColors.error,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    conversationProvider.errorMessage ?? 'Unknown error occurred',
                    style: NovaTextStyles.bodyMedium.copyWith(
                      color: NovaColors.textSecondary,
                    ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton(
                    onPressed: () => conversationProvider.loadConversations(),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: NovaColors.primary,
                      foregroundColor: Colors.white,
                    ),
                    child: Text('Retry', style: NovaTextStyles.buttonMedium),
                  ),
                ],
              ),
            );
          }

          if (conversationProvider.conversations.isEmpty) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(32),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.chat_bubble_outline, size: 64, color: NovaColors.textSecondary),
                    const SizedBox(height: 24),
                    Text(
                      'No Conversations Yet',
                      style: NovaTextStyles.headlineSmall.copyWith(color: NovaColors.textSecondary),
                    ),
                    const SizedBox(height: 16),
                    const Text(
                      'Start chatting with your AI business assistant',
                      style: NovaTextStyles.bodyMedium,
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 32),
                    // Prominent button for unified chat
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(20),
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          colors: [NovaColors.primaryBlue, NovaColors.accentBlue],
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                        ),
                        borderRadius: BorderRadius.circular(16),
                        boxShadow: [
                          BoxShadow(
                            color: NovaColors.primaryBlue.withOpacity(0.3),
                            blurRadius: 20,
                            spreadRadius: 2,
                          ),
                        ],
                      ),
                      child: InkWell(
                        onTap: () => Navigator.pushNamed(context, '/voice-chat'),
                        borderRadius: BorderRadius.circular(16),
                        child: Column(
                          children: [
                            const Icon(Icons.smart_toy, size: 48, color: Colors.white),
                            const SizedBox(height: 12),
                            Text(
                              'Start AI Chat',
                              style: NovaTextStyles.headlineSmall.copyWith(
                                color: Colors.white,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              'Chat with your AI business assistant using voice or text',
                              style: NovaTextStyles.bodyMedium.copyWith(
                                color: Colors.white.withOpacity(0.9),
                              ),
                              textAlign: TextAlign.center,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            );
          }

          return RefreshIndicator(
            onRefresh: () => conversationProvider.loadConversations(),
            backgroundColor: NovaColors.surface,
            color: NovaColors.primary,
            child: Column(
              children: [
                // Summary Stats
                _buildSummaryStats(conversationProvider),
                
                // Conversations List
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.all(AppConstants.defaultPadding),
                    itemCount: conversationProvider.conversations.length,
                    itemBuilder: (context, index) {
                      final conversation = conversationProvider.conversations[index];
                      return ConversationListItem(
                        conversation: conversation,
                        onTap: () => _openConversation(context, conversation.id),
                        onDelete: () => _deleteConversation(context, conversation.id),
                        onShare: () => _shareConversation(context, conversation.id),
                      );
                    },
                  ),
                ),
              ],
            ),
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          Navigator.of(context).pop();
          // Navigate to voice chat tab
          DefaultTabController.of(context)?.animateTo(0);
        },
        backgroundColor: NovaColors.primary,
        child: const Icon(Icons.mic, color: Colors.white),
      ),
    );
  }

  Widget _buildSummaryStats(ConversationProvider provider) {
    return Container(
      margin: const EdgeInsets.all(AppConstants.defaultPadding),
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: NovaColors.surface,
        borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        border: Border.all(color: NovaColors.borderColor, width: 1),
      ),
      child: Row(
        children: [
          Expanded(
            child: _buildStatItem(
              'Total',
              '${provider.conversations.length}',
              Icons.chat_bubble_outline,
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: _buildStatItem(
              'This Week',
              '${provider.getConversationsThisWeek()}',
              Icons.date_range,
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: _buildStatItem(
              'Avg Length',
              '${provider.getAverageConversationLength().toStringAsFixed(1)}m',
              Icons.timer,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildStatItem(String label, String value, IconData icon) {
    return Column(
      children: [
        Icon(icon, color: NovaColors.primary, size: 24),
        const SizedBox(height: 8),
        Text(
          value,
          style: NovaTextStyles.headlineSmall.copyWith(
            color: NovaColors.textPrimary,
            fontWeight: FontWeight.bold,
          ),
        ),
        Text(
          label,
          style: NovaTextStyles.bodySmall.copyWith(
            color: NovaColors.textSecondary,
          ),
        ),
      ],
    );
  }

  void _showSearchDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: NovaColors.surface,
        title: Text(
          'Search Conversations',
          style: NovaTextStyles.headlineSmall.copyWith(
            color: NovaColors.textPrimary,
          ),
        ),
        content: TextField(
          style: NovaTextStyles.bodyMedium.copyWith(color: NovaColors.textPrimary),
          decoration: InputDecoration(
            hintText: 'Enter search terms...',
            hintStyle: NovaTextStyles.bodyMedium.copyWith(
              color: NovaColors.textSecondary,
            ),
            border: OutlineInputBorder(
              borderSide: BorderSide(color: NovaColors.borderColor),
              borderRadius: BorderRadius.circular(8),
            ),
            focusedBorder: OutlineInputBorder(
              borderSide: BorderSide(color: NovaColors.primary),
              borderRadius: BorderRadius.circular(8),
            ),
          ),
          onSubmitted: (query) {
            Navigator.of(context).pop();
            context.read<ConversationProvider>().searchConversations(query);
          },
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: Text(
              'Cancel',
              style: NovaTextStyles.buttonMedium.copyWith(
                color: NovaColors.textSecondary,
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _handleMenuSelection(BuildContext context, String value) {
    switch (value) {
      case 'clear_all':
        _showClearAllDialog(context);
        break;
      case 'export':
        _exportConversations(context);
        break;
    }
  }

  void _showClearAllDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: NovaColors.surface,
        title: Text(
          'Clear All Conversations',
          style: NovaTextStyles.headlineSmall.copyWith(
            color: NovaColors.textPrimary,
          ),
        ),
        content: Text(
          'This action cannot be undone. Are you sure you want to delete all conversations?',
          style: NovaTextStyles.bodyMedium.copyWith(
            color: NovaColors.textSecondary,
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: Text(
              'Cancel',
              style: NovaTextStyles.buttonMedium.copyWith(
                color: NovaColors.textSecondary,
              ),
            ),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.of(context).pop();
              context.read<ConversationProvider>().clearAllConversations();
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: NovaColors.error,
              foregroundColor: Colors.white,
            ),
            child: Text('Delete All', style: NovaTextStyles.buttonMedium),
          ),
        ],
      ),
    );
  }

  void _exportConversations(BuildContext context) {
    context.read<ConversationProvider>().exportConversations();
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          'Conversations exported successfully',
          style: NovaTextStyles.bodyMedium.copyWith(color: Colors.white),
        ),
        backgroundColor: NovaColors.success,
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  void _openConversation(BuildContext context, String conversationId) {
    Navigator.pushNamed(
      context,
      '/conversation-detail',
      arguments: conversationId,
    );
  }

  void _deleteConversation(BuildContext context, String conversationId) {
    context.read<ConversationProvider>().deleteConversation(conversationId);
  }

  void _shareConversation(BuildContext context, String conversationId) {
    context.read<ConversationProvider>().shareConversation(conversationId);
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          'Conversation shared',
          style: NovaTextStyles.bodyMedium.copyWith(color: Colors.white),
        ),
        backgroundColor: NovaColors.primary,
        behavior: SnackBarBehavior.floating,
      ),
    );
  }
}