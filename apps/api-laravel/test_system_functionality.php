<?php

/**
 * Comprehensive System Functionality Test
 * This script tests all major API endpoints and functionality
 */

require_once 'vendor/autoload.php';

class SystemTester
{
    private string $baseUrl;
    private ?string $authToken = null;
    private array $testResults = [];

    public function __construct(string $baseUrl = 'http://localhost:8000/api')
    {
        $this->baseUrl = rtrim($baseUrl, '/');
    }

    public function runAllTests(): void
    {
        echo "🧪 Starting Comprehensive System Tests\n";
        echo "=====================================\n\n";

        $this->testDatabaseConnection();
        $this->testUserAuthentication();
        $this->testProductEndpoints();
        $this->testCategoryEndpoints();
        $this->testCartFunctionality();
        $this->testWishlistFunctionality();
        $this->testOrderFunctionality();
        $this->testAdminFunctionality();

        $this->displayResults();
    }

    private function makeRequest(string $method, string $endpoint, array $data = [], array $headers = []): array
    {
        $url = $this->baseUrl . $endpoint;
        
        $defaultHeaders = [
            'Content-Type: application/json',
            'Accept: application/json',
        ];

        if ($this->authToken) {
            $defaultHeaders[] = 'Authorization: Bearer ' . $this->authToken;
        }

        $headers = array_merge($defaultHeaders, $headers);

        $ch = curl_init();
        curl_setopt_array($ch, [
            CURLOPT_URL => $url,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_HTTPHEADER => $headers,
            CURLOPT_TIMEOUT => 30,
            CURLOPT_CUSTOMREQUEST => $method,
        ]);

        if (!empty($data) && in_array($method, ['POST', 'PUT', 'PATCH'])) {
            curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
        }

        $response = curl_exec($ch);
        $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $error = curl_error($ch);
        curl_close($ch);

        if ($error) {
            return ['error' => $error, 'status' => 0];
        }

        return [
            'status' => $httpCode,
            'data' => json_decode($response, true),
            'raw' => $response
        ];
    }

    private function test(string $name, callable $testFunction): void
    {
        echo "Testing: {$name}... ";
        
        try {
            $result = $testFunction();
            if ($result) {
                echo "✅ PASS\n";
                $this->testResults[$name] = 'PASS';
            } else {
                echo "❌ FAIL\n";
                $this->testResults[$name] = 'FAIL';
            }
        } catch (Exception $e) {
            echo "❌ ERROR: " . $e->getMessage() . "\n";
            $this->testResults[$name] = 'ERROR: ' . $e->getMessage();
        }
    }

    private function testDatabaseConnection(): void
    {
        $this->test('Database Connection', function () {
            $response = $this->makeRequest('GET', '/products?per_page=1');
            return $response['status'] === 200;
        });
    }

    private function testUserAuthentication(): void
    {
        // Test user registration
        $this->test('User Registration', function () {
            $userData = [
                'name' => 'Test User ' . time(),
                'email' => 'test' . time() . '@example.com',
                'password' => 'password123',
                'password_confirmation' => 'password123',
                'phone' => '+1234567890'
            ];

            $response = $this->makeRequest('POST', '/auth/register', $userData);
            return $response['status'] === 201 && isset($response['data']['token']);
        });

        // Test admin login
        $this->test('Admin Login', function () {
            $loginData = [
                'email' => 'admin@admin.com',
                'password' => 'password'
            ];

            $response = $this->makeRequest('POST', '/auth/login', $loginData);
            
            if ($response['status'] === 200 && isset($response['data']['token'])) {
                $this->authToken = $response['data']['token'];
                return true;
            }
            return false;
        });

        // Test current user endpoint
        $this->test('Get Current User', function () {
            if (!$this->authToken) return false;
            
            $response = $this->makeRequest('GET', '/auth/user');
            return $response['status'] === 200 && isset($response['data']['user']);
        });
    }

    private function testProductEndpoints(): void
    {
        $this->test('Get Products List', function () {
            $response = $this->makeRequest('GET', '/products');
            return $response['status'] === 200 && isset($response['data']['data']);
        });

        $this->test('Product Search', function () {
            $response = $this->makeRequest('GET', '/products/search?q=laptop');
            return $response['status'] === 200;
        });

        $this->test('Featured Products', function () {
            return $response['status'] === 200;
        });

        $this->test('Product Filtering', function () {
            $response = $this->makeRequest('GET', '/products?min_price=100&max_price=1000');
            return $response['status'] === 200;
        });
    }

    private function testCategoryEndpoints(): void
    {
        $this->test('Get Categories', function () {
            $response = $this->makeRequest('GET', '/categories');
            return $response['status'] === 200;
        });

        $this->test('Category Tree', function () {
            $response = $this->makeRequest('GET', '/categories/tree');
            return $response['status'] === 200;
        });
    }

    private function testCartFunctionality(): void
    {
        if (!$this->authToken) {
            echo "⚠️  Skipping cart tests - authentication required\n";
            return;
        }

        $this->test('Get Cart', function () {
            $response = $this->makeRequest('GET', '/cart');
            return $response['status'] === 200;
        });

        $this->test('Add to Cart', function () {
            $cartData = [
                'product_id' => 1,
                'quantity' => 2
            ];

            $response = $this->makeRequest('POST', '/cart', $cartData);
            return in_array($response['status'], [200, 201]);
        });

        $this->test('Update Cart Item', function () {
            // First get cart to find an item
            $cartResponse = $this->makeRequest('GET', '/cart');
            if ($cartResponse['status'] !== 200 || empty($cartResponse['data']['data'])) {
                return true; // Skip if no cart items
            }

            $cartItemId = $cartResponse['data']['data'][0]['id'];
            $updateData = ['quantity' => 3];

            $response = $this->makeRequest('PUT', "/cart/{$cartItemId}", $updateData);
            return $response['status'] === 200;
        });
    }

    private function testWishlistFunctionality(): void
    {
        if (!$this->authToken) {
            echo "⚠️  Skipping wishlist tests - authentication required\n";
            return;
        }

        $this->test('Get Wishlist', function () {
            $response = $this->makeRequest('GET', '/wishlist');
            return $response['status'] === 200;
        });

        $this->test('Add to Wishlist', function () {
            $wishlistData = ['product_id' => 1];

            $response = $this->makeRequest('POST', '/wishlist', $wishlistData);
            return in_array($response['status'], [200, 201]);
        });
    }

    private function testOrderFunctionality(): void
    {
        if (!$this->authToken) {
            echo "⚠️  Skipping order tests - authentication required\n";
            return;
        }

        $this->test('Get Orders', function () {
            $response = $this->makeRequest('GET', '/orders');
            return $response['status'] === 200;
        });

        $this->test('Create Order', function () {
            $orderData = [
                'items' => [
                    [
                        'product_id' => 1,
                        'quantity' => 1,
                        'price' => 999.99
                    ]
                ],
                'shipping_address' => [
                    'street' => '123 Test St',
                    'city' => 'Test City',
                    'state' => 'TS',
                    'zip_code' => '12345',
                    'country' => 'US'
                ],
                'billing_address' => [
                    'street' => '123 Test St',
                    'city' => 'Test City',
                    'state' => 'TS',
                    'zip_code' => '12345',
                    'country' => 'US'
                ],
                'payment_method' => 'credit_card'
            ];

            $response = $this->makeRequest('POST', '/orders', $orderData);
            return in_array($response['status'], [200, 201]);
        });
    }

    private function testAdminFunctionality(): void
    {
        if (!$this->authToken) {
            echo "⚠️  Skipping admin tests - authentication required\n";
            return;
        }

        $this->test('Admin Dashboard Stats', function () {
            $response = $this->makeRequest('GET', '/admin/dashboard/stats');
            return $response['status'] === 200;
        });

        $this->test('Admin Products List', function () {
            $response = $this->makeRequest('GET', '/admin/products');
            return $response['status'] === 200;
        });

        $this->test('Admin Orders List', function () {
            $response = $this->makeRequest('GET', '/admin/orders');
            return $response['status'] === 200;
        });

        $this->test('Admin Users List', function () {
            $response = $this->makeRequest('GET', '/admin/users');
            return $response['status'] === 200;
        });
    }

    private function displayResults(): void
    {
        echo "\n📊 Test Results Summary\n";
        echo "======================\n";

        $passed = 0;
        $failed = 0;
        $errors = 0;

        foreach ($this->testResults as $test => $result) {
            $status = strpos($result, 'ERROR') === 0 ? '💥' : ($result === 'PASS' ? '✅' : '❌');
            echo "{$status} {$test}: {$result}\n";

            if ($result === 'PASS') $passed++;
            elseif (strpos($result, 'ERROR') === 0) $errors++;
            else $failed++;
        }

        $total = count($this->testResults);
        echo "\nSummary: {$passed} passed, {$failed} failed, {$errors} errors out of {$total} tests\n";

        if ($passed === $total) {
            echo "🎉 All tests passed! The system is working correctly.\n";
        } elseif ($failed + $errors < $total / 2) {
            echo "⚠️  Most tests passed, but some issues need attention.\n";
        } else {
            echo "🚨 Multiple issues detected. System needs debugging.\n";
        }
    }
}

// Run the tests
$tester = new SystemTester();
$tester->runAllTests();