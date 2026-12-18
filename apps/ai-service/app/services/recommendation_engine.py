"""
Recommendation Engine

AI-powered product recommendation system using user behavior,
Neo4j graph analysis, and collaborative filtering.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import asyncio
import json

from app.config.settings_simple import settings
from app.models.user import UserProfile
from app.database.neo4j_db import (
    get_user_interest_graph, get_product_associations,
    get_similar_users, get_user_purchase_history
)
from app.database.mongodb import get_user_behavior_events, get_user_profile
from app.services.laravel_integration import laravel_client

logger = logging.getLogger(__name__)

class RecommendationEngine:
    """
    Advanced recommendation engine using multiple algorithms
    """
    
    def __init__(self):
        self.recommendation_limit = settings.RECOMMENDATION_LIMIT
        self.confidence_threshold = 0.3
        
        # Algorithm weights
        self.algorithm_weights = {
            "collaborative": 0.3,
            "content_based": 0.25,
            "graph_based": 0.25,
            "popularity": 0.2
        }
    
    async def get_recommendations(
        self,
        user_id: str,
        recommendation_type: str = "personalized",
        based_on_product: Optional[str] = None,
        limit: int = 5,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get personalized product recommendations for user
        
        Args:
            user_id: User identifier
            recommendation_type: Type of recommendations (similar, complementary, trending, personalized)
            based_on_product: Product ID to base recommendations on
            limit: Number of recommendations to return
            context: Additional context (current cart, session data, etc.)
            
        Returns:
            Dict containing recommendations and metadata
        """
        try:
            start_time = datetime.now()
            
            # Get user profile and behavior data
            user_profile = await get_user_profile(user_id)
            
            if recommendation_type == "personalized":
                recommendations = await self._get_personalized_recommendations(
                    user_id, user_profile, limit, context
                )
            elif recommendation_type == "similar":
                recommendations = await self._get_similar_product_recommendations(
                    based_on_product, limit
                )
            elif recommendation_type == "complementary":
                recommendations = await self._get_complementary_recommendations(
                    based_on_product, limit
                )
            elif recommendation_type == "trending":
                recommendations = await self._get_trending_recommendations(limit)
            else:
                recommendations = await self._get_personalized_recommendations(
                    user_id, user_profile, limit, context
                )
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "recommendations": recommendations,
                "recommendation_type": recommendation_type,
                "user_id": user_id,
                "total_recommendations": len(recommendations),
                "processing_time": processing_time,
                "algorithms_used": self._get_algorithms_used(recommendation_type),
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Recommendation error for user {user_id}: {str(e)}")
            return {
                "recommendations": [],
                "error": str(e),
                "recommendation_type": recommendation_type,
                "user_id": user_id
            }
    
    async def _get_personalized_recommendations(
        self,
        user_id: str,
        user_profile: Optional[UserProfile],
        limit: int,
        context: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate personalized recommendations using multiple algorithms
        """
        recommendations = []
        
        try:
            # Run multiple recommendation algorithms in parallel
            tasks = [
                self._collaborative_filtering(user_id, limit),
                self._content_based_filtering(user_id, user_profile, limit),
                self._graph_based_recommendations(user_id, limit),
                self._popularity_based_recommendations(user_profile, limit)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Combine and score recommendations
            all_recommendations = {}
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.warning(f"Algorithm {i} failed: {str(result)}")
                    continue
                
                algorithm_name = list(self.algorithm_weights.keys())[i]
                weight = self.algorithm_weights[algorithm_name]
                
                for rec in result:
                    product_id = rec.get("product_id")
                    if product_id:
                        if product_id not in all_recommendations:
                            all_recommendations[product_id] = {
                                **rec,
                                "combined_score": 0.0,
                                "algorithms": []
                            }
                        
                        all_recommendations[product_id]["combined_score"] += rec.get("score", 0.5) * weight
                        all_recommendations[product_id]["algorithms"].append(algorithm_name)
            
            # Sort by combined score and return top recommendations
            sorted_recommendations = sorted(
                all_recommendations.values(),
                key=lambda x: x["combined_score"],
                reverse=True
            )
            
            # Filter and enhance recommendations
            recommendations = await self._enhance_recommendations(
                sorted_recommendations[:limit], user_id, context
            )
            
        except Exception as e:
            logger.error(f"Error in personalized recommendations: {str(e)}")
            # Fallback to simple popular products
            recommendations = await self._get_fallback_recommendations(limit)
        
        return recommendations
    
    async def _collaborative_filtering(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        """
        Collaborative filtering based on similar users
        """
        try:
            # Get similar users from Neo4j
            similar_users = await get_similar_users(user_id, limit=20)
            
            if not similar_users:
                return []
            
            # Get products purchased by similar users
            product_scores = {}
            
            for similar_user in similar_users:
                similarity_score = similar_user.get("similarity", 0.5)
                user_purchases = await get_user_purchase_history(similar_user["user_id"])
                
                for purchase in user_purchases:
                    product_id = purchase.get("product_id")
                    if product_id:
                        if product_id not in product_scores:
                            product_scores[product_id] = 0
                        product_scores[product_id] += similarity_score
            
            # Convert to recommendation format
            recommendations = []
            for product_id, score in sorted(product_scores.items(), key=lambda x: x[1], reverse=True):
                recommendations.append({
                    "product_id": product_id,
                    "score": min(score / len(similar_users), 1.0),
                    "reason": "Users with similar preferences also liked this"
                })
                
                if len(recommendations) >= limit:
                    break
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Collaborative filtering error: {str(e)}")
            return []
    
    async def _content_based_filtering(
        self, 
        user_id: str, 
        user_profile: Optional[UserProfile], 
        limit: int
    ) -> List[Dict[str, Any]]:
        """
        Content-based filtering using user preferences and interests
        """
        try:
            recommendations = []
            
            if not user_profile:
                return []
            
            # Get products based on user's preferred categories
            for category in user_profile.preferred_categories[:3]:  # Top 3 categories
                try:
                    products = await laravel_client.get_products(
                        category=category,
                        limit=limit,
                        sort_by="rating"
                    )
                    
                    for product in products.get("products", []):
                        # Calculate content similarity score
                        score = self._calculate_content_similarity(product, user_profile)
                        
                        if score > self.confidence_threshold:
                            recommendations.append({
                                "product_id": product.get("id"),
                                "score": score,
                                "reason": f"Matches your interest in {category}",
                                "category": category,
                                **product
                            })
                
                except Exception as e:
                    logger.warning(f"Content filtering error for category {category}: {str(e)}")
                    continue
            
            # Sort by score and remove duplicates
            seen_products = set()
            unique_recommendations = []
            
            for rec in sorted(recommendations, key=lambda x: x["score"], reverse=True):
                if rec["product_id"] not in seen_products:
                    seen_products.add(rec["product_id"])
                    unique_recommendations.append(rec)
                    
                    if len(unique_recommendations) >= limit:
                        break
            
            return unique_recommendations
            
        except Exception as e:
            logger.error(f"Content-based filtering error: {str(e)}")
            return []
    
    async def _graph_based_recommendations(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        """
        Graph-based recommendations using Neo4j relationships
        """
        try:
            # Get user interest graph
            interest_graph = await get_user_interest_graph(user_id)
            
            if not interest_graph:
                return []
            
            recommendations = []
            
            # Get products associated with user's interests
            for interest in interest_graph.get("interests", []):
                category = interest.get("category")
                intensity = interest.get("intensity_score", 0.5)
                
                if category and intensity > self.confidence_threshold:
                    # Get product associations from graph
                    associations = await get_product_associations(category, limit=5)
                    
                    for assoc in associations:
                        score = intensity * assoc.get("strength", 0.5)
                        recommendations.append({
                            "product_id": assoc.get("product_id"),
                            "score": score,
                            "reason": f"Based on your interest in {category}",
                            "category": category
                        })
            
            # Sort and limit
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            return recommendations[:limit]
            
        except Exception as e:
            logger.error(f"Graph-based recommendations error: {str(e)}")
            return []
    
    async def _popularity_based_recommendations(
        self, 
        user_profile: Optional[UserProfile], 
        limit: int
    ) -> List[Dict[str, Any]]:
        """
        Popularity-based recommendations with user preference filtering
        """
        try:
            # Get popular products
            popular_products = await laravel_client.get_products(
                limit=limit * 2,  # Get more to filter
                sort_by="popularity"
            )
            
            recommendations = []
            
            for product in popular_products.get("products", []):
                # Base score from popularity
                score = 0.6  # Base popularity score
                
                # Boost score if matches user preferences
                if user_profile:
                    category = product.get("category", "").lower()
                    if category in [cat.lower() for cat in user_profile.preferred_categories]:
                        score += 0.3
                    
                    # Consider price preferences
                    price = product.get("price", 0)
                    price_range = user_profile.preferred_price_range
                    if price_range and "min" in price_range and "max" in price_range:
                        if price_range["min"] <= price <= price_range["max"]:
                            score += 0.2
                
                recommendations.append({
                    "product_id": product.get("id"),
                    "score": min(score, 1.0),
                    "reason": "Popular product that matches your preferences",
                    **product
                })
            
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            return recommendations[:limit]
            
        except Exception as e:
            logger.error(f"Popularity-based recommendations error: {str(e)}")
            return []
    
    async def _get_similar_product_recommendations(
        self, 
        product_id: Optional[str], 
        limit: int
    ) -> List[Dict[str, Any]]:
        """
        Get products similar to a specific product
        """
        if not product_id:
            return []
        
        try:
            # Get product details
            product_details = await laravel_client.get_product_details(product_id)
            
            if not product_details:
                return []
            
            category = product_details.get("category")
            price = product_details.get("price", 0)
            
            # Get similar products in same category
            similar_products = await laravel_client.get_products(
                category=category,
                price_range={"min": price * 0.7, "max": price * 1.3},
                limit=limit + 5  # Get extra to filter out the original
            )
            
            recommendations = []
            
            for product in similar_products.get("products", []):
                if product.get("id") != product_id:  # Exclude the original product
                    similarity_score = self._calculate_product_similarity(
                        product_details, product
                    )
                    
                    recommendations.append({
                        "product_id": product.get("id"),
                        "score": similarity_score,
                        "reason": "Similar to the product you're viewing",
                        **product
                    })
            
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            return recommendations[:limit]
            
        except Exception as e:
            logger.error(f"Similar product recommendations error: {str(e)}")
            return []
    
    async def _get_complementary_recommendations(
        self, 
        product_id: Optional[str], 
        limit: int
    ) -> List[Dict[str, Any]]:
        """
        Get products that complement a specific product
        """
        if not product_id:
            return []
        
        try:
            # Get frequently bought together products from Neo4j
            complementary = await get_product_associations(
                product_id, 
                relationship_type="FREQUENTLY_BOUGHT_WITH",
                limit=limit
            )
            
            recommendations = []
            
            for comp in complementary:
                recommendations.append({
                    "product_id": comp.get("product_id"),
                    "score": comp.get("correlation", 0.5),
                    "reason": "Frequently bought together",
                    "association_strength": comp.get("correlation")
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Complementary recommendations error: {str(e)}")
            return []
    
    async def _get_trending_recommendations(self, limit: int) -> List[Dict[str, Any]]:
        """
        Get trending products based on recent popularity
        """
        try:
            # Get trending products (most popular in last 7 days)
            trending_products = await laravel_client.get_products(
                limit=limit,
                sort_by="trending"  # Assumes Laravel has trending sort
            )
            
            recommendations = []
            
            for product in trending_products.get("products", []):
                recommendations.append({
                    "product_id": product.get("id"),
                    "score": 0.8,  # High score for trending
                    "reason": "Trending product - popular this week",
                    **product
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Trending recommendations error: {str(e)}")
            # Fallback to popular products
            return await self._popularity_based_recommendations(None, limit)
    
    async def _enhance_recommendations(
        self, 
        recommendations: List[Dict[str, Any]], 
        user_id: str,
        context: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Enhance recommendations with additional data and filtering
        """
        enhanced = []
        
        for rec in recommendations:
            try:
                product_id = rec.get("product_id")
                if not product_id:
                    continue
                
                # Get fresh product data if not already present
                if "name" not in rec:
                    product_data = await laravel_client.get_product_details(product_id)
                    if product_data:
                        rec.update(product_data)
                
                # Check inventory
                inventory = await laravel_client.check_inventory(product_id)
                rec["in_stock"] = inventory.get("available", False)
                rec["stock_quantity"] = inventory.get("quantity", 0)
                
                # Add recommendation metadata
                rec["recommendation_id"] = f"rec_{user_id}_{product_id}_{int(datetime.now().timestamp())}"
                rec["confidence"] = rec.get("score", 0.5)
                rec["generated_at"] = datetime.now().isoformat()
                
                # Filter out out-of-stock products if desired
                if rec["in_stock"] or rec.get("score", 0) > 0.8:  # Keep high-confidence even if OOS
                    enhanced.append(rec)
                
            except Exception as e:
                logger.warning(f"Failed to enhance recommendation {rec.get('product_id')}: {str(e)}")
                continue
        
        return enhanced
    
    async def _get_fallback_recommendations(self, limit: int) -> List[Dict[str, Any]]:
        """
        Fallback recommendations when personalization fails
        """
        try:
            popular_products = await laravel_client.get_products(
                limit=limit,
                sort_by="popularity"
            )
            
            recommendations = []
            
            for product in popular_products.get("products", []):
                recommendations.append({
                    "product_id": product.get("id"),
                    "score": 0.5,
                    "reason": "Popular product",
                    "fallback": True,
                    **product
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Fallback recommendations error: {str(e)}")
            return []
    
    def _calculate_content_similarity(self, product: Dict[str, Any], user_profile: UserProfile) -> float:
        """
        Calculate content-based similarity score
        """
        score = 0.0
        
        # Category match
        category = product.get("category", "").lower()
        if category in [cat.lower() for cat in user_profile.preferred_categories]:
            score += 0.4
        
        # Brand match
        brand = product.get("brand", "").lower()
        if brand in [b.lower() for b in user_profile.preferred_brands]:
            score += 0.3
        
        # Price range match
        price = product.get("price", 0)
        price_range = user_profile.preferred_price_range
        if price_range and "min" in price_range and "max" in price_range:
            if price_range["min"] <= price <= price_range["max"]:
                score += 0.3
        
        return min(score, 1.0)
    
    def _calculate_product_similarity(self, product1: Dict[str, Any], product2: Dict[str, Any]) -> float:
        """
        Calculate similarity between two products
        """
        score = 0.0
        
        # Category similarity
        if product1.get("category") == product2.get("category"):
            score += 0.4
        
        # Brand similarity
        if product1.get("brand") == product2.get("brand"):
            score += 0.2
        
        # Price similarity
        price1 = product1.get("price", 0)
        price2 = product2.get("price", 0)
        if price1 > 0 and price2 > 0:
            price_diff = abs(price1 - price2) / max(price1, price2)
            price_similarity = max(0, 1 - price_diff)
            score += price_similarity * 0.2
        
        # Rating similarity
        rating1 = product1.get("rating", 0)
        rating2 = product2.get("rating", 0)
        if rating1 > 0 and rating2 > 0:
            rating_diff = abs(rating1 - rating2) / 5.0  # Assuming 5-star rating
            rating_similarity = max(0, 1 - rating_diff)
            score += rating_similarity * 0.2
        
        return min(score, 1.0)
    
    def _get_algorithms_used(self, recommendation_type: str) -> List[str]:
        """
        Get list of algorithms used for recommendation type
        """
        if recommendation_type == "personalized":
            return list(self.algorithm_weights.keys())
        elif recommendation_type == "similar":
            return ["content_based", "similarity"]
        elif recommendation_type == "complementary":
            return ["association_rules", "graph_based"]
        elif recommendation_type == "trending":
            return ["popularity", "temporal"]
        else:
            return ["fallback"]
    
    async def track_recommendation_interaction(
        self,
        user_id: str,
        recommendation_id: str,
        interaction_type: str,  # viewed, clicked, added_to_cart, purchased
        product_id: str
    ):
        """
        Track user interaction with recommendations for model improvement
        """
        try:
            from app.config.database import get_mongodb
            
            mongodb = await get_mongodb()
            
            interaction_data = {
                "user_id": user_id,
                "recommendation_id": recommendation_id,
                "interaction_type": interaction_type,
                "product_id": product_id,
                "timestamp": datetime.now(),
                "created_at": datetime.now()
            }
            
            await mongodb.recommendation_interactions.insert_one(interaction_data)
            
            logger.info(f"Tracked recommendation interaction: {interaction_type} for user {user_id}")
            
        except Exception as e:
            logger.error(f"Failed to track recommendation interaction: {str(e)}")

# Global recommendation engine instance
recommendation_engine = RecommendationEngine()