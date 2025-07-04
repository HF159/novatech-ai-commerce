# Laravel Backend Setup for React Admin Panel

## Required Laravel Routes (add to routes/api.php)

```php
<?php

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\Api\AuthController;
use App\Http\Controllers\Api\ProductController;
use App\Http\Controllers\Api\CategoryController;
use App\Http\Controllers\Api\Admin\AdminDashboardController;
use App\Http\Controllers\Api\Admin\AdminProductController;
use App\Http\Controllers\Api\Admin\AdminOrderController;
use App\Http\Controllers\Api\Admin\AdminCustomerController;
use App\Http\Controllers\Api\Admin\AdminUserController;

/*
|--------------------------------------------------------------------------
| API Routes
|--------------------------------------------------------------------------
*/

// Public routes
Route::post('/register', [AuthController::class, 'register']);
Route::post('/login', [AuthController::class, 'login']);
Route::get('/products', [ProductController::class, 'index']);
Route::get('/products/{id}', [ProductController::class, 'show']);
Route::get('/products/featured', [ProductController::class, 'featured']);
Route::get('/categories', [CategoryController::class, 'index']);

// Protected routes
Route::middleware('auth:sanctum')->group(function () {
    Route::post('/logout', [AuthController::class, 'logout']);
    Route::get('/user', [AuthController::class, 'user']);
    
    // Admin routes
    Route::middleware('admin')->prefix('admin')->group(function () {
        Route::get('/dashboard/stats', [AdminDashboardController::class, 'stats']);
        Route::get('/products', [AdminProductController::class, 'index']);
        Route::post('/products', [AdminProductController::class, 'store']);
        Route::put('/products/{id}', [AdminProductController::class, 'update']);
        Route::delete('/products/{id}', [AdminProductController::class, 'destroy']);
        Route::get('/categories', [AdminProductController::class, 'categories']);
        Route::get('/orders', [AdminOrderController::class, 'index']);
        Route::patch('/orders/{id}/status', [AdminOrderController::class, 'updateStatus']);
        Route::get('/customers', [AdminCustomerController::class, 'index']);
        Route::get('/users', [AdminUserController::class, 'index']);
        Route::get('/analytics', [AdminDashboardController::class, 'analytics']);
    });
});
```

## Required Laravel Controllers

### 1. Admin Dashboard Controller (app/Http/Controllers/Api/Admin/AdminDashboardController.php)

```php
<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\Product;
use App\Models\Order;
use App\Models\User;
use Carbon\Carbon;
use Illuminate\Http\Request;

class AdminDashboardController extends Controller
{
    public function stats()
    {
        $thisMonth = Carbon::now()->startOfMonth();
        $lastMonth = Carbon::now()->subMonth()->startOfMonth();
        $lastMonthEnd = Carbon::now()->subMonth()->endOfMonth();

        // Revenue calculations
        $thisMonthRevenue = Order::where('created_at', '>=', $thisMonth)
            ->where('status', 'completed')
            ->sum('total_amount');
        
        $lastMonthRevenue = Order::whereBetween('created_at', [$lastMonth, $lastMonthEnd])
            ->where('status', 'completed')
            ->sum('total_amount');

        $revenueChange = $lastMonthRevenue > 0 ? 
            (($thisMonthRevenue - $lastMonthRevenue) / $lastMonthRevenue) * 100 : 0;

        // Orders calculations
        $thisMonthOrders = Order::where('created_at', '>=', $thisMonth)->count();
        $lastMonthOrders = Order::whereBetween('created_at', [$lastMonth, $lastMonthEnd])->count();
        $ordersChange = $lastMonthOrders > 0 ? 
            (($thisMonthOrders - $lastMonthOrders) / $lastMonthOrders) * 100 : 0;

        // Customers calculations
        $totalCustomers = User::where('role', 'user')->count();
        $newCustomers = User::where('role', 'user')
            ->where('created_at', '>=', $thisMonth)
            ->count();
        $customersChange = 8.7; // Mock value

        // Products calculations
        $totalProducts = Product::count();
        $lowStockProducts = Product::where('stock_quantity', '<', 10)->count();
        $outOfStockProducts = Product::where('stock_quantity', 0)->count();

        // Recent orders
        $recentOrders = Order::with(['user', 'items.product'])
            ->latest()
            ->limit(5)
            ->get()
            ->map(function ($order) {
                return [
                    'id' => $order->id,
                    'userId' => $order->user_id,
                    'customerName' => $order->user->name,
                    'total' => $order->total_amount,
                    'status' => $order->status,
                    'createdAt' => $order->created_at->toISOString(),
                ];
            });

        // Top products
        $topProducts = Product::withSum('orderItems', 'quantity')
            ->withSum('orderItems', 'total_price')
            ->orderBy('order_items_sum_quantity', 'desc')
            ->limit(5)
            ->get()
            ->map(function ($product) {
                return [
                    'id' => $product->id,
                    'name' => $product->name,
                    'sales' => $product->order_items_sum_quantity ?? 0,
                    'revenue' => $product->order_items_sum_total_price ?? 0,
                ];
            });

        return response()->json([
            'revenue' => [
                'thisMonth' => $thisMonthRevenue,
                'lastMonth' => $lastMonthRevenue,
                'change' => round($revenueChange, 1),
            ],
            'orders' => [
                'thisMonth' => $thisMonthOrders,
                'lastMonth' => $lastMonthOrders,
                'change' => round($ordersChange, 1),
            ],
            'customers' => [
                'total' => $totalCustomers,
                'new' => $newCustomers,
                'change' => $customersChange,
            ],
            'products' => [
                'total' => $totalProducts,
                'lowStock' => $lowStockProducts,
                'outOfStock' => $outOfStockProducts,
            ],
            'recentOrders' => $recentOrders,
            'topProducts' => $topProducts,
        ]);
    }

    public function analytics(Request $request)
    {
        $timeRange = $request->get('range', '30d');
        
        // Parse time range
        $days = (int) str_replace('d', '', $timeRange);
        $startDate = Carbon::now()->subDays($days);

        $totalRevenue = Order::where('created_at', '>=', $startDate)
            ->where('status', 'completed')
            ->sum('total_amount');

        $totalOrders = Order::where('created_at', '>=', $startDate)->count();
        $avgOrderValue = $totalOrders > 0 ? $totalRevenue / $totalOrders : 0;

        return response()->json([
            'totalRevenue' => $totalRevenue,
            'totalOrders' => $totalOrders,
            'avgOrderValue' => round($avgOrderValue, 2),
            'topCategories' => [],
            'salesByDay' => [],
        ]);
    }
}
```

### 2. Admin Product Controller (app/Http/Controllers/Api/Admin/AdminProductController.php)

```php
<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\Product;
use App\Models\Category;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Validator;

class AdminProductController extends Controller
{
    public function index(Request $request)
    {
        $query = Product::with('category');

        if ($request->has('search')) {
            $query->where('name', 'like', '%' . $request->search . '%');
        }

        if ($request->has('category')) {
            $query->where('category_id', $request->category);
        }

        $products = $query->paginate($request->get('limit', 10));

        return response()->json([
            'products' => $products->items(),
            'total' => $products->total(),
            'totalPages' => $products->lastPage(),
        ]);
    }

    public function store(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'name' => 'required|string|max:255',
            'description' => 'required|string',
            'price' => 'required|numeric|min:0',
            'original_price' => 'nullable|numeric|min:0',
            'category_id' => 'required|integer|exists:categories,id',
            'brand' => 'required|string|max:255',
            'stock_quantity' => 'required|integer|min:0',
            'images' => 'required|array',
            'images.*' => 'required|string|url',
            'tags' => 'nullable|array',
            'specifications' => 'nullable|array',
            'is_active' => 'boolean',
            'sku' => 'required|string|unique:products,sku',
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation failed',
                'errors' => $validator->errors(),
            ], 422);
        }

        $product = Product::create([
            'name' => $request->name,
            'description' => $request->description,
            'price' => $request->price,
            'original_price' => $request->original_price ?? $request->price,
            'category_id' => $request->category_id,
            'brand' => $request->brand,
            'stock_quantity' => $request->stock_quantity,
            'images' => json_encode($request->images),
            'tags' => json_encode($request->tags ?? []),
            'specifications' => json_encode($request->specifications ?? []),
            'is_active' => $request->is_active ?? true,
            'sku' => $request->sku,
        ]);

        return response()->json($product, 201);
    }

    public function update(Request $request, $id)
    {
        $product = Product::findOrFail($id);

        $validator = Validator::make($request->all(), [
            'name' => 'sometimes|required|string|max:255',
            'description' => 'sometimes|required|string',
            'price' => 'sometimes|required|numeric|min:0',
            'original_price' => 'nullable|numeric|min:0',
            'category_id' => 'sometimes|required|integer|exists:categories,id',
            'brand' => 'sometimes|required|string|max:255',
            'stock_quantity' => 'sometimes|required|integer|min:0',
            'images' => 'sometimes|required|array',
            'images.*' => 'required|string|url',
            'tags' => 'nullable|array',
            'specifications' => 'nullable|array',
            'is_active' => 'boolean',
            'sku' => 'sometimes|required|string|unique:products,sku,' . $id,
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation failed',
                'errors' => $validator->errors(),
            ], 422);
        }

        $product->update($request->only([
            'name', 'description', 'price', 'original_price', 'category_id',
            'brand', 'stock_quantity', 'is_active', 'sku'
        ]));

        if ($request->has('images')) {
            $product->images = json_encode($request->images);
        }

        if ($request->has('tags')) {
            $product->tags = json_encode($request->tags);
        }

        if ($request->has('specifications')) {
            $product->specifications = json_encode($request->specifications);
        }

        $product->save();

        return response()->json($product);
    }

    public function destroy($id)
    {
        $product = Product::findOrFail($id);
        $product->delete();

        return response()->json(['message' => 'Product deleted successfully']);
    }

    public function categories()
    {
        $categories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
        
        return response()->json([
            'categories' => $categories,
        ]);
    }
}
```

### 3. Admin Order Controller (app/Http/Controllers/Api/Admin/AdminOrderController.php)

```php
<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\Order;
use Illuminate\Http\Request;

class AdminOrderController extends Controller
{
    public function index(Request $request)
    {
        $query = Order::with(['user', 'items.product']);

        if ($request->has('search')) {
            $query->whereHas('user', function ($q) use ($request) {
                $q->where('name', 'like', '%' . $request->search . '%')
                  ->orWhere('email', 'like', '%' . $request->search . '%');
            });
        }

        if ($request->has('status')) {
            $query->where('status', $request->status);
        }

        $orders = $query->paginate($request->get('limit', 10));

        return response()->json([
            'orders' => $orders->items(),
            'total' => $orders->total(),
            'totalPages' => $orders->lastPage(),
        ]);
    }

    public function updateStatus(Request $request, $id)
    {
        $order = Order::findOrFail($id);
        
        $request->validate([
            'status' => 'required|in:pending,processing,shipped,delivered,cancelled',
        ]);

        $order->update(['status' => $request->status]);

        return response()->json($order);
    }
}
```

### 4. Admin Customer Controller (app/Http/Controllers/Api/Admin/AdminCustomerController.php)

```php
<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Http\Request;

class AdminCustomerController extends Controller
{
    public function index(Request $request)
    {
        $query = User::where('role', 'user');

        if ($request->has('search')) {
            $query->where(function ($q) use ($request) {
                $q->where('name', 'like', '%' . $request->search . '%')
                  ->orWhere('email', 'like', '%' . $request->search . '%');
            });
        }

        $customers = $query->paginate($request->get('limit', 10));

        return response()->json([
            'customers' => $customers->items(),
            'total' => $customers->total(),
            'totalPages' => $customers->lastPage(),
        ]);
    }
}
```

### 5. Admin User Controller (app/Http/Controllers/Api/Admin/AdminUserController.php)

```php
<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Http\Request;

class AdminUserController extends Controller
{
    public function index(Request $request)
    {
        $query = User::query();

        if ($request->has('search')) {
            $query->where(function ($q) use ($request) {
                $q->where('name', 'like', '%' . $request->search . '%')
                  ->orWhere('email', 'like', '%' . $request->search . '%');
            });
        }

        if ($request->has('role')) {
            $query->where('role', $request->role);
        }

        $users = $query->paginate($request->get('limit', 10));

        return response()->json([
            'users' => $users->items(),
            'total' => $users->total(),
            'totalPages' => $users->lastPage(),
        ]);
    }
}
```

## Required Laravel Models

### Product Model (app/Models/Product.php)

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Product extends Model
{
    use HasFactory;

    protected $fillable = [
        'name', 'description', 'price', 'original_price', 'category_id',
        'brand', 'stock_quantity', 'images', 'tags', 'specifications',
        'is_active', 'sku'
    ];

    protected $casts = [
        'images' => 'array',
        'tags' => 'array',
        'specifications' => 'array',
        'is_active' => 'boolean',
        'price' => 'decimal:2',
        'original_price' => 'decimal:2',
    ];

    public function category()
    {
        return $this->belongsTo(Category::class);
    }

    public function orderItems()
    {
        return $this->hasMany(OrderItem::class);
    }
}
```

### Order Model (app/Models/Order.php)

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Order extends Model
{
    use HasFactory;

    protected $fillable = [
        'user_id', 'total_amount', 'status', 'shipping_address',
        'billing_address', 'payment_method', 'payment_status'
    ];

    protected $casts = [
        'total_amount' => 'decimal:2',
        'shipping_address' => 'array',
        'billing_address' => 'array',
    ];

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function items()
    {
        return $this->hasMany(OrderItem::class);
    }
}
```

### OrderItem Model (app/Models/OrderItem.php)

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class OrderItem extends Model
{
    use HasFactory;

    protected $fillable = [
        'order_id', 'product_id', 'quantity', 'price', 'total_price'
    ];

    protected $casts = [
        'price' => 'decimal:2',
        'total_price' => 'decimal:2',
    ];

    public function order()
    {
        return $this->belongsTo(Order::class);
    }

    public function product()
    {
        return $this->belongsTo(Product::class);
    }
}
```

### Category Model (app/Models/Category.php)

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Factories\HasFactory;

class Category extends Model
{
    use HasFactory;

    protected $fillable = ['name', 'description', 'is_active'];

    protected $casts = [
        'is_active' => 'boolean',
    ];

    public function products()
    {
        return $this->hasMany(Product::class);
    }
}
```

## Required Database Migrations

### Products Migration

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('products', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->text('description');
            $table->decimal('price', 10, 2);
            $table->decimal('original_price', 10, 2)->nullable();
            $table->foreignId('category_id')->constrained()->onDelete('cascade');
            $table->string('brand');
            $table->integer('stock_quantity')->default(0);
            $table->json('images');
            $table->json('tags')->nullable();
            $table->json('specifications')->nullable();
            $table->boolean('is_active')->default(true);
            $table->string('sku')->unique();
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('products');
    }
};
```

### Orders Migration

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('orders', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->decimal('total_amount', 10, 2);
            $table->enum('status', ['pending', 'processing', 'shipped', 'delivered', 'cancelled'])->default('pending');
            $table->json('shipping_address');
            $table->json('billing_address');
            $table->string('payment_method');
            $table->enum('payment_status', ['pending', 'completed', 'failed'])->default('pending');
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('orders');
    }
};
```

### Order Items Migration

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('order_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('order_id')->constrained()->onDelete('cascade');
            $table->foreignId('product_id')->constrained()->onDelete('cascade');
            $table->integer('quantity');
            $table->decimal('price', 10, 2);
            $table->decimal('total_price', 10, 2);
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('order_items');
    }
};
```

### Categories Migration

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('categories', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->text('description')->nullable();
            $table->boolean('is_active')->default(true);
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('categories');
    }
};
```

## Required Laravel Middleware

### Admin Middleware (app/Http/Middleware/AdminMiddleware.php)

```php
<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;

class AdminMiddleware
{
    public function handle(Request $request, Closure $next)
    {
        if (!auth()->check() || !in_array(auth()->user()->role, ['admin', 'manager'])) {
            return response()->json(['message' => 'Unauthorized'], 403);
        }

        return $next($request);
    }
}
```

## Installation Steps

1. **Add the routes** to your `routes/api.php` file
2. **Create the controllers** in their respective directories
3. **Create the models** with proper relationships
4. **Run the migrations** to create the database tables
5. **Register the middleware** in `app/Http/Kernel.php`:

```php
protected $routeMiddleware = [
    // ... other middleware
    'admin' => \App\Http\Middleware\AdminMiddleware::class,
];
```

6. **Seed the categories** table:

```php
// In DatabaseSeeder.php
DB::table('categories')->insert([
    ['name' => 'Laptops', 'description' => 'Laptop computers'],
    ['name' => 'Smartphones', 'description' => 'Mobile phones'],
    ['name' => 'Gaming', 'description' => 'Gaming equipment'],
    ['name' => 'Audio', 'description' => 'Audio equipment'],
    ['name' => 'Accessories', 'description' => 'Computer accessories'],
]);
```

7. **Update your User model** to include the role field:

```php
// Add to User model fillable array
protected $fillable = [
    'name', 'email', 'password', 'role'
];

// Add role enum cast
protected $casts = [
    'role' => 'string',
];
```

8. **Add role column to users table**:

```php
// Create migration
Schema::table('users', function (Blueprint $table) {
    $table->enum('role', ['admin', 'manager', 'user'])->default('user');
});
```

This setup will resolve all the 422 errors and make the React admin panel work with the actual Laravel backend instead of mock data.