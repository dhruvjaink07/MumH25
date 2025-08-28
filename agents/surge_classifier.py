"""
Surge classifier agent for detecting and classifying patient surges.
"""
from typing import Dict, List, Any, Optional
import numpy as np
from datetime import datetime
import logging

from agents.base import BaseAgent, AgentMessage, AgentResponse
from models.schemas import SurgeLevel, Department


class SurgeClassifierAgent(BaseAgent):
    """
    Agent responsible for classifying upcoming time intervals into
    Normal/Watch/Alert based on forecast quantiles and anomaly scores.
    """
    
    def __init__(self, config):
        super().__init__(config)
        self.thresholds = {}
        self.baseline_volumes = {}
        
    async def initialize(self) -> None:
        """Initialize surge detection thresholds."""
        self.logger.info("Initializing surge classification thresholds...")
        
        # Define surge thresholds per department (percentiles of normal distribution)
        for dept in Department:
            self.thresholds[dept.value] = {
                "watch_percentile": 75,    # 75th percentile triggers Watch
                "alert_percentile": 90,    # 90th percentile triggers Alert
                "uncertainty_multiplier": 1.5  # Factor for uncertainty consideration
            }
            
        # Baseline volumes (historical averages)
        self.baseline_volumes = {
            Department.ER.value: 15.0,
            Department.ICU.value: 2.0,
            Department.PULMONOLOGY.value: 8.0,
            Department.CARDIOLOGY.value: 6.0,
            Department.PEDIATRICS.value: 10.0,
            Department.OPD.value: 25.0
        }
        
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process surge classification requests."""
        if message.message_type == "classify_surge":
            forecasts = message.payload.get("forecasts", [])
            classifications = await self._classify_surges(forecasts)
            return AgentResponse(success=True, data={"classifications": classifications})
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _classify_surges(self, forecasts: List[Dict]) -> List[Dict]:
        """Classify surge levels for all forecasts."""
        self.logger.info(f"Classifying {len(forecasts)} forecasts for surge levels...")
        
        classifications = []
        
        # Group forecasts by department
        dept_forecasts = {}
        for forecast in forecasts:
            dept = forecast.get("department")
            if dept not in dept_forecasts:
                dept_forecasts[dept] = []
            dept_forecasts[dept].append(forecast)
        
        # Classify each department
        for dept, dept_forecast_list in dept_forecasts.items():
            classification = await self._classify_department_surge(dept, dept_forecast_list)
            if classification:
                classifications.append(classification)
        
        return classifications
    
    async def _classify_department_surge(
        self, 
        department: str, 
        forecasts: List[Dict]
    ) -> Optional[Dict]:
        """Classify surge level for a specific department."""
        
        if not forecasts:
            return None
            
        # Get the shortest horizon forecast (most reliable)
        forecasts.sort(key=lambda x: x.get("forecast_horizon_hours", 999))
        primary_forecast = forecasts[0]
        
        # Extract forecast values
        point_forecast = primary_forecast.get("point_forecast", 0)
        upper_bound = primary_forecast.get("upper_bound", point_forecast)
        lower_bound = primary_forecast.get("lower_bound", point_forecast)
        
        # Get baseline volume for comparison
        baseline = self.baseline_volumes.get(department, 10.0)
        
        # Calculate surge indicators
        surge_ratio = point_forecast / baseline if baseline > 0 else 1.0
        uncertainty = (upper_bound - lower_bound) / 2.0
        confidence = self._calculate_confidence(point_forecast, uncertainty)
        
        # Determine surge level
        level = self._determine_surge_level(department, surge_ratio, confidence)
        
        # Identify potential drivers
        drivers = self._identify_surge_drivers(primary_forecast)
        
        # Calculate overall confidence
        classification_confidence = self._calculate_classification_confidence(
            surge_ratio, confidence, level
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "department": department,
            "level": level.value,
            "confidence": classification_confidence,
            "surge_ratio": surge_ratio,
            "point_forecast": point_forecast,
            "baseline_volume": baseline,
            "forecast_window_hours": primary_forecast.get("forecast_horizon_hours", 24),
            "drivers": drivers,
            "uncertainty": uncertainty,
            "thresholds_used": self.thresholds.get(department, {}),
            "metadata": {
                "all_forecasts": forecasts,
                "classification_timestamp": datetime.now().isoformat()
            }
        }
    
    def _determine_surge_level(
        self, 
        department: str, 
        surge_ratio: float, 
        confidence: float
    ) -> SurgeLevel:
        """Determine surge level based on ratio and confidence."""
        
        thresholds = self.thresholds.get(department, {})
        watch_threshold = 1.0 + (thresholds.get("watch_percentile", 75) - 50) / 100.0  # ~1.25
        alert_threshold = 1.0 + (thresholds.get("alert_percentile", 90) - 50) / 100.0  # ~1.40
        
        # Adjust thresholds based on confidence
        confidence_factor = max(0.5, confidence)  # Don't let confidence go too low
        adjusted_watch = watch_threshold / confidence_factor
        adjusted_alert = alert_threshold / confidence_factor
        
        if surge_ratio >= adjusted_alert:
            return SurgeLevel.ALERT
        elif surge_ratio >= adjusted_watch:
            return SurgeLevel.WATCH
        else:
            return SurgeLevel.NORMAL
    
    def _calculate_confidence(self, point_forecast: float, uncertainty: float) -> float:
        """Calculate confidence in the forecast."""
        if point_forecast == 0:
            return 0.0
            
        # Confidence inversely related to relative uncertainty
        relative_uncertainty = uncertainty / point_forecast
        confidence = max(0.1, 1.0 - relative_uncertainty)
        
        return min(1.0, confidence)
    
    def _identify_surge_drivers(self, forecast: Dict) -> List[str]:
        """Identify likely drivers of the surge based on attribution scores."""
        attribution = forecast.get("attribution_scores", {})
        
        if not attribution:
            return ["unknown"]
        
        # Sort by absolute attribution score
        sorted_attribution = sorted(
            attribution.items(), 
            key=lambda x: abs(x[1]), 
            reverse=True
        )
        
        drivers = []
        threshold = 0.1  # Minimum attribution to consider as a driver
        
        for feature, score in sorted_attribution[:5]:  # Top 5 features
            if abs(score) >= threshold:
                driver = self._map_feature_to_driver(feature, score)
                if driver:
                    drivers.append(driver)
        
        return drivers if drivers else ["baseline_variation"]
    
    def _map_feature_to_driver(self, feature: str, score: float) -> Optional[str]:
        """Map feature attribution to interpretable driver names."""
        
        driver_mapping = {
            "aqi": "air_quality" if score > 0 else None,
            "pm25": "pollution" if score > 0 else None,
            "pm10": "pollution" if score > 0 else None,
            "temperature": "weather" if abs(score) > 0.1 else None,
            "event_score": "festival_event" if score > 0 else None,
            "positivity_rate": "epidemic" if score > 0 else None,
            "mobility_index": "mobility_change" if abs(score) > 0.1 else None,
            "day_of_week": "seasonal_pattern" if abs(score) > 0.1 else None,
            "hour_of_day": "daily_pattern" if abs(score) > 0.1 else None,
            "lag_24h": "trend_continuation" if score > 0 else None
        }
        
        return driver_mapping.get(feature)
    
    def _calculate_classification_confidence(
        self, 
        surge_ratio: float, 
        forecast_confidence: float, 
        level: SurgeLevel
    ) -> float:
        """Calculate overall confidence in the classification."""
        
        # Base confidence from forecast quality
        base_confidence = forecast_confidence
        
        # Adjust based on how clear the surge signal is
        if level == SurgeLevel.ALERT:
            if surge_ratio >= 1.5:  # Very clear signal
                signal_confidence = 0.9
            elif surge_ratio >= 1.3:  # Moderate signal
                signal_confidence = 0.7
            else:  # Weak signal
                signal_confidence = 0.5
        elif level == SurgeLevel.WATCH:
            if surge_ratio >= 1.3:  # Clear signal
                signal_confidence = 0.8
            elif surge_ratio >= 1.2:  # Moderate signal
                signal_confidence = 0.6
            else:  # Weak signal
                signal_confidence = 0.4
        else:  # NORMAL
            signal_confidence = 0.8  # High confidence in normal classification
        
        # Combine confidences
        overall_confidence = (base_confidence + signal_confidence) / 2.0
        
        return min(1.0, max(0.1, overall_confidence))
    
    def get_surge_summary(self, classifications: List[Dict]) -> Dict[str, Any]:
        """Generate a summary of surge classifications."""
        
        summary = {
            "total_departments": len(classifications),
            "alert_count": 0,
            "watch_count": 0,
            "normal_count": 0,
            "high_risk_departments": [],
            "primary_drivers": {},
            "overall_risk_level": SurgeLevel.NORMAL.value
        }
        
        driver_counts = {}
        
        for classification in classifications:
            level = classification.get("level")
            department = classification.get("department")
            drivers = classification.get("drivers", [])
            
            # Count by level
            if level == SurgeLevel.ALERT.value:
                summary["alert_count"] += 1
                summary["high_risk_departments"].append(department)
            elif level == SurgeLevel.WATCH.value:
                summary["watch_count"] += 1
            else:
                summary["normal_count"] += 1
            
            # Count drivers
            for driver in drivers:
                driver_counts[driver] = driver_counts.get(driver, 0) + 1
        
        # Determine overall risk level
        if summary["alert_count"] > 0:
            summary["overall_risk_level"] = SurgeLevel.ALERT.value
        elif summary["watch_count"] > 0:
            summary["overall_risk_level"] = SurgeLevel.WATCH.value
        
        # Top drivers
        summary["primary_drivers"] = dict(
            sorted(driver_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        )
        
        return summary
