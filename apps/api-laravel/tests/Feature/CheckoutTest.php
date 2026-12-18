<?php

namespace Tests\Feature;

use App\Models\Product;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class CheckoutTest extends TestCase
{
    use RefreshDatabase;

    private function shippingAddress(): array
    {
        return [
            'name' => 'Jane Doe',
            'address_line_1' => '1 Main Street',
            'city' => 'Beirut',
            'state' => 'Beirut',
            'postal_code' => '1100',
            'country' => 'Lebanon',
        ];
    }

    public function test_user_can_add_a_product_to_the_cart(): void
    {
        $user = User::factory()->create();
        $product = Product::factory()->create(['is_active' => true, 'stock_quantity' => 10]);

        $this->postJson('/api/cart', ['product_id' => $product->id, 'quantity' => 2], $this->authHeaders($user))
            ->assertSuccessful();

        $this->assertDatabaseHas('cart_items', ['user_id' => $user->id, 'product_id' => $product->id, 'quantity' => 2]);
    }

    public function test_cart_rejects_invalid_quantity(): void
    {
        $user = User::factory()->create();
        $product = Product::factory()->create(['is_active' => true]);

        $this->postJson('/api/cart', ['product_id' => $product->id, 'quantity' => 0], $this->authHeaders($user))
            ->assertUnprocessable();
    }

    public function test_checkout_creates_an_order_and_reduces_stock(): void
    {
        $user = User::factory()->create();
        $product = Product::factory()->create(['is_active' => true, 'stock_quantity' => 10]);
        $headers = $this->authHeaders($user);

        $this->postJson('/api/cart', ['product_id' => $product->id, 'quantity' => 3], $headers)->assertSuccessful();

        $this->postJson('/api/orders', ['shipping_address' => $this->shippingAddress()], $headers)
            ->assertCreated()
            ->assertJsonPath('order.status', 'pending');

        $this->assertDatabaseHas('orders', ['user_id' => $user->id]);
        $this->assertSame(7, $product->fresh()->stock_quantity);
    }

    public function test_checkout_with_an_empty_cart_fails(): void
    {
        $user = User::factory()->create();

        $response = $this->postJson('/api/orders', ['shipping_address' => $this->shippingAddress()], $this->authHeaders($user));

        $this->assertTrue($response->status() >= 400 && $response->status() < 500);
        $this->assertDatabaseCount('orders', 0);
    }
}
