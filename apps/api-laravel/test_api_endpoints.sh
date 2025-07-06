#!/bin/bash

# Laravel AdminCategoryController API Test Script
# 
# This script tests the category API endpoints using curl
# Run with: bash test_api_endpoints.sh

echo "=== Laravel Category API Endpoint Tests ==="
echo "Testing category endpoints with curl..."
echo ""

# Configuration
BASE_URL="http://localhost:8000/api"
ADMIN_EMAIL="admin@admin.com"
ADMIN_PASSWORD="password"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    if [ $2 -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1"
    fi
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Test 1: Check if server is running
echo "1. Testing server connectivity..."
response=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/auth/login" --max-time 5)
if [ $? -eq 0 ]; then
    print_status "Server is responding (HTTP $response)" 0
else
    print_status "Server is not responding or unreachable" 1
    echo "Please make sure the Laravel server is running on localhost:8000"
    exit 1
fi

# Test 2: Test public category endpoints
echo ""
echo "2. Testing public category endpoints..."

# Test categories index
echo "Testing GET /api/categories..."
response=$(curl -s -o /tmp/categories_response.json -w "%{http_code}" "$BASE_URL/categories")
if [ $response -eq 200 ]; then
    print_status "Public categories endpoint works (HTTP $response)" 0
    # Check if response contains data
    if grep -q '"data"' /tmp/categories_response.json; then
        print_status "Response contains data field" 0
    else
        print_warning "Response missing data field"
    fi
else
    print_status "Public categories endpoint failed (HTTP $response)" 1
    echo "Response body:"
    cat /tmp/categories_response.json
fi

# Test category tree
echo "Testing GET /api/categories/tree..."
response=$(curl -s -o /tmp/categories_tree_response.json -w "%{http_code}" "$BASE_URL/categories/tree")
if [ $response -eq 200 ]; then
    print_status "Category tree endpoint works (HTTP $response)" 0
else
    print_status "Category tree endpoint failed (HTTP $response)" 1
fi

# Test 3: Admin Login
echo ""
echo "3. Testing admin authentication..."
echo "Logging in as admin..."

login_response=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d "{\"email\":\"$ADMIN_EMAIL\",\"password\":\"$ADMIN_PASSWORD\"}" \
    "$BASE_URL/auth/login" \
    -w "%{http_code}")

# Extract HTTP status code (last 3 characters)
login_status="${login_response: -3}"
login_body="${login_response%???}"

if [ "$login_status" -eq 200 ]; then
    print_status "Admin login successful (HTTP $login_status)" 0
    
    # Extract token from response
    token=$(echo "$login_body" | grep -o '"token":"[^"]*' | cut -d'"' -f4)
    
    if [ -n "$token" ]; then
        print_status "Authentication token received" 0
        echo "Token: ${token:0:20}..."
    else
        print_warning "Token not found in response"
        echo "Response: $login_body"
    fi
else
    print_status "Admin login failed (HTTP $login_status)" 1
    echo "Response: $login_body"
    token=""
fi

# Test 4: Test admin category endpoints
echo ""
echo "4. Testing admin category endpoints..."

if [ -n "$token" ]; then
    # Test admin categories index
    echo "Testing GET /api/admin/categories..."
    response=$(curl -s -o /tmp/admin_categories_response.json -w "%{http_code}" \
        -H "Authorization: Bearer $token" \
        -H "Accept: application/json" \
        "$BASE_URL/admin/categories")
    
    if [ $response -eq 200 ]; then
        print_status "Admin categories endpoint works (HTTP $response)" 0
        
        # Check response structure
        if grep -q '"data"' /tmp/admin_categories_response.json; then
            print_status "Response contains data field" 0
        else
            print_warning "Response missing data field"
        fi
        
        if grep -q '"meta"' /tmp/admin_categories_response.json; then
            print_status "Response contains meta field" 0
        else
            print_warning "Response missing meta field"
        fi
        
    elif [ $response -eq 401 ]; then
        print_status "Admin categories endpoint returned 401 (authentication issue)" 1
    elif [ $response -eq 403 ]; then
        print_status "Admin categories endpoint returned 403 (authorization issue)" 1
    elif [ $response -eq 500 ]; then
        print_status "Admin categories endpoint returned 500 (server error)" 1
        echo "Server error response:"
        cat /tmp/admin_categories_response.json
    else
        print_status "Admin categories endpoint failed (HTTP $response)" 1
        echo "Response body:"
        cat /tmp/admin_categories_response.json
    fi
    
    # Test admin category stats
    echo "Testing GET /api/admin/categories/stats..."
    response=$(curl -s -o /tmp/admin_categories_stats_response.json -w "%{http_code}" \
        -H "Authorization: Bearer $token" \
        -H "Accept: application/json" \
        "$BASE_URL/admin/categories/stats")
    
    if [ $response -eq 200 ]; then
        print_status "Admin categories stats endpoint works (HTTP $response)" 0
    else
        print_status "Admin categories stats endpoint failed (HTTP $response)" 1
    fi
    
    # Test admin category tree
    echo "Testing GET /api/admin/categories/tree..."
    response=$(curl -s -o /tmp/admin_categories_tree_response.json -w "%{http_code}" \
        -H "Authorization: Bearer $token" \
        -H "Accept: application/json" \
        "$BASE_URL/admin/categories/tree")
    
    if [ $response -eq 200 ]; then
        print_status "Admin categories tree endpoint works (HTTP $response)" 0
    else
        print_status "Admin categories tree endpoint failed (HTTP $response)" 1
    fi
    
else
    print_warning "Skipping admin endpoints - no authentication token"
fi

# Test 5: Test specific category endpoint
echo ""
echo "5. Testing specific category endpoint..."

# First, get a category slug from the categories list
if [ -f /tmp/categories_response.json ]; then
    category_slug=$(grep -o '"slug":"[^"]*' /tmp/categories_response.json | head -1 | cut -d'"' -f4)
    
    if [ -n "$category_slug" ]; then
        echo "Testing GET /api/categories/$category_slug..."
        response=$(curl -s -o /tmp/category_detail_response.json -w "%{http_code}" \
            "$BASE_URL/categories/$category_slug")
        
        if [ $response -eq 200 ]; then
            print_status "Category detail endpoint works (HTTP $response)" 0
        else
            print_status "Category detail endpoint failed (HTTP $response)" 1
        fi
    else
        print_warning "No category slug found to test"
    fi
else
    print_warning "Categories list not available for testing"
fi

# Test 6: Check error responses
echo ""
echo "6. Testing error handling..."

# Test non-existent category
echo "Testing GET /api/categories/non-existent-category..."
response=$(curl -s -o /tmp/error_response.json -w "%{http_code}" \
    "$BASE_URL/categories/non-existent-category")

if [ $response -eq 404 ]; then
    print_status "404 error handling works correctly (HTTP $response)" 0
else
    print_status "Unexpected response for non-existent category (HTTP $response)" 1
fi

# Test invalid admin endpoint without auth
echo "Testing GET /api/admin/categories (without auth)..."
response=$(curl -s -o /tmp/unauth_response.json -w "%{http_code}" \
    "$BASE_URL/admin/categories")

if [ $response -eq 401 ]; then
    print_status "401 authentication error handling works (HTTP $response)" 0
else
    print_status "Unexpected response for unauthenticated admin request (HTTP $response)" 1
fi

# Summary
echo ""
echo "=== Test Summary ==="
echo "All tests completed. Review the results above for any issues."
echo ""
echo "Common issues and solutions:"
echo "- HTTP 500: Check Laravel logs in storage/logs/"
echo "- HTTP 401: Authentication token issues"
echo "- HTTP 403: User doesn't have admin privileges"
echo "- HTTP 404: Route not found or controller method missing"
echo "- Connection refused: Laravel server not running"
echo ""
echo "Response files saved in /tmp/ for debugging:"
echo "- /tmp/categories_response.json"
echo "- /tmp/admin_categories_response.json"
echo "- /tmp/admin_categories_stats_response.json"
echo "- /tmp/admin_categories_tree_response.json"
echo ""
echo "To view full responses: cat /tmp/categories_response.json"