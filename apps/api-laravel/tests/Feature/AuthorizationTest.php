<?php

namespace Tests\Feature;

use App\Models\Order;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class AuthorizationTest extends TestCase
{
    use RefreshDatabase;

    public function test_customers_cannot_list_users(): void
    {
        $customer = User::factory()->create();

        $this->getJson('/api/users?role=user', $this->authHeaders($customer))->assertForbidden();
    }

    public function test_admins_can_list_users(): void
    {
        $admin = User::factory()->create(['role' => User::ROLE_ADMIN]);

        $this->getJson('/api/users', $this->authHeaders($admin))->assertOk();
    }

    public function test_customers_cannot_create_products(): void
    {
        $customer = User::factory()->create();

        $this->postJson('/api/products', ['name' => 'Hack'], $this->authHeaders($customer))->assertForbidden();
    }

    public function test_customers_cannot_read_other_customers_orders(): void
    {
        $alice = User::factory()->create();
        $bob = User::factory()->create();
        Order::factory()->create(['user_id' => $bob->id]);

        $this->getJson("/api/users/{$bob->id}/orders", $this->authHeaders($alice))->assertForbidden();
    }

    public function test_customers_cannot_cancel_other_customers_orders(): void
    {
        $alice = User::factory()->create();
        $order = Order::factory()->create(['user_id' => User::factory()->create()->id, 'status' => 'pending']);

        $this->patchJson("/api/orders/{$order->id}/status", ['status' => 'cancelled'], $this->authHeaders($alice))
            ->assertForbidden();
        $this->assertSame('pending', $order->fresh()->status);
    }
}
