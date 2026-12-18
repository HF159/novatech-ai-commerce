"""
Test Product Reference System

This file demonstrates how the new product reference system works
and provides examples for frontend integration.
"""

import json
from app.utils.product_reference_formatter import product_formatter, ProductReference, CategoryReference

# Example: Mock AI response with function calls
def test_product_reference_formatting():
    """
    Test the product reference formatting system
    """
    
    # Mock AI response content (verbose)
    ai_content = """I found some great wireless headphones for you! Here are some products I found:

1. Sony WH-1000XM4 - $299.99
   - Excellent noise cancellation
   - 30-hour battery life
   - Premium sound quality

2. Bose QuietComfort 35 II - $199.99
   - Comfortable for long wear
   - Great noise cancellation
   - Voice assistant integration

3. Apple AirPods Pro - $249.99
   - Active noise cancellation
   - Spatial audio
   - Seamless Apple device integration

Based on your preferences, I'd recommend the Sony WH-1000XM4 for the best overall experience."""
    
    # Mock function calls (what the AI service would generate)
    function_calls = [
        {
            "function": "search_products",
            "parameters": {"query": "wireless headphones", "limit": 3},
            "success": True,
            "result": {
                "products": [
                    {
                        "id": 101,
                        "name": "Sony WH-1000XM4",
                        "price": 299.99,
                        "slug": "sony-wh-1000xm4",
                        "image_url": "https://example.com/sony-headphones.jpg",
                        "in_stock": True,
                        "rating": 4.8,
                        "category": "Electronics",
                        "short_description": "Premium wireless noise-canceling headphones"
                    },
                    {
                        "id": 102,
                        "name": "Bose QuietComfort 35 II",
                        "price": 199.99,
                        "slug": "bose-quietcomfort-35-ii",
                        "image_url": "https://example.com/bose-headphones.jpg",
                        "in_stock": True,
                        "rating": 4.6,
                        "category": "Electronics",
                        "short_description": "Comfortable wireless headphones with noise cancellation"
                    },
                    {
                        "id": 103,
                        "name": "Apple AirPods Pro",
                        "price": 249.99,
                        "slug": "apple-airpods-pro",
                        "image_url": "https://example.com/airpods-pro.jpg",
                        "in_stock": True,
                        "rating": 4.7,
                        "category": "Electronics",
                        "short_description": "Premium wireless earbuds with active noise cancellation"
                    }
                ]
            }
        }
    ]
    
    # Mock recommendations
    recommendations = [
        {
            "product_id": 101,
            "name": "Sony WH-1000XM4",
            "price": 299.99,
            "reason": "Best overall experience with premium features"
        }
    ]
    
    # Format the response
    formatted_response = product_formatter.format_ai_response(
        ai_content, 
        function_calls, 
        recommendations
    )
    
    # Print results
    print("=== ORIGINAL AI RESPONSE ===")
    print(ai_content)
    print("\n=== FORMATTED AI RESPONSE ===")
    print(formatted_response["content"])
    print("\n=== PRODUCT REFERENCES ===")
    print(json.dumps(formatted_response["product_references"], indent=2))
    print("\n=== REFERENCE VALIDATION ===")
    print(f"Has references: {formatted_response['has_references']}")
    print(f"Reference count: {formatted_response['reference_count']}")
    
    return formatted_response

# Frontend integration example
def demonstrate_frontend_integration():
    """
    Demonstrate how the frontend would handle product references
    """
    
    # Get formatted response
    formatted_response = test_product_reference_formatting()
    
    print("\n=== FRONTEND INTEGRATION EXAMPLE ===")
    print("JavaScript code to handle product references:")
    print("""
// Parse AI response
const aiResponse = {
    content: `${formatted_response["content"]}`,
    productReferences: ${json.dumps(formatted_response["product_references"], indent=4)},
    hasReferences: ${str(formatted_response["has_references"]).lower()}
};

// Function to replace product references with interactive components
function renderProductReferences(content, productReferences) {
    let renderedContent = content;
    
    // Replace [product:123] with interactive product cards
    const productPattern = /\\[product:(\\d+)\\]/g;
    
    renderedContent = renderedContent.replace(productPattern, (match, productId) => {
        const product = productReferences[productId];
        if (product) {
            return `
                <div class="product-card" data-product-id="${productId}">
                    <img src="${product.image_url}" alt="${product.name}" class="product-image">
                    <div class="product-info">
                        <h3 class="product-name">${product.name}</h3>
                        <p class="product-price">$${product.price}</p>
                        <p class="product-description">${product.short_description}</p>
                        <div class="product-actions">
                            <button class="btn-view-product" onclick="viewProduct('${product.slug}')">
                                View Product
                            </button>
                            <button class="btn-add-to-cart" onclick="addToCart(${productId})">
                                Add to Cart
                            </button>
                        </div>
                    </div>
                </div>
            `;
        }
        return match; // Return original if product not found
    });
    
    return renderedContent;
}

// Usage example
const chatContainer = document.getElementById('chat-container');
const renderedMessage = renderProductReferences(aiResponse.content, aiResponse.productReferences);
chatContainer.innerHTML += `<div class="ai-message">${renderedMessage}</div>`;

// Product interaction handlers
function viewProduct(slug) {
    window.location.href = `/products/${slug}`;
}

function addToCart(productId) {
    // Add to cart via API
    fetch('/api/cart/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId, quantity: 1 })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Product added to cart!');
        }
    });
}
""")

# React component example
def demonstrate_react_integration():
    """
    Demonstrate React component for handling product references
    """
    
    print("\n=== REACT COMPONENT EXAMPLE ===")
    print("""
import React from 'react';

const ProductCard = ({ product, onViewProduct, onAddToCart }) => (
    <div className="product-card">
        <img src={product.image_url} alt={product.name} className="product-image" />
        <div className="product-info">
            <h3 className="product-name">{product.name}</h3>
            <p className="product-price">${product.price}</p>
            <p className="product-description">{product.short_description}</p>
            <div className="product-actions">
                <button 
                    className="btn-view-product" 
                    onClick={() => onViewProduct(product.slug)}
                >
                    View Product
                </button>
                <button 
                    className="btn-add-to-cart" 
                    onClick={() => onAddToCart(product.id)}
                >
                    Add to Cart
                </button>
            </div>
        </div>
    </div>
);

const AIMessage = ({ message }) => {
    const renderContent = (content, productReferences) => {
        const productPattern = /\\[product:(\\d+)\\]/g;
        
        return content.replace(productPattern, (match, productId) => {
            const product = productReferences[productId];
            if (product) {
                return `<ProductCard key="${productId}" product="${product}" />`;
            }
            return match;
        });
    };
    
    const handleViewProduct = (slug) => {
        window.location.href = `/products/${slug}`;
    };
    
    const handleAddToCart = (productId) => {
        // Add to cart logic
        console.log(`Adding product ${productId} to cart`);
    };
    
    return (
        <div className="ai-message">
            <div 
                dangerouslySetInnerHTML={{
                    __html: renderContent(message.content, message.productReferences)
                }}
            />
        </div>
    );
};

export default AIMessage;
""")

# Run demonstration
if __name__ == "__main__":
    print("PRODUCT REFERENCE SYSTEM DEMONSTRATION")
    print("=" * 50)
    
    # Test the formatting system
    test_product_reference_formatting()
    
    # Show frontend integration examples
    demonstrate_frontend_integration()
    demonstrate_react_integration()
    
    print("\n=== BENEFITS OF THIS SYSTEM ===")
    print("✅ Reduced token usage in AI responses")
    print("✅ Consistent product presentation")
    print("✅ Interactive product cards with actions")
    print("✅ Easy to parse and replace on frontend")
    print("✅ Maintainable and scalable")
    print("✅ SEO-friendly product links")
    print("✅ Fast response times")