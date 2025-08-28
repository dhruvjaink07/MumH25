"""
Resource optimizer agent for staffing and capacity planning.
"""
from typing import Dict, List, Any, Optional
import numpy as np
from datetime import datetime, timedelta
import logging

from agents.base import BaseAgent, AgentMessage, AgentResponse
from models.schemas import Department, StaffRole, StaffingRecommendation


class ResourceOptimizerAgent(BaseAgent):
    """
    Agent responsible for converting demand forecasts into actionable
    staffing recommendations using optimization algorithms.
    """
    
    def __init__(self, config):
        super().__init__(config)
        self.staff_capacities = {}
        self.wage_rates = {}
        self.current_staffing = {}
        
    async def initialize(self) -> None:
        """Initialize optimization parameters."""
        self.logger.info("Initializing resource optimization parameters...")
        
        # Staff capacity (patients per hour per staff member)
        self.staff_capacities = {
            StaffRole.PHYSICIAN: {
                Department.ER: 4,
                Department.ICU: 2,
                Department.PULMONOLOGY: 6,
                Department.CARDIOLOGY: 6,
                Department.PEDIATRICS: 8,
                Department.OPD: 12
            },
            StaffRole.NURSE: {
                Department.ER: 6,
                Department.ICU: 1,
                Department.PULMONOLOGY: 8,
                Department.CARDIOLOGY: 8,
                Department.PEDIATRICS: 10,
                Department.OPD: 15
            },
            StaffRole.TECHNICIAN: {
                Department.ER: 10,
                Department.ICU: 3,
                Department.PULMONOLOGY: 12,
                Department.CARDIOLOGY: 10,
                Department.PEDIATRICS: 15,
                Department.OPD: 20
            },
            StaffRole.RESPIRATORY_THERAPIST: {
                Department.ER: 8,
                Department.ICU: 4,
                Department.PULMONOLOGY: 6,
                Department.CARDIOLOGY: 12,
                Department.PEDIATRICS: 12,
                Department.OPD: 20
            }
        }
        
        # Hourly wage rates (USD)
        self.wage_rates = {
            StaffRole.PHYSICIAN: 80,
            StaffRole.NURSE: 35,
            StaffRole.TECHNICIAN: 25,
            StaffRole.RESPIRATORY_THERAPIST: 40
        }
        
        # Current baseline staffing
        self.current_staffing = {
            Department.ER: {
                StaffRole.PHYSICIAN: 2,
                StaffRole.NURSE: 4,
                StaffRole.TECHNICIAN: 2,
                StaffRole.RESPIRATORY_THERAPIST: 1
            },
            Department.ICU: {
                StaffRole.PHYSICIAN: 1,
                StaffRole.NURSE: 6,
                StaffRole.TECHNICIAN: 2,
                StaffRole.RESPIRATORY_THERAPIST: 2
            },
            Department.PULMONOLOGY: {
                StaffRole.PHYSICIAN: 1,
                StaffRole.NURSE: 2,
                StaffRole.TECHNICIAN: 1,
                StaffRole.RESPIRATORY_THERAPIST: 2
            },
            Department.CARDIOLOGY: {
                StaffRole.PHYSICIAN: 1,
                StaffRole.NURSE: 2,
                StaffRole.TECHNICIAN: 1,
                StaffRole.RESPIRATORY_THERAPIST: 0
            },
            Department.PEDIATRICS: {
                StaffRole.PHYSICIAN: 1,
                StaffRole.NURSE: 3,
                StaffRole.TECHNICIAN: 1,
                StaffRole.RESPIRATORY_THERAPIST: 0
            },
            Department.OPD: {
                StaffRole.PHYSICIAN: 3,
                StaffRole.NURSE: 2,
                StaffRole.TECHNICIAN: 1,
                StaffRole.RESPIRATORY_THERAPIST: 0
            }
        }
        
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process resource optimization requests."""
        if message.message_type == "optimize_staffing":
            forecasts = message.payload.get("forecasts", [])
            classification = message.payload.get("classification", {})
            
            recommendations = await self._optimize_staffing(forecasts, classification)
            return AgentResponse(success=True, data=recommendations)
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _optimize_staffing(
        self, 
        forecasts: List[Dict], 
        classification: Dict
    ) -> Dict[str, Any]:
        """Generate staffing optimization recommendations."""
        
        department = classification.get("department")
        surge_level = classification.get("level")
        forecast_window = classification.get("forecast_window_hours", 24)
        
        self.logger.info(
            f"Optimizing staffing for {department} with {surge_level} level surge"
        )
        
        # Get relevant forecasts for the department
        dept_forecasts = [
            f for f in forecasts 
            if f.get("department") == department and 
               f.get("forecast_horizon_hours", 0) <= forecast_window
        ]
        
        if not dept_forecasts:
            return {"recommendations": [], "total_cost_impact": 0}
        
        # Use the most reliable forecast (shortest horizon)
        primary_forecast = min(dept_forecasts, key=lambda x: x.get("forecast_horizon_hours", 999))
        
        # Calculate staffing requirements
        recommendations = self._calculate_staffing_requirements(
            department, primary_forecast, surge_level
        )
        
        # Optimize staffing allocation
        optimized_recommendations = self._optimize_allocation(department, recommendations)
        
        # Calculate cost impact
        total_cost_impact = sum(r["cost_impact"] for r in optimized_recommendations)
        
        return {
            "department": department,
            "surge_level": surge_level,
            "forecast_data": primary_forecast,
            "recommendations": optimized_recommendations,
            "total_cost_impact": total_cost_impact,
            "optimization_timestamp": datetime.now().isoformat(),
            "valid_from": datetime.now().isoformat(),
            "valid_until": (datetime.now() + timedelta(hours=forecast_window)).isoformat()
        }
    
    def _calculate_staffing_requirements(
        self, 
        department: str, 
        forecast: Dict, 
        surge_level: str
    ) -> List[Dict]:
        """Calculate base staffing requirements from forecast."""
        
        dept_enum = Department(department)
        predicted_volume = forecast.get("point_forecast", 0)
        uncertainty = forecast.get("upper_bound", predicted_volume) - predicted_volume
        
        # Add safety buffer based on surge level
        safety_multipliers = {
            "normal": 1.0,
            "watch": 1.1,
            "alert": 1.2
        }
        
        safety_multiplier = safety_multipliers.get(surge_level, 1.0)
        adjusted_volume = predicted_volume * safety_multiplier + uncertainty * 0.5
        
        recommendations = []
        
        # Calculate requirements for each staff role
        for role in StaffRole:
            if dept_enum in self.staff_capacities.get(role, {}):
                capacity_per_staff = self.staff_capacities[role][dept_enum]
                required_staff = max(1, int(np.ceil(adjusted_volume / capacity_per_staff)))
                current_staff = self.current_staffing.get(dept_enum, {}).get(role, 0)
                
                delta = required_staff - current_staff
                cost_impact = delta * self.wage_rates.get(role, 30) * 8  # 8-hour shift
                
                if delta != 0:  # Only recommend changes
                    recommendations.append({
                        "role": role.value,
                        "current_count": current_staff,
                        "required_count": required_staff,
                        "delta": delta,
                        "cost_impact": cost_impact,
                        "priority": self._calculate_priority(role, dept_enum, surge_level),
                        "justification": self._generate_justification(
                            role, dept_enum, delta, adjusted_volume, capacity_per_staff
                        )
                    })
        
        return recommendations
    
    def _optimize_allocation(self, department: str, recommendations: List[Dict]) -> List[StaffingRecommendation]:
        """Optimize staffing allocation using constraints."""
        
        # Sort by priority (high priority first)
        recommendations.sort(key=lambda x: x["priority"], reverse=True)
        
        optimized = []
        total_budget_impact = 0
        budget_limit = 5000  # Daily budget limit for additional staffing
        
        for rec in recommendations:
            # Check budget constraints
            if total_budget_impact + rec["cost_impact"] <= budget_limit or rec["delta"] < 0:
                # Create optimized recommendation
                optimized_rec = StaffingRecommendation(
                    department=Department(department),
                    shift_start=datetime.now().replace(minute=0, second=0, microsecond=0),
                    role=StaffRole(rec["role"]),
                    recommended_count=rec["required_count"],
                    current_count=rec["current_count"],
                    delta=rec["delta"],
                    cost_impact=rec["cost_impact"],
                    justification=rec["justification"]
                )
                
                optimized.append(optimized_rec.dict())
                total_budget_impact += max(0, rec["cost_impact"])  # Only count positive costs
            else:
                # Partial allocation if possible
                if rec["delta"] > 0:
                    remaining_budget = budget_limit - total_budget_impact
                    hourly_rate = self.wage_rates.get(StaffRole(rec["role"]), 30)
                    max_additional_staff = int(remaining_budget / (hourly_rate * 8))
                    
                    if max_additional_staff > 0:
                        partial_delta = min(rec["delta"], max_additional_staff)
                        partial_cost = partial_delta * hourly_rate * 8
                        
                        optimized_rec = StaffingRecommendation(
                            department=Department(department),
                            shift_start=datetime.now().replace(minute=0, second=0, microsecond=0),
                            role=StaffRole(rec["role"]),
                            recommended_count=rec["current_count"] + partial_delta,
                            current_count=rec["current_count"],
                            delta=partial_delta,
                            cost_impact=partial_cost,
                            justification=f"Partial allocation due to budget constraints: {rec['justification']}"
                        )
                        
                        optimized.append(optimized_rec.dict())
                        total_budget_impact += partial_cost
        
        return optimized
    
    def _calculate_priority(self, role: StaffRole, department: Department, surge_level: str) -> float:
        """Calculate priority score for staffing recommendation."""
        
        # Base priority by role criticality
        role_priorities = {
            StaffRole.PHYSICIAN: 1.0,
            StaffRole.NURSE: 0.9,
            StaffRole.RESPIRATORY_THERAPIST: 0.8,
            StaffRole.TECHNICIAN: 0.7
        }
        
        # Department urgency multiplier
        dept_urgency = {
            Department.ER: 1.0,
            Department.ICU: 1.0,
            Department.PULMONOLOGY: 0.8,
            Department.CARDIOLOGY: 0.8,
            Department.PEDIATRICS: 0.9,
            Department.OPD: 0.6
        }
        
        # Surge level multiplier
        surge_multipliers = {
            "alert": 1.2,
            "watch": 1.1,
            "normal": 1.0
        }
        
        priority = (
            role_priorities.get(role, 0.5) * 
            dept_urgency.get(department, 0.7) * 
            surge_multipliers.get(surge_level, 1.0)
        )
        
        return priority
    
    def _generate_justification(
        self, 
        role: StaffRole, 
        department: Department, 
        delta: int, 
        volume: float, 
        capacity: int
    ) -> str:
        """Generate human-readable justification for staffing change."""
        
        action = "increase" if delta > 0 else "decrease"
        abs_delta = abs(delta)
        
        if delta > 0:
            return (
                f"Predicted volume of {volume:.1f} patients requires {abs_delta} additional "
                f"{role.value}(s) (capacity: {capacity} patients/hour each) to maintain "
                f"service levels in {department.value}."
            )
        else:
            return (
                f"Lower predicted volume allows reduction of {abs_delta} "
                f"{role.value}(s) in {department.value} while maintaining service levels."
            )
    
    def get_staffing_summary(self, recommendations: List[Dict]) -> Dict[str, Any]:
        """Generate staffing summary across all departments."""
        
        summary = {
            "total_recommendations": len(recommendations),
            "staff_increases": 0,
            "staff_decreases": 0,
            "total_cost_impact": 0,
            "roles_affected": set(),
            "departments_affected": set()
        }
        
        for rec in recommendations:
            delta = rec.get("delta", 0)
            if delta > 0:
                summary["staff_increases"] += delta
            elif delta < 0:
                summary["staff_decreases"] += abs(delta)
            
            summary["total_cost_impact"] += rec.get("cost_impact", 0)
            summary["roles_affected"].add(rec.get("role"))
            summary["departments_affected"].add(rec.get("department"))
        
        # Convert sets to lists for JSON serialization
        summary["roles_affected"] = list(summary["roles_affected"])
        summary["departments_affected"] = list(summary["departments_affected"])
        
        return summary
