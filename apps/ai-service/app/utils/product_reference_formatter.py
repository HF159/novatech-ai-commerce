"""
Product Reference Formatter - Clean AI Response System

This module provides a clean way to handle product references in AI responses.
Instead of including full product details in responses, the AI uses compact
product references like [product:123] which the frontend can detect and replace
with interactive product widgets.
"""

import re
import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)

@dataclass
class ProductReference:
    """
    Represents a product reference in AI responses
    """
    product_id: int
    name: str
    price: float
    image_url: Optional[str] = None
    slug: Optional[str] = None
    in_stock: bool = True
    rating: Optional[float] = None
    category: Optional[str] = None
    short_description: Optional[str] = None
    url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

@dataclass
class CategoryReference:
    """
    Represents a category reference in AI responses
    """
    category_id: int
    name: str
    slug: str
    product_count: Optional[int] = None
    url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)

class ProductReferenceFormatter:
    """
    Handles formatting AI responses with product references and metadata
    """
    
    # Reference patterns for different types
    PRODUCT_PATTERN = r'\[product:(\d+)\]'
    CATEGORY_PATTERN = r'\[category:(\d+)\]'
    PRICE_PATTERN = r'\[price:(\d+\.?\d*)\]'
    
    def __init__(self):
        self.product_cache = {}
        self.category_cache = {}
    
    def format_ai_response(
        self, 
        ai_content: str, 
        function_calls: List[Dict] = None,
        recommendations: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Format AI response with product references and metadata
        
        Args:
            ai_content: Raw AI response content
            function_calls: Function calls made during AI processing
            recommendations: Product recommendations from AI
            
        Returns:
            Formatted response with product references and metadata
        """
        try:
            # Extract product references and metadata
            product_refs = self._extract_product_references(ai_content, function_calls, recommendations)
            category_refs = self._extract_category_references(ai_content, function_calls)
            
            # Format the response content with references
            formatted_content = self._replace_product_details_with_references(ai_content, product_refs)
            
            # Build response structure
            response = {
                "content": formatted_content,
                "product_references": {str(ref.product_id): ref.to_dict() for ref in product_refs},
                "category_references": {str(ref.category_id): ref.to_dict() for ref in category_refs},
                "reference_count": len(product_refs) + len(category_refs),
                "has_references": len(product_refs) > 0 or len(category_refs) > 0
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting AI response: {str(e)}")
            return {
                "content": ai_content,
                "product_references": {},
                "category_references": {},
                "reference_count": 0,
                "has_references": False,
                "error": str(e)
            }
    
    def _extract_product_references(
        self, 
        content: str, 
        function_calls: List[Dict] = None,
        recommendations: List[Dict] = None
    ) -> List[ProductReference]:
        """
        Extract product references from AI response and function calls
        """
        product_refs = []
        seen_products = set()
        
        # Extract from function call results
        if function_calls:
            for call in function_calls:
                if call.get("success") and call.get("result"):
                    result = call["result"]
                    
                    # Handle different function call types
                    if call["function"] in ["search_products", "get_category_products", "get_featured_products"]:
                        products = result.get("products", []) if isinstance(result, dict) else []
                        for product in products[:5]:  # Limit to 5 products per call
                            product_ref = self._create_product_reference(product)
                            if product_ref and product_ref.product_id not in seen_products:
                                product_refs.append(product_ref)
                                seen_products.add(product_ref.product_id)
                    
                    elif call["function"] == "get_product_details":
                        product_ref = self._create_product_reference(result)
                        if product_ref and product_ref.product_id not in seen_products:
                            product_refs.append(product_ref)
                            seen_products.add(product_ref.product_id)
                    
                    elif call["function"] == "get_recommendations":
                        products = result.get("products", []) if isinstance(result, dict) else []
                        for product in products:
                            product_ref = self._create_product_reference(product)
                            if product_ref and product_ref.product_id not in seen_products:
                                product_refs.append(product_ref)
                                seen_products.add(product_ref.product_id)
        
        # Extract from recommendations
        if recommendations:
            for rec in recommendations:
                if rec.get("product_id") and rec["product_id"] not in seen_products:
                    product_ref = self._create_product_reference(rec)
                    if product_ref:
                        product_refs.append(product_ref)
                        seen_products.add(product_ref.product_id)
        
        return product_refs
    
    def _extract_category_references(
        self, 
        content: str, 
        function_calls: List[Dict] = None
    ) -> List[CategoryReference]:
        """
        Extract category references from AI response and function calls
        """
        category_refs = []
        seen_categories = set()
        
        if function_calls:
            for call in function_calls:
                if call.get("success") and call.get("result"):
                    result = call["result"]
                    
                    if call["function"] == "browse_categories":
                        categories = result.get("categories", []) if isinstance(result, dict) else []
                        for category in categories:
                            category_ref = self._create_category_reference(category)
                            if category_ref and category_ref.category_id not in seen_categories:
                                category_refs.append(category_ref)
                                seen_categories.add(category_ref.category_id)
        
        return category_refs
    
    def _create_product_reference(self, product_data: Dict) -> Optional[ProductReference]:
        """
        Create ProductReference from product data
        """
        try:
            product_id = product_data.get("id")
            if not product_id:
                return None
            
            return ProductReference(
                product_id=int(product_id),
                name=product_data.get("name", "Unknown Product"),
                price=float(product_data.get("price", 0.0)),
                image_url=product_data.get("image") or product_data.get("image_url"),
                slug=product_data.get("slug"),
                in_stock=product_data.get("in_stock", True),
                rating=product_data.get("rating") or product_data.get("average_rating"),
                category=product_data.get("category") or product_data.get("category_name"),
                short_description=product_data.get("short_description") or product_data.get("description", "")[:100],
                url=product_data.get("url")
            )
            
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to create product reference: {str(e)}")
            return None
    
    def _create_category_reference(self, category_data: Dict) -> Optional[CategoryReference]:
        """
        Create CategoryReference from category data
        """
        try:
            category_id = category_data.get("id")
            if not category_id:
                return None
            
            return CategoryReference(
                category_id=int(category_id),
                name=category_data.get("name", "Unknown Category"),
                slug=category_data.get("slug", ""),
                product_count=category_data.get("product_count"),
                url=category_data.get("url")
            )
            
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to create category reference: {str(e)}")
            return None
    
    def _replace_product_details_with_references(
        self, 
        content: str, 
        product_refs: List[ProductReference]
    ) -> str:
        """
        Replace verbose product descriptions with clean references
        """
        # Don't modify content if no products found
        if not product_refs:
            return content
        
        # Create a mapping of product names to references
        product_map = {}
        for ref in product_refs:
            # Map both name and ID for flexible matching
            product_map[ref.name.lower()] = f"[product:{ref.product_id}]"
            product_map[str(ref.product_id)] = f"[product:{ref.product_id}]"
        
        # Replace verbose product mentions with references
        formatted_content = content
        
        # Common patterns of verbose product descriptions
        verbose_patterns = [
            r"Here are some products I found:\n\n[\s\S]*?(?=\n\n|$)",
            r"I found these products for you:\n\n[\s\S]*?(?=\n\n|$)",
            r"Here are my recommendations:\n\n[\s\S]*?(?=\n\n|$)",
            r"Based on your preferences, here are some options:\n\n[\s\S]*?(?=\n\n|$)"
        ]
        
        # Replace verbose product listings
        for pattern in verbose_patterns:
            if re.search(pattern, formatted_content, re.MULTILINE):
                # Replace with clean reference format
                replacement = self._generate_clean_product_list(product_refs)
                formatted_content = re.sub(pattern, replacement, formatted_content, flags=re.MULTILINE)
                break
        
        return formatted_content
    
    def _generate_clean_product_list(self, product_refs: List[ProductReference]) -> str:
        """
        Generate a clean product list with references
        """
        if not product_refs:
            return ""
        
        lines = []
        for ref in product_refs:
            lines.append(f"• {ref.name} - ${ref.price:.2f} [product:{ref.product_id}]")
        
        return "Here are the products I found:\n\n" + "\n".join(lines)
    
    def extract_references_from_content(self, content: str) -> Dict[str, List[int]]:
        """
        Extract product and category references from formatted content
        
        Args:
            content: Content with references like [product:123]
            
        Returns:
            Dictionary with product_ids and category_ids lists
        """
        product_ids = []
        category_ids = []
        
        # Extract product references
        product_matches = re.findall(self.PRODUCT_PATTERN, content)
        for match in product_matches:
            try:
                product_ids.append(int(match))
            except ValueError:
                continue
        
        # Extract category references
        category_matches = re.findall(self.CATEGORY_PATTERN, content)
        for match in category_matches:
            try:
                category_ids.append(int(match))
            except ValueError:
                continue
        
        return {
            "product_ids": list(set(product_ids)),  # Remove duplicates
            "category_ids": list(set(category_ids))
        }
    
    def validate_references(self, content: str, metadata: Dict) -> bool:
        """
        Validate that all references in content have corresponding metadata
        
        Args:
            content: Formatted content with references
            metadata: Product and category metadata
            
        Returns:
            True if all references are valid
        """
        extracted = self.extract_references_from_content(content)
        product_refs = metadata.get("product_references", {})
        category_refs = metadata.get("category_references", {})
        
        # Check product references
        for product_id in extracted["product_ids"]:
            if str(product_id) not in product_refs:
                logger.warning(f"Missing metadata for product reference: {product_id}")
                return False
        
        # Check category references
        for category_id in extracted["category_ids"]:
            if str(category_id) not in category_refs:
                logger.warning(f"Missing metadata for category reference: {category_id}")
                return False
        
        return True

# Global formatter instance
product_formatter = ProductReferenceFormatter()