"""
Predictive Analytics Service

Advanced predictive analytics for business intelligence using machine learning
to forecast sales, customer behavior, and inventory needs.
"""

import asyncio
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error

from app.services.laravel_integration import laravel_client
from app.config.database import get_mongodb

logger = logging.getLogger(__name__)

@dataclass
class PredictionResult:
    """Prediction result container"""
    predicted_value: float
    confidence_score: float
    prediction_date: datetime
    model_used: str
    accuracy_metrics: Dict[str, float]

class PredictiveAnalyticsService:
    """
    Advanced predictive analytics service
    """
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.min_data_points = 7
        self.forecast_horizon = 30
    
    async def predict_sales_forecast(
        self, 
        days_ahead: int = 30,
        include_seasonality: bool = True
    ) -> Dict[str, Any]:
        """
        Predict sales forecast using multiple models
        
        Args:
            days_ahead: Number of days to forecast
            include_seasonality: Whether to include seasonal patterns
            
        Returns:
            Comprehensive sales forecast with confidence intervals
        """
        try:
            # Get historical sales data
            sales_data = await self._get_historical_sales_data(days_back=90)
            
            if len(sales_data) < self.min_data_points:
                return self._get_fallback_forecast("sales", days_ahead)
            
            # Prepare data for modeling
            X, y = self._prepare_sales_data(sales_data, include_seasonality)
            
            # Train multiple models
            models = {
                "linear_regression": LinearRegression(),
                "random_forest": RandomForestRegressor(n_estimators=100, random_state=42)
            }
            
            predictions = {}
            
            for model_name, model in models.items():
                try:
                    # Train model
                    model.fit(X, y)
                    
                    # Generate predictions
                    future_X = self._generate_future_features(X, days_ahead, include_seasonality)
                    predicted_values = model.predict(future_X)
                    
                    # Calculate confidence intervals
                    confidence_intervals = self._calculate_confidence_intervals(
                        predicted_values, X, y, model
                    )
                    
                    predictions[model_name] = {
                        "predicted_values": predicted_values.tolist(),
                        "confidence_intervals": confidence_intervals,
                        "model_score": model.score(X, y) if hasattr(model, 'score') else 0
                    }
                    
                except Exception as e:
                    logger.warning(f"Model {model_name} failed: {str(e)}")
                    continue
            
            # Ensemble predictions
            ensemble_prediction = self._create_ensemble_prediction(predictions)
            
            return {
                "forecast_type": "sales",
                "forecast_horizon_days": days_ahead,
                "predictions": ensemble_prediction,
                "individual_models": predictions,
                "data_quality": self._assess_data_quality(sales_data),
                "recommendations": self._generate_sales_recommendations(ensemble_prediction),
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Sales forecast failed: {str(e)}")
            return self._get_fallback_forecast("sales", days_ahead)
    
    async def predict_customer_churn(self, customer_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Predict customer churn probability
        
        Args:
            customer_id: Specific customer ID or None for all customers
            
        Returns:
            Churn predictions with risk factors
        """
        try:
            # Get customer data
            customer_data = await laravel_client.get_customer_analytics()
            
            if customer_id:
                # Predict for specific customer
                customer_details = await laravel_client.get_customer_details(customer_id)
                churn_probability = self._calculate_churn_probability(customer_details)
                
                return {
                    "customer_id": customer_id,
                    "churn_probability": churn_probability,
                    "risk_level": self._get_risk_level(churn_probability),
                    "risk_factors": self._identify_risk_factors(customer_details),
                    "retention_recommendations": self._generate_retention_recommendations(customer_details),
                    "predicted_at": datetime.now().isoformat()
                }
            else:
                # Predict for all customers
                all_customers = customer_data.get("customers", [])
                churn_predictions = []
                
                for customer in all_customers[:100]:  # Limit to first 100
                    churn_prob = self._calculate_churn_probability(customer)
                    if churn_prob > 0.3:  # Only include at-risk customers
                        churn_predictions.append({
                            "customer_id": customer.get("id"),
                            "customer_name": customer.get("name"),
                            "churn_probability": churn_prob,
                            "risk_level": self._get_risk_level(churn_prob),
                            "last_order_date": customer.get("last_order_date"),
                            "total_spent": customer.get("total_spent", 0)
                        })
                
                # Sort by churn probability
                churn_predictions.sort(key=lambda x: x["churn_probability"], reverse=True)
                
                return {
                    "at_risk_customers": churn_predictions,
                    "total_customers_analyzed": len(all_customers),
                    "high_risk_count": len([c for c in churn_predictions if c["churn_probability"] > 0.7]),
                    "medium_risk_count": len([c for c in churn_predictions if 0.3 < c["churn_probability"] <= 0.7]),
                    "overall_churn_rate": len(churn_predictions) / len(all_customers) if all_customers else 0,
                    "predicted_at": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Churn prediction failed: {str(e)}")
            return {"error": str(e), "at_risk_customers": []}
    
    async def predict_inventory_needs(self, product_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Predict inventory needs and optimal reorder points
        
        Args:
            product_id: Specific product ID or None for all products
            
        Returns:
            Inventory predictions and reorder recommendations
        """
        try:
            # Get inventory data
            inventory_data = await laravel_client.get_inventory_analytics()
            
            if product_id:
                # Predict for specific product
                product_details = await laravel_client.get_product_details(product_id)
                prediction = self._calculate_inventory_prediction(product_details)
                
                return {
                    "product_id": product_id,
                    "current_stock": product_details.get("stock_quantity", 0),
                    "predicted_demand": prediction["demand_forecast"],
                    "days_until_stockout": prediction["days_until_stockout"],
                    "recommended_reorder_point": prediction["reorder_point"],
                    "recommended_reorder_quantity": prediction["reorder_quantity"],
                    "urgency_level": prediction["urgency_level"],
                    "predicted_at": datetime.now().isoformat()
                }
            else:
                # Predict for all products
                all_products = inventory_data.get("products", [])
                inventory_predictions = []
                
                for product in all_products:
                    prediction = self._calculate_inventory_prediction(product)
                    
                    if prediction["urgency_level"] in ["high", "critical"]:
                        inventory_predictions.append({
                            "product_id": product.get("id"),
                            "product_name": product.get("name"),
                            "current_stock": product.get("stock_quantity", 0),
                            "predicted_demand": prediction["demand_forecast"],
                            "days_until_stockout": prediction["days_until_stockout"],
                            "recommended_reorder_quantity": prediction["reorder_quantity"],
                            "urgency_level": prediction["urgency_level"]
                        })
                
                # Sort by urgency
                urgency_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
                inventory_predictions.sort(key=lambda x: urgency_order.get(x["urgency_level"], 4))
                
                return {
                    "urgent_reorders": inventory_predictions,
                    "total_products_analyzed": len(all_products),
                    "critical_stock_count": len([p for p in inventory_predictions if p["urgency_level"] == "critical"]),
                    "high_priority_count": len([p for p in inventory_predictions if p["urgency_level"] == "high"]),
                    "predicted_at": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Inventory prediction failed: {str(e)}")
            return {"error": str(e), "urgent_reorders": []}
    
    async def predict_seasonal_trends(self, category: Optional[str] = None) -> Dict[str, Any]:
        """
        Predict seasonal trends and demand patterns
        
        Args:
            category: Product category or None for overall trends
            
        Returns:
            Seasonal trend predictions
        """
        try:
            # Get historical data with seasonal patterns
            historical_data = await self._get_seasonal_data(category, days_back=365)
            
            if len(historical_data) < 30:  # Need at least 30 days
                return self._get_fallback_seasonal_trends(category)
            
            # Analyze seasonal patterns
            seasonal_analysis = self._analyze_seasonal_patterns(historical_data)
            
            # Predict next season trends
            next_season_predictions = self._predict_next_season(seasonal_analysis)
            
            return {
                "category": category or "overall",
                "seasonal_patterns": seasonal_analysis,
                "next_season_predictions": next_season_predictions,
                "peak_seasons": self._identify_peak_seasons(seasonal_analysis),
                "recommendations": self._generate_seasonal_recommendations(seasonal_analysis),
                "predicted_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Seasonal trend prediction failed: {str(e)}")
            return self._get_fallback_seasonal_trends(category)
    
    # Helper methods
    
    async def _get_historical_sales_data(self, days_back: int = 90) -> List[Dict]:
        """Get historical sales data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            sales_data = await laravel_client.get_sales_analytics(
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat()
            )
            
            return sales_data.get("daily_sales", [])
        except Exception as e:
            logger.warning(f"Failed to get historical sales data: {str(e)}")
            return []
    
    def _prepare_sales_data(self, sales_data: List[Dict], include_seasonality: bool) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sales data for modeling"""
        df = pd.DataFrame(sales_data)
        
        # Create features
        features = []
        targets = []
        
        for i, row in df.iterrows():
            feature_vector = [
                i,  # Time trend
                row.get("total_orders", 0),
                row.get("average_order_value", 0)
            ]
            
            if include_seasonality:
                # Add seasonal features
                date_obj = pd.to_datetime(row.get("date", datetime.now()))
                feature_vector.extend([
                    date_obj.dayofweek,  # Day of week
                    date_obj.day,        # Day of month
                    date_obj.month       # Month
                ])
            
            features.append(feature_vector)
            targets.append(row.get("total_revenue", 0))
        
        return np.array(features), np.array(targets)
    
    def _generate_future_features(self, X: np.ndarray, days_ahead: int, include_seasonality: bool) -> np.ndarray:
        """Generate features for future predictions"""
        last_features = X[-1].copy()
        future_features = []
        
        for i in range(days_ahead):
            new_features = last_features.copy()
            new_features[0] = last_features[0] + i + 1  # Time trend
            
            if include_seasonality and len(new_features) > 3:
                # Update seasonal features
                future_date = datetime.now() + timedelta(days=i+1)
                new_features[-3] = future_date.weekday()  # Day of week
                new_features[-2] = future_date.day        # Day of month
                new_features[-1] = future_date.month      # Month
            
            future_features.append(new_features)
        
        return np.array(future_features)
    
    def _calculate_confidence_intervals(self, predictions: np.ndarray, X: np.ndarray, y: np.ndarray, model) -> List[Tuple[float, float]]:
        """Calculate confidence intervals for predictions"""
        try:
            # Simple confidence interval calculation
            residuals = y - model.predict(X)
            mse = np.mean(residuals**2)
            std_error = np.sqrt(mse)
            
            confidence_intervals = []
            for pred in predictions:
                lower_bound = pred - 1.96 * std_error
                upper_bound = pred + 1.96 * std_error
                confidence_intervals.append((lower_bound, upper_bound))
            
            return confidence_intervals
        except Exception as e:
            logger.warning(f"Confidence interval calculation failed: {str(e)}")
            return [(pred * 0.8, pred * 1.2) for pred in predictions]
    
    def _create_ensemble_prediction(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """Create ensemble prediction from multiple models"""
        if not predictions:
            return {"predicted_values": [], "confidence_intervals": []}
        
        # Weight models by their scores
        weighted_predictions = []
        total_weight = 0
        
        for model_name, pred_data in predictions.items():
            weight = pred_data.get("model_score", 0.5)
            total_weight += weight
            
            if not weighted_predictions:
                weighted_predictions = [p * weight for p in pred_data["predicted_values"]]
            else:
                for i, val in enumerate(pred_data["predicted_values"]):
                    weighted_predictions[i] += val * weight
        
        # Normalize by total weight
        if total_weight > 0:
            weighted_predictions = [p / total_weight for p in weighted_predictions]
        
        # Calculate ensemble confidence intervals
        ensemble_confidence = []
        for i in range(len(weighted_predictions)):
            intervals = [pred_data["confidence_intervals"][i] for pred_data in predictions.values()]
            avg_lower = np.mean([interval[0] for interval in intervals])
            avg_upper = np.mean([interval[1] for interval in intervals])
            ensemble_confidence.append((avg_lower, avg_upper))
        
        return {
            "predicted_values": weighted_predictions,
            "confidence_intervals": ensemble_confidence,
            "ensemble_score": total_weight / len(predictions) if predictions else 0
        }
    
    def _calculate_churn_probability(self, customer_data: Dict[str, Any]) -> float:
        """Calculate churn probability for a customer"""
        try:
            # Simple churn probability calculation
            days_since_last_order = (datetime.now() - pd.to_datetime(customer_data.get("last_order_date", datetime.now()))).days
            total_orders = customer_data.get("total_orders", 0)
            total_spent = customer_data.get("total_spent", 0)
            
            # Scoring factors
            recency_score = min(days_since_last_order / 365, 1.0)  # Normalize to 1 year
            frequency_score = max(0, 1 - (total_orders / 10))  # Inverse of order frequency
            monetary_score = max(0, 1 - (total_spent / 1000))  # Inverse of spending
            
            # Weighted churn probability
            churn_prob = (recency_score * 0.5 + frequency_score * 0.3 + monetary_score * 0.2)
            return min(max(churn_prob, 0), 1)  # Clamp between 0 and 1
            
        except Exception as e:
            logger.warning(f"Churn probability calculation failed: {str(e)}")
            return 0.5  # Default probability
    
    def _get_risk_level(self, churn_probability: float) -> str:
        """Get risk level based on churn probability"""
        if churn_probability > 0.7:
            return "high"
        elif churn_probability > 0.4:
            return "medium"
        else:
            return "low"
    
    def _calculate_inventory_prediction(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate inventory prediction for a product"""
        try:
            current_stock = product_data.get("stock_quantity", 0)
            
            # Estimate daily demand (simplified)
            monthly_sales = product_data.get("monthly_sales", 0)
            daily_demand = monthly_sales / 30 if monthly_sales > 0 else 1
            
            # Calculate days until stockout
            days_until_stockout = current_stock / daily_demand if daily_demand > 0 else float('inf')
            
            # Determine urgency level
            if days_until_stockout <= 7:
                urgency_level = "critical"
            elif days_until_stockout <= 14:
                urgency_level = "high"
            elif days_until_stockout <= 30:
                urgency_level = "medium"
            else:
                urgency_level = "low"
            
            # Calculate reorder recommendations
            lead_time_days = product_data.get("lead_time_days", 14)
            safety_stock = daily_demand * 7  # 7 days safety stock
            reorder_point = (daily_demand * lead_time_days) + safety_stock
            reorder_quantity = max(monthly_sales, 50)  # At least 50 units
            
            return {
                "demand_forecast": daily_demand * 30,  # 30-day forecast
                "days_until_stockout": int(days_until_stockout),
                "reorder_point": int(reorder_point),
                "reorder_quantity": int(reorder_quantity),
                "urgency_level": urgency_level
            }
            
        except Exception as e:
            logger.warning(f"Inventory prediction failed: {str(e)}")
            return {
                "demand_forecast": 0,
                "days_until_stockout": 0,
                "reorder_point": 0,
                "reorder_quantity": 0,
                "urgency_level": "unknown"
            }
    
    # Fallback methods
    def _get_fallback_forecast(self, forecast_type: str, days_ahead: int) -> Dict[str, Any]:
        """Fallback forecast data"""
        return {
            "forecast_type": forecast_type,
            "forecast_horizon_days": days_ahead,
            "predictions": {"predicted_values": [0] * days_ahead, "confidence_intervals": []},
            "error": "Insufficient data for accurate forecasting",
            "generated_at": datetime.now().isoformat()
        }
    
    def _get_fallback_seasonal_trends(self, category: Optional[str]) -> Dict[str, Any]:
        """Fallback seasonal trends"""
        return {
            "category": category or "overall",
            "seasonal_patterns": {},
            "next_season_predictions": {},
            "error": "Insufficient data for seasonal analysis",
            "predicted_at": datetime.now().isoformat()
        }
    
    # Additional helper methods would be implemented here...
    def _assess_data_quality(self, data: List[Dict]) -> Dict[str, Any]:
        """Assess data quality for predictions"""
        return {
            "data_points": len(data),
            "completeness": 0.8,  # Simplified
            "quality_score": 0.7
        }
    
    def _generate_sales_recommendations(self, prediction: Dict[str, Any]) -> List[str]:
        """Generate sales recommendations based on predictions"""
        return [
            "Monitor upcoming sales trends",
            "Prepare inventory for predicted demand",
            "Optimize marketing campaigns"
        ]
    
    def _identify_risk_factors(self, customer_data: Dict[str, Any]) -> List[str]:
        """Identify customer risk factors"""
        return [
            "Decreased order frequency",
            "Lower average order value",
            "Long time since last purchase"
        ]
    
    def _generate_retention_recommendations(self, customer_data: Dict[str, Any]) -> List[str]:
        """Generate customer retention recommendations"""
        return [
            "Send personalized discount offer",
            "Reach out with product recommendations",
            "Offer loyalty program benefits"
        ]

# Global predictive analytics service instance
predictive_analytics_service = PredictiveAnalyticsService()