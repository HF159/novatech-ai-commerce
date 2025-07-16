const axios = require('axios');

// Test registration API endpoint
const testRegistration = async () => {
  try {
    const response = await axios.post('http://localhost:8000/api/auth/register', {
      name: 'Test User',
      email: 'test@example.com',
      password: 'TestPassword123',
      password_confirmation: 'TestPassword123',
      phone: '+961 3 123 456'
    });
    
    console.log('Registration successful:', response.data);
  } catch (error) {
    console.error('Registration failed:', error.response?.data || error.message);
  }
};

testRegistration();