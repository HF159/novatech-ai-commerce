import 'package:flutter/material.dart';
import '../../../app/theme/nova_colors.dart';
import '../../../app/theme/nova_text_styles.dart';

class NotificationFilter extends StatelessWidget {
  final String? selectedType;
  final String? selectedStatus;
  final String? selectedActionStatus;
  final Function(String?) onTypeChanged;
  final Function(String?) onStatusChanged;
  final Function(String?) onActionStatusChanged;
  final VoidCallback onClearFilters;

  const NotificationFilter({
    super.key,
    this.selectedType,
    this.selectedStatus,
    this.selectedActionStatus,
    required this.onTypeChanged,
    required this.onStatusChanged,
    required this.onActionStatusChanged,
    required this.onClearFilters,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      color: NovaColors.backgroundDark,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(
                'Filter Notifications',
                style: NovaTextStyles.heading3.copyWith(
                  color: NovaColors.textPrimary,
                ),
              ),
              const Spacer(),
              if (_hasActiveFilters())
                TextButton(
                  onPressed: onClearFilters,
                  child: Text(
                    'Clear All',
                    style: NovaTextStyles.bodyText2.copyWith(
                      color: NovaColors.primary,
                    ),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 16),
          _buildTypeFilter(),
          const SizedBox(height: 16),
          _buildStatusFilter(),
          const SizedBox(height: 16),
          _buildActionStatusFilter(),
        ],
      ),
    );
  }

  Widget _buildTypeFilter() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Type',
          style: NovaTextStyles.bodyText1.copyWith(
            color: NovaColors.textPrimary,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          children: [
            _buildFilterChip(
              'All',
              selectedType == null,
              () => onTypeChanged(null),
            ),
            _buildFilterChip(
              'Action Required',
              selectedType == 'action_required',
              () => onTypeChanged('action_required'),
            ),
            _buildFilterChip(
              'Reports',
              selectedType == 'report_generated',
              () => onTypeChanged('report_generated'),
            ),
            _buildFilterChip(
              'Business Alerts',
              selectedType == 'business_alert',
              () => onTypeChanged('business_alert'),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildStatusFilter() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Status',
          style: NovaTextStyles.bodyText1.copyWith(
            color: NovaColors.textPrimary,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          children: [
            _buildFilterChip(
              'All',
              selectedStatus == null,
              () => onStatusChanged(null),
            ),
            _buildFilterChip(
              'Unread',
              selectedStatus == 'unread',
              () => onStatusChanged('unread'),
            ),
            _buildFilterChip(
              'Read',
              selectedStatus == 'read',
              () => onStatusChanged('read'),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildActionStatusFilter() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Action Status',
          style: NovaTextStyles.bodyText1.copyWith(
            color: NovaColors.textPrimary,
            fontWeight: FontWeight.w600,
          ),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          children: [
            _buildFilterChip(
              'All',
              selectedActionStatus == null,
              () => onActionStatusChanged(null),
            ),
            _buildFilterChip(
              'Pending',
              selectedActionStatus == 'pending',
              () => onActionStatusChanged('pending'),
            ),
            _buildFilterChip(
              'Approved',
              selectedActionStatus == 'approved',
              () => onActionStatusChanged('approved'),
            ),
            _buildFilterChip(
              'Rejected',
              selectedActionStatus == 'rejected',
              () => onActionStatusChanged('rejected'),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildFilterChip(String label, bool isSelected, VoidCallback onTap) {
    return FilterChip(
      label: Text(
        label,
        style: NovaTextStyles.bodyText2.copyWith(
          color: isSelected ? Colors.white : NovaColors.textSecondary,
          fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
        ),
      ),
      selected: isSelected,
      onSelected: (_) => onTap(),
      selectedColor: NovaColors.primary,
      backgroundColor: NovaColors.cardDark,
      side: BorderSide(
        color: isSelected ? NovaColors.primary : NovaColors.textSecondary.withOpacity(0.3),
      ),
    );
  }

  bool _hasActiveFilters() {
    return selectedType != null || selectedStatus != null || selectedActionStatus != null;
  }
}
