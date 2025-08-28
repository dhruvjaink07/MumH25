"""
Evaluation agent for monitoring system performance and learning.
"""
from typing import Dict, List, Any
from datetime import datetime

from agents.base import BaseAgent, AgentMessage, AgentResponse


class EvaluationAgent(BaseAgent):
    """
    Agent responsible for monitoring forecast accuracy, system performance,
    and triggering model updates based on outcomes.
    """
    
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process evaluation requests."""
        if message.message_type == "log_cycle":
            await self._log_cycle_results(message.payload)
            return AgentResponse(success=True, data={"logged": True})
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _log_cycle_results(self, data: Dict) -> None:
        """Log cycle results for future analysis."""
        self.logger.info("Logging cycle results for evaluation...")
        
        # In production, this would store to a database for analysis
        forecasts = data.get("forecasts", [])
        actions = data.get("actions_taken", [])
        
        self.logger.info(f"Logged {len(forecasts)} forecasts and {len(actions)} actions")


class GovernanceAgent(BaseAgent):
    """
    Agent responsible for privacy, compliance, and approval workflows.
    """
    
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process governance requests."""
        if message.message_type == "review_plans":
            approval = await self._review_plans(message.payload)
            return AgentResponse(success=True, data=approval)
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _review_plans(self, plans: Dict) -> Dict[str, Any]:
        """Review and approve/reject plans."""
        self.logger.info("Reviewing plans for governance compliance...")
        
        # Simplified auto-approval for demo
        # In production, this would implement actual approval workflows
        return {
            "approved": True,
            "approval_timestamp": datetime.now().isoformat(),
            "approved_by": "auto_governance",
            "conditions": []
        }


class SupplyChainAgent(BaseAgent):
    """
    Agent responsible for supply chain optimization and procurement.
    """
    
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process supply chain requests."""
        if message.message_type == "plan_supplies":
            plan = await self._plan_supplies(message.payload)
            return AgentResponse(success=True, data=plan)
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _plan_supplies(self, data: Dict) -> Dict[str, Any]:
        """Generate supply planning recommendations."""
        self.logger.info("Generating supply chain recommendations...")
        
        # Simplified supply planning for demo
        classification = data.get("classification", {})
        department = classification.get("department", "general")
        level = classification.get("level", "normal")
        
        recommendations = []
        
        if level in ["watch", "alert"]:
            # Generate some sample supply recommendations
            base_supplies = {
                "emergency": ["N95_masks", "oxygen_tanks", "IV_fluids", "emergency_medications"],
                "pulmonology": ["nebulizer_kits", "inhalers", "oxygen_concentrators", "bronchodilators"],
                "cardiology": ["cardiac_monitors", "defibrillator_pads", "cardiac_medications"],
                "pediatrics": ["pediatric_masks", "small_IV_catheters", "pediatric_medications"]
            }
            
            supplies = base_supplies.get(department, ["general_supplies", "PPE", "medications"])
            
            for supply in supplies:
                recommendations.append({
                    "sku": f"{supply}_001",
                    "item_name": supply.replace("_", " ").title(),
                    "current_stock": 100,
                    "recommended_order": 50 if level == "alert" else 25,
                    "safety_stock_level": 75,
                    "lead_time_days": 2,
                    "unit_cost": 15.0,
                    "total_cost": (50 if level == "alert" else 25) * 15.0,
                    "urgency": level
                })
        
        return {
            "department": department,
            "recommendations": recommendations,
            "total_cost": sum(r["total_cost"] for r in recommendations),
            "planning_timestamp": datetime.now().isoformat()
        }
