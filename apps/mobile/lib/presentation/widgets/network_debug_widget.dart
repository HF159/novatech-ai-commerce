import 'package:flutter/material.dart';
import '../../app/theme/nova_colors.dart';
import '../../app/theme/nova_text_styles.dart';
import '../../utils/network_debug_helper.dart';
import '../../core/constants/api_endpoints.dart';

/// Debug widget for testing network connectivity
class NetworkDebugWidget extends StatefulWidget {
  const NetworkDebugWidget({super.key});

  @override
  State<NetworkDebugWidget> createState() => _NetworkDebugWidgetState();
}

class _NetworkDebugWidgetState extends State<NetworkDebugWidget> {
  bool _isRunning = false;
  List<String> _results = [];
  Map<String, dynamic>? _networkInfo;

  @override
  void initState() {
    super.initState();
    _loadNetworkInfo();
  }

  Future<void> _loadNetworkInfo() async {
    final info = await NetworkDebugHelper.getNetworkInfo();
    setState(() {
      _networkInfo = info;
    });
  }

  Future<void> _runDiagnostics() async {
    setState(() {
      _isRunning = true;
      _results.clear();
    });

    // Capture console output (simplified)
    print('🧪 Running network diagnostics from Flutter app...');
    
    try {
      // Test each endpoint
      final endpoints = [
        {'name': 'FastAPI Health', 'url': ApiEndpoints.health},
        {'name': 'Available Voices', 'url': ApiEndpoints.availableVoices},
        {'name': 'FastAPI Base', 'url': ApiEndpoints.fastApiBaseUrl},
        {'name': 'Laravel Base', 'url': ApiEndpoints.laravelBaseUrl},
      ];

      for (final endpoint in endpoints) {
        final name = endpoint['name']!;
        final url = endpoint['url']!;
        
        setState(() {
          _results.add('Testing $name...');
        });

        final success = await NetworkDebugHelper.testEndpoint(name, url);
        
        setState(() {
          _results.add(success ? '✅ $name: SUCCESS' : '❌ $name: FAILED');
        });
        
        // Small delay to show progress
        await Future.delayed(const Duration(milliseconds: 500));
      }

      setState(() {
        _results.add('');
        _results.add('🏁 Diagnostics complete!');
        if (_results.where((r) => r.contains('✅')).length == endpoints.length) {
          _results.add('🎉 All endpoints working!');
        } else {
          _results.add('⚠️ Some endpoints failed. Check server status.');
        }
      });

    } catch (e) {
      setState(() {
        _results.add('❌ Diagnostics failed: $e');
      });
    }

    setState(() {
      _isRunning = false;
    });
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
                  color: Colors.blue.withOpacity(0.2),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Icon(
                  Icons.network_check,
                  color: Colors.blue,
                  size: 18,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Network Diagnostics',
                      style: NovaTextStyles.headlineSmall.copyWith(
                        color: Colors.white,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    Text(
                      'Test API connectivity',
                      style: NovaTextStyles.bodySmall.copyWith(
                        color: Colors.white.withOpacity(0.7),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          
          const SizedBox(height: 20),
          
          // Current Configuration
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF21262D),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Current Configuration:',
                  style: NovaTextStyles.bodySmall.copyWith(
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 8),
                ..._buildConfigurationInfo(),
              ],
            ),
          ),
          
          const SizedBox(height: 16),
          
          // Test Button
          SizedBox(
            width: double.infinity,
            child: ElevatedButton.icon(
              onPressed: _isRunning ? null : _runDiagnostics,
              icon: _isRunning 
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                      ),
                    )
                  : const Icon(Icons.play_arrow),
              label: Text(_isRunning ? 'Running Tests...' : 'Run Diagnostics'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.blue,
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(vertical: 12),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(8),
                ),
              ),
            ),
          ),
          
          // Results
          if (_results.isNotEmpty) ...[
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: const Color(0xFF0D1117),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(
                  color: Colors.white.withOpacity(0.1),
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Test Results:',
                    style: NovaTextStyles.bodySmall.copyWith(
                      color: Colors.white,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Container(
                    constraints: const BoxConstraints(maxHeight: 200),
                    child: SingleChildScrollView(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: _results.map((result) => Padding(
                          padding: const EdgeInsets.only(bottom: 4),
                          child: Text(
                            result,
                            style: NovaTextStyles.bodySmall.copyWith(
                              color: result.contains('✅') 
                                  ? Colors.green
                                  : result.contains('❌')
                                      ? Colors.red
                                      : result.contains('⚠️')
                                          ? Colors.orange
                                          : Colors.white.withOpacity(0.8),
                              fontFamily: 'monospace',
                            ),
                          ),
                        )).toList(),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
          
          // Troubleshooting Tips
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.orange.withOpacity(0.1),
              borderRadius: BorderRadius.circular(8),
              border: Border.all(
                color: Colors.orange.withOpacity(0.3),
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(Icons.info_outline, color: Colors.orange, size: 16),
                    const SizedBox(width: 8),
                    Text(
                      'Troubleshooting Tips:',
                      style: NovaTextStyles.bodySmall.copyWith(
                        color: Colors.orange,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                ...{
                  '• Check servers are running on ports 8000 & 8002',
                  '• Verify computer IP address (currently using 192.168.111.252)',
                  '• Ensure firewall allows connections',
                  '• For emulator: Use computer IP, not localhost',
                  '• For physical device: Must be on same WiFi network',
                }.map((tip) => Padding(
                  padding: const EdgeInsets.only(bottom: 2),
                  child: Text(
                    tip,
                    style: NovaTextStyles.bodySmall.copyWith(
                      color: Colors.orange,
                    ),
                  ),
                )),
              ],
            ),
          ),
        ],
      ),
    );
  }

  List<Widget> _buildConfigurationInfo() {
    final info = [
      'FastAPI: ${ApiEndpoints.fastApiBaseUrl}',
      'Laravel: ${ApiEndpoints.laravelBaseUrl}',
      'WebSocket: ${ApiEndpoints.webSocketBase}',
    ];

    return info.map((item) => Padding(
      padding: const EdgeInsets.only(bottom: 2),
      child: Text(
        item,
        style: NovaTextStyles.bodySmall.copyWith(
          color: Colors.white.withOpacity(0.8),
          fontFamily: 'monospace',
        ),
      ),
    )).toList();
  }
}