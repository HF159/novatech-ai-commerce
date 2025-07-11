// Simple test script to verify the Laravel API is working
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

async function testAPI() {
  console.log('🔄 Testing Laravel API endpoints...');
  
  try {
    // Test 1: Products endpoint
    console.log('Testing /products...');
    const productsResponse = await axios.get(`${API_BASE_URL}/products`);
    console.log('✅ Products endpoint working:', productsResponse.data?.data?.length || 0, 'products found');
    
    // Test 2: Categories endpoint
    console.log('Testing /categories...');
    const categoriesResponse = await axios.get(`${API_BASE_URL}/categories`);
    console.log('✅ Categories endpoint working:', categoriesResponse.data?.data?.length || 0, 'categories found');
    
    // Test 3: Test login to get token
    console.log('Testing /auth/login...');
    const loginResponse = await axios.post(`${API_BASE_URL}/auth/login`, {
      email: 'admin@admin.com',
      password: 'password'
    });
    const token = loginResponse.data.token;
    console.log('✅ Login successful, token received');
    
    // Test 4: Test cart sync with auth
    console.log('Testing /cart/sync...');
    const cartSyncResponse = await axios.post(`${API_BASE_URL}/cart/sync`, {
      items: [
        {
          product: { id: 1 },
          quantity: 2
        }
      ]
    }, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
      }
    });
    console.log('✅ Cart sync working');
    
    // Test 5: Test order creation
    console.log('Testing /orders...');
    const orderResponse = await axios.post(`${API_BASE_URL}/orders`, {
      shipping_address: {
        name: 'Test User',
        address_line_1: '123 Test Street',
        city: 'Test City',
        state: 'Test State',
        postal_code: '12345',
        country: 'Test Country',
        phone: '1234567890'
      },
      payment_method: 'cash_on_delivery',
      notes: 'Test order'
    }, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
      }
    });
    console.log('✅ Order creation working:', orderResponse.data);
    
    console.log('🎉 All API tests passed!');
    
  } catch (error) {
    console.error('❌ API test failed:', error.response?.data || error.message);
    console.error('Status:', error.response?.status);
    console.error('URL:', error.config?.url);
  }
}

testAPI();