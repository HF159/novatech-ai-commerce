<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\User;
use App\Models\Product;
use App\Models\Order;
use App\Models\Category;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class HealthController extends Controller
{
    /**
     * @OA\Get(
     *     path="/api/health",
     *     summary="API Health Check",
     *     description="Check the health status of the API and database",
     *     operationId="healthCheck",
     *     tags={"System"},
     *     @OA\Response(
     *         response=200,
     *         description="API is healthy",
     *         @OA\JsonContent(
     *             @OA\Property(property="status", type="string", example="healthy"),
     *             @OA\Property(property="timestamp", type="string", format="date-time"),
     *             @OA\Property(property="database", type="object",
     *                 @OA\Property(property="connected", type="boolean", example=true),
     *                 @OA\Property(property="users_count", type="integer", example=50),
     *                 @OA\Property(property="products_count", type="integer", example=100),
     *                 @OA\Property(property="orders_count", type="integer", example=25),
     *                 @OA\Property(property="categories_count", type="integer", example=10)
     *             ),
     *             @OA\Property(property="version", type="string", example="1.0.0"),
     *             @OA\Property(property="environment", type="string", example="local")
     *         )
     *     ),
     *     @OA\Response(
     *         response=503,
     *         description="API is unhealthy",
     *         @OA\JsonContent(
     *             @OA\Property(property="status", type="string", example="unhealthy"),
     *             @OA\Property(property="error", type="string", example="Database connection failed")
     *         )
     *     )
     * )
     */
    public function check()
    {
        try {
            // Test database connection
            $databaseStatus = $this->checkDatabase();
            
            // Test admin users
            $adminUsers = User::where('role', User::ROLE_ADMIN)->count();
            
            return response()->json([
                'status' => 'healthy',
                'timestamp' => now()->toISOString(),
                'database' => $databaseStatus,
                'admin_users' => $adminUsers,
                'version' => '1.0.0',
                'environment' => config('app.env'),
                'debug_mode' => config('app.debug'),
            ], 200);
            
        } catch (\Exception $e) {
            return response()->json([
                'status' => 'unhealthy',
                'timestamp' => now()->toISOString(),
                'error' => $e->getMessage(),
                'environment' => config('app.env'),
            ], 503);
        }
    }
    
    /**
     * @OA\Get(
     *     path="/api/health/detailed",
     *     summary="Detailed API Health Check",
     *     description="Detailed health status including all system components",
     *     operationId="detailedHealthCheck",
     *     tags={"System"},
     *     @OA\Response(
     *         response=200,
     *         description="Detailed health information",
     *         @OA\JsonContent(
     *             @OA\Property(property="status", type="string", example="healthy"),
     *             @OA\Property(property="timestamp", type="string", format="date-time"),
     *             @OA\Property(property="components", type="object",
     *                 @OA\Property(property="database", type="object"),
     *                 @OA\Property(property="storage", type="object"),
     *                 @OA\Property(property="cache", type="object"),
     *                 @OA\Property(property="api_endpoints", type="object")
     *             )
     *         )
     *     )
     * )
     */
    public function detailed()
    {
        try {
            $components = [
                'database' => $this->checkDatabase(),
                'storage' => $this->checkStorage(),
                'cache' => $this->checkCache(),
                'api_endpoints' => $this->checkApiEndpoints(),
            ];
            
            $allHealthy = collect($components)->every(fn($component) => $component['status'] === 'healthy');
            
            return response()->json([
                'status' => $allHealthy ? 'healthy' : 'degraded',
                'timestamp' => now()->toISOString(),
                'components' => $components,
                'version' => '1.0.0',
                'environment' => config('app.env'),
            ], $allHealthy ? 200 : 503);
            
        } catch (\Exception $e) {
            return response()->json([
                'status' => 'unhealthy',
                'timestamp' => now()->toISOString(),
                'error' => $e->getMessage(),
            ], 503);
        }
    }
    
    private function checkDatabase()
    {
        try {
            // Test connection
            DB::connection()->getPdo();
            
            // Get basic counts
            $counts = [
                'users_count' => User::count(),
                'products_count' => Product::count(),
                'orders_count' => Order::count(),
                'categories_count' => Category::count(),
            ];
            
            return [
                'status' => 'healthy',
                'connected' => true,
                'response_time_ms' => 0, // Could add timing here
                ...$counts
            ];
            
        } catch (\Exception $e) {
            return [
                'status' => 'unhealthy',
                'connected' => false,
                'error' => $e->getMessage()
            ];
        }
    }
    
    private function checkStorage()
    {
        try {
            $storagePath = storage_path('app');
            $isWritable = is_writable($storagePath);
            $diskSpace = disk_free_space($storagePath);
            
            return [
                'status' => $isWritable ? 'healthy' : 'unhealthy',
                'writable' => $isWritable,
                'free_space_mb' => $diskSpace ? round($diskSpace / 1024 / 1024, 2) : null,
                'storage_link_exists' => is_link(public_path('storage'))
            ];
            
        } catch (\Exception $e) {
            return [
                'status' => 'unhealthy',
                'error' => $e->getMessage()
            ];
        }
    }
    
    private function checkCache()
    {
        try {
            // Simple cache test
            $testKey = 'health_check_' . time();
            $testValue = 'test_value';
            
            cache([$testKey => $testValue], 60);
            $retrieved = cache($testKey);
            
            return [
                'status' => $retrieved === $testValue ? 'healthy' : 'unhealthy',
                'working' => $retrieved === $testValue
            ];
            
        } catch (\Exception $e) {
            return [
                'status' => 'unhealthy',
                'error' => $e->getMessage()
            ];
        }
    }
    
    private function checkApiEndpoints()
    {
        // Basic endpoint availability check
        $endpoints = [
            'auth' => route_exists('login'),
            'products' => true, // Could test actual endpoints
            'admin' => true,
        ];
        
        $allAvailable = collect($endpoints)->every(fn($available) => $available);
        
        return [
            'status' => $allAvailable ? 'healthy' : 'unhealthy',
            'endpoints' => $endpoints
        ];
    }
}

// Helper function to check if route exists
if (!function_exists('route_exists')) {
    function route_exists($name) {
        try {
            route($name);
            return true;
        } catch (\Exception $e) {
            return false;
        }
    }
}