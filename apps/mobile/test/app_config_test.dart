import 'package:flutter_test/flutter_test.dart';

import 'package:nova_tech_business_ai/core/config/app_config.dart';

void main() {
  group('AppConfig', () {
    test('service URLs use the configured ports', () {
      expect(AppConfig.fastApiBaseUrl, endsWith(':${AppConfig.fastApiPort}'));
      expect(AppConfig.laravelBaseUrl, endsWith(':${AppConfig.laravelPort}'));
    });

    test('service URLs are http(s)', () {
      expect(Uri.parse(AppConfig.fastApiBaseUrl).scheme, anyOf('http', 'https'));
      expect(Uri.parse(AppConfig.laravelBaseUrl).scheme, anyOf('http', 'https'));
    });
  });
}
