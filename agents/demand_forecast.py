"""
Demand forecasting agent using ensemble models.
"""
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import logging

from agents.base import BaseAgent, AgentMessage, AgentResponse
from models.schemas import Department, ForecastOutput


class DemandForecastAgent(BaseAgent):
    """
    Agent responsible for generating probabilistic demand forecasts
    using ensemble methods (XGBoost, time series models, etc.).
    """
    
    def __init__(self, config):
        super().__init__(config)
        self.models = {}
        self.feature_columns = []
        
    async def initialize(self) -> None:
        """Initialize forecasting models."""
        self.logger.info("Initializing forecasting models...")
        
        # In production, load pre-trained models here
        for dept in Department:
            self.models[dept.value] = {
                "xgboost": None,  # Placeholder for XGBoost model
                "arima": None,    # Placeholder for ARIMA model
                "neural": None,   # Placeholder for neural network
                "ensemble_weights": [0.5, 0.3, 0.2]  # Ensemble weights
            }
            
        self.feature_columns = [
            "hour_of_day", "day_of_week", "month", "is_weekend", "is_holiday",
            "temperature", "humidity", "aqi", "pm25", "pm10",
            "mobility_index", "event_score", "lag_1h", "lag_24h", "lag_168h",
            "ma_24h", "ma_168h", "positivity_rate"
        ]
        
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process forecasting requests."""
        if message.message_type == "generate_forecasts":
            features = message.payload.get("features", {})
            horizons = message.payload.get("horizons", [24, 72, 168])
            
            forecasts = await self._generate_forecasts(features, horizons)
            return AgentResponse(success=True, data={"forecasts": forecasts})
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _generate_forecasts(self, features: Dict, horizons: List[int]) -> List[Dict]:
        """Generate ensemble forecasts for all departments and horizons."""
        self.logger.info(f"Generating forecasts for horizons: {horizons}")
        
        forecasts = []
        
        for department in Department:
            for horizon in horizons:
                forecast = await self._forecast_department_demand(
                    department, features, horizon
                )
                forecasts.append(forecast)
                
        return forecasts
    
    async def _forecast_department_demand(
        self, 
        department: Department, 
        features: Dict, 
        horizon_hours: int
    ) -> Dict:
        """Generate forecast for a specific department and horizon."""
        
        # Extract and prepare features
        feature_vector = self._prepare_features(features, department)
        
        # Generate base forecasts from different models
        forecasts = self._generate_base_forecasts(department, feature_vector, horizon_hours)
        
        # Ensemble combination
        ensemble_forecast = self._combine_forecasts(department, forecasts)
        
        # Add uncertainty quantification
        uncertainty = self._estimate_uncertainty(department, ensemble_forecast, horizon_hours)
        
        # Calculate attribution scores (simplified SHAP-like)
        attribution = self._calculate_attribution(department, feature_vector)
        
        return {
            "department": department.value,
            "forecast_horizon_hours": horizon_hours,
            "forecast_timestamp": datetime.now().isoformat(),
            "point_forecast": ensemble_forecast,
            "lower_bound": ensemble_forecast - uncertainty,
            "upper_bound": ensemble_forecast + uncertainty,
            "confidence_level": 0.9,
            "attribution_scores": attribution,
            "model_metadata": {
                "feature_importance": self._get_feature_importance(department),
                "model_versions": self._get_model_versions(department)
            }
        }
    
    def _prepare_features(self, raw_features: Dict, department: Department) -> np.ndarray:
        """Prepare feature vector for modeling."""
        
        # Extract current time features
        now = datetime.now()
        hour_of_day = now.hour
        day_of_week = now.weekday()
        month = now.month
        is_weekend = day_of_week >= 5
        is_holiday = self._is_holiday(now)
        
        # Extract weather features (with defaults)
        weather_data = raw_features.get("weather_data", [{}])[-1] if raw_features.get("weather_data") else {}
        temperature = weather_data.get("temperature_c", 25.0)
        humidity = weather_data.get("humidity_percent", 60.0)
        aqi = weather_data.get("aqi", 50)
        pm25 = weather_data.get("pm25", 30.0)
        pm10 = weather_data.get("pm10", 50.0)
        
        # Extract mobility features
        mobility_data = raw_features.get("mobility_data", [{}])[-1] if raw_features.get("mobility_data") else {}
        mobility_index = mobility_data.get("value", 50.0)
        
        # Extract event features
        event_score = self._calculate_event_score(raw_features.get("event_data", []))
        
        # Calculate lag features and moving averages (simplified)
        patient_data = raw_features.get("patient_data", [])
        dept_data = [p for p in patient_data if p.get("department") == department.value]
        
        lag_1h = len([p for p in dept_data if self._is_within_hours(p.get("timestamp"), 1)])
        lag_24h = len([p for p in dept_data if self._is_within_hours(p.get("timestamp"), 24)])
        lag_168h = len([p for p in dept_data if self._is_within_hours(p.get("timestamp"), 168)])
        
        ma_24h = lag_24h / 24 if lag_24h > 0 else 0
        ma_168h = lag_168h / 168 if lag_168h > 0 else 0
        
        # Extract lab positivity rate
        lab_data = raw_features.get("lab_data", [])
        positivity_rate = np.mean([
            l.get("positivity_rate", 0.1) for l in lab_data if l.get("positivity_rate")
        ]) if lab_data else 0.1
        
        # Construct feature vector
        features = np.array([
            hour_of_day, day_of_week, month, float(is_weekend), float(is_holiday),
            temperature, humidity, aqi, pm25, pm10,
            mobility_index, event_score, lag_1h, lag_24h, lag_168h,
            ma_24h, ma_168h, positivity_rate
        ])
        
        return features
    
    def _generate_base_forecasts(
        self, 
        department: Department, 
        features: np.ndarray, 
        horizon: int
    ) -> Dict[str, float]:
        """Generate forecasts from base models."""
        
        # Simplified model predictions (in production, use actual trained models)
        base_demand = self._get_base_demand(department, features)
        
        # Add horizon-specific adjustments
        horizon_factor = max(0.8, 1.0 - (horizon / 168) * 0.3)  # Decay with horizon
        
        # Model 1: Gradient Boosting (XGBoost simulation)
        xgb_prediction = base_demand * horizon_factor * (1 + np.random.normal(0, 0.1))
        
        # Model 2: Time Series (ARIMA simulation)
        trend = 1.0 + (features[1] - 3) * 0.05  # Day-of-week trend
        seasonal = 1.0 + np.sin(features[0] * np.pi / 12) * 0.2  # Hour seasonality
        arima_prediction = base_demand * trend * seasonal * horizon_factor
        
        # Model 3: Neural Network (simple simulation)
        weather_factor = 1.0 + (features[7] - 50) * 0.01  # AQI impact
        event_factor = 1.0 + features[11] * 0.5  # Event impact
        neural_prediction = base_demand * weather_factor * event_factor * horizon_factor
        
        return {
            "xgboost": max(0, xgb_prediction),
            "arima": max(0, arima_prediction),
            "neural": max(0, neural_prediction)
        }
    
    def _combine_forecasts(self, department: Department, forecasts: Dict[str, float]) -> float:
        """Combine forecasts using ensemble weights."""
        weights = self.models[department.value]["ensemble_weights"]
        model_names = ["xgboost", "arima", "neural"]
        
        ensemble = sum(
            weights[i] * forecasts[model] 
            for i, model in enumerate(model_names)
        )
        
        return max(0, ensemble)
    
    def _estimate_uncertainty(self, department: Department, forecast: float, horizon: int) -> float:
        """Estimate forecast uncertainty."""
        # Uncertainty increases with horizon and forecast magnitude
        base_uncertainty = forecast * 0.2  # 20% base uncertainty
        horizon_penalty = (horizon / 24) * 0.1  # Additional uncertainty per day
        
        return base_uncertainty * (1 + horizon_penalty)
    
    def _calculate_attribution(self, department: Department, features: np.ndarray) -> Dict[str, float]:
        """Calculate feature attribution scores (simplified SHAP)."""
        
        # Simplified attribution based on feature importance
        feature_importance = {
            "hour_of_day": 0.15,
            "day_of_week": 0.10,
            "aqi": 0.12,
            "temperature": 0.08,
            "event_score": 0.15,
            "lag_24h": 0.20,
            "mobility_index": 0.10,
            "positivity_rate": 0.10
        }
        
        attribution = {}
        for i, feature_name in enumerate(self.feature_columns):
            if feature_name in feature_importance:
                # Simplified attribution: importance * feature_value / mean
                feature_value = features[i] if i < len(features) else 0
                attribution[feature_name] = feature_importance[feature_name] * (feature_value / 50.0)
        
        return attribution
    
    def _get_base_demand(self, department: Department, features: np.ndarray) -> float:
        """Get base demand for department."""
        base_volumes = {
            Department.ER: 15.0,
            Department.ICU: 2.0,
            Department.PULMONOLOGY: 8.0,
            Department.CARDIOLOGY: 6.0,
            Department.PEDIATRICS: 10.0,
            Department.OPD: 25.0
        }
        
        return base_volumes.get(department, 5.0)
    
    def _calculate_event_score(self, events: List[Dict]) -> float:
        """Calculate event impact score."""
        if not events:
            return 0.0
            
        # Score based on proximity and size of upcoming events
        now = datetime.now()
        score = 0.0
        
        for event in events:
            try:
                event_date = datetime.fromisoformat(event.get("start_date", ""))
                days_until = (event_date - now).days
                
                if 0 <= days_until <= 7:  # Events in next 7 days
                    attendance = event.get("expected_attendance", 1000)
                    proximity_factor = max(0, 1.0 - days_until / 7.0)
                    size_factor = min(1.0, attendance / 50000)  # Normalize by max expected
                    score += proximity_factor * size_factor
            except:
                continue
                
        return min(1.0, score)  # Cap at 1.0
    
    def _is_holiday(self, date: datetime) -> bool:
        """Check if date is a holiday (simplified)."""
        # In production, use a proper holiday calendar
        return date.weekday() >= 5  # Weekend as proxy
    
    def _is_within_hours(self, timestamp_str: str, hours: int) -> bool:
        """Check if timestamp is within specified hours from now."""
        try:
            timestamp = datetime.fromisoformat(timestamp_str)
            diff = datetime.now() - timestamp
            return 0 <= diff.total_seconds() <= hours * 3600
        except:
            return False
    
    def _get_feature_importance(self, department: Department) -> Dict[str, float]:
        """Get feature importance for department (placeholder)."""
        return {
            "lag_24h": 0.25,
            "hour_of_day": 0.20,
            "aqi": 0.15,
            "event_score": 0.15,
            "day_of_week": 0.10,
            "temperature": 0.08,
            "mobility_index": 0.07
        }
    
    def _get_model_versions(self, department: Department) -> Dict[str, str]:
        """Get model version information."""
        return {
            "xgboost": "v1.2.0",
            "arima": "v1.0.0", 
            "neural": "v0.9.0",
            "ensemble": "v1.1.0"
        }
