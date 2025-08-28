"""
Orchestrator agent that coordinates all other agents in the system.
"""
from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime, timedelta
import logging

from agents.base import BaseAgent, AgentConfig, AgentMessage, AgentResponse
from models.schemas import SurgeLevel, Department


class OrchestratorAgent(BaseAgent):
    """
    Main orchestrator that coordinates all agents in the patient surge management system.
    Implements the daily cycle and handles agent communication.
    """
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.agents: Dict[str, BaseAgent] = {}
        self.task_queue = asyncio.Queue()
        self.cycle_interval_hours = 1  # Run cycle every hour
        
    def register_agent(self, agent: BaseAgent) -> None:
        """Register an agent with the orchestrator."""
        self.agents[agent.name] = agent
        self.logger.info(f"Registered agent: {agent.name}")
        
    async def start_all_agents(self) -> None:
        """Start all registered agents."""
        for agent in self.agents.values():
            await agent.start()
            # Start message processing for each agent
            asyncio.create_task(agent.process_messages())
            
    async def stop_all_agents(self) -> None:
        """Stop all registered agents."""
        for agent in self.agents.values():
            await agent.stop()
            
    async def send_to_agent(self, agent_name: str, message: AgentMessage) -> AgentResponse:
        """Send a message to a specific agent."""
        if agent_name not in self.agents:
            return AgentResponse(
                success=False,
                error=f"Agent {agent_name} not found"
            )
            
        try:
            # For demo purposes, directly call the agent's process method
            response = await self.agents[agent_name].process(message)
            return response if response else AgentResponse(success=False, error="No response")
        except Exception as e:
            return AgentResponse(
                success=False,
                error=f"Failed to send message to {agent_name}: {str(e)}"
            )
            
    async def daily_cycle(self) -> Dict[str, Any]:
        """
        Execute the main daily cycle:
        1. Data ingestion
        2. Signal fusion
        3. Demand forecasting
        4. Surge classification
        5. Resource optimization (if needed)
        6. Advisory generation (if needed)
        7. Evaluation logging
        """
        cycle_start = datetime.now()
        self.logger.info(f"Starting daily cycle at {cycle_start}")
        
        try:
            # Step 1: Data Ingestion
            raw_data = await self._execute_data_ingestion()
            
            # Step 2: Signal Fusion
            features = await self._execute_signal_fusion(raw_data)
            
            # Step 3: Demand Forecasting
            forecasts = await self._execute_demand_forecasting(features)
            
            # Step 4: Surge Classification
            surge_classifications = await self._execute_surge_classification(forecasts)
            
            # Step 5-6: Resource optimization and advisories (if surge detected)
            actions_taken = []
            for classification in surge_classifications:
                if classification['level'] in [SurgeLevel.WATCH, SurgeLevel.ALERT]:
                    # Resource optimization
                    staffing_plan = await self._execute_resource_optimization(
                        forecasts, classification
                    )
                    
                    # Supply chain planning
                    supply_plan = await self._execute_supply_planning(
                        forecasts, classification
                    )
                    
                    # Advisory generation
                    advisories = await self._execute_advisory_generation(
                        classification
                    )
                    
                    # Submit for approval (governance)
                    approval_result = await self._submit_for_approval({
                        'staffing_plan': staffing_plan,
                        'supply_plan': supply_plan,
                        'advisories': advisories
                    })
                    
                    actions_taken.append({
                        'department': classification['department'],
                        'level': classification['level'],
                        'staffing_plan': staffing_plan,
                        'supply_plan': supply_plan,
                        'advisories': advisories,
                        'approved': approval_result.get('approved', False)
                    })
            
            # Step 7: Evaluation logging
            await self._execute_evaluation_logging(forecasts, actions_taken)
            
            cycle_end = datetime.now()
            cycle_duration = (cycle_end - cycle_start).total_seconds()
            
            self.logger.info(
                f"Daily cycle completed in {cycle_duration:.2f} seconds. "
                f"Actions taken for {len(actions_taken)} departments."
            )
            
            return {
                'cycle_start': cycle_start,
                'cycle_duration_seconds': cycle_duration,
                'forecasts': forecasts,
                'surge_classifications': surge_classifications,
                'actions_taken': actions_taken,
                'success': True
            }
            
        except Exception as e:
            self.logger.error(f"Daily cycle failed: {str(e)}")
            return {
                'cycle_start': cycle_start,
                'success': False,
                'error': str(e)
            }
    
    async def _execute_data_ingestion(self) -> Dict:
        """Execute data ingestion step."""
        message = AgentMessage(
            sender=self.name,
            recipient="data_ingestion",
            message_type="collect_data",
            payload={},
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("data_ingestion", message)
        return response.data or {} if response.success else {}
    
    async def _execute_signal_fusion(self, raw_data: Dict) -> Dict:
        """Execute signal fusion step."""
        message = AgentMessage(
            sender=self.name,
            recipient="signal_fusion",
            message_type="transform_data",
            payload={"raw_data": raw_data},
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("signal_fusion", message)
        return response.data or {} if response.success else {}
    
    async def _execute_demand_forecasting(self, features: Dict) -> List[Dict]:
        """Execute demand forecasting step."""
        message = AgentMessage(
            sender=self.name,
            recipient="demand_forecast",
            message_type="generate_forecasts",
            payload={
                "features": features,
                "horizons": [24, 72, 168]  # 24h, 72h, 7d
            },
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("demand_forecast", message)
        if response.success and response.data:
            return response.data.get('forecasts', [])
        return []
    
    async def _execute_surge_classification(self, forecasts: List[Dict]) -> List[Dict]:
        """Execute surge classification step."""
        message = AgentMessage(
            sender=self.name,
            recipient="surge_classifier",
            message_type="classify_surge",
            payload={"forecasts": forecasts},
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("surge_classifier", message)
        if response.success and response.data:
            return response.data.get('classifications', [])
        return []
    
    async def _execute_resource_optimization(self, forecasts: List[Dict], classification: Dict) -> Dict:
        """Execute resource optimization step."""
        message = AgentMessage(
            sender=self.name,
            recipient="resource_optimizer",
            message_type="optimize_staffing",
            payload={
                "forecasts": forecasts,
                "classification": classification
            },
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("resource_optimizer", message)
        return response.data or {} if response.success else {}
    
    async def _execute_supply_planning(self, forecasts: List[Dict], classification: Dict) -> Dict:
        """Execute supply chain planning step."""
        message = AgentMessage(
            sender=self.name,
            recipient="supply_chain",
            message_type="plan_supplies",
            payload={
                "forecasts": forecasts,
                "classification": classification
            },
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("supply_chain", message)
        return response.data or {} if response.success else {}
    
    async def _execute_advisory_generation(self, classification: Dict) -> List[Dict]:
        """Execute advisory generation step."""
        message = AgentMessage(
            sender=self.name,
            recipient="advisory",
            message_type="generate_advisories",
            payload={"classification": classification},
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("advisory", message)
        if response.success and response.data:
            return response.data.get('advisories', [])
        return []
    
    async def _submit_for_approval(self, plans: Dict) -> Dict:
        """Submit plans for governance approval."""
        message = AgentMessage(
            sender=self.name,
            recipient="governance",
            message_type="review_plans",
            payload=plans,
            timestamp=datetime.now()
        )
        
        response = await self.send_to_agent("governance", message)
        return response.data or {"approved": False} if response.success else {"approved": False}
    
    async def _execute_evaluation_logging(self, forecasts: List[Dict], actions: List[Dict]) -> None:
        """Execute evaluation logging step."""
        message = AgentMessage(
            sender=self.name,
            recipient="evaluation",
            message_type="log_cycle",
            payload={
                "forecasts": forecasts,
                "actions_taken": actions,
                "timestamp": datetime.now().isoformat()
            },
            timestamp=datetime.now()
        )
        
        await self.send_to_agent("evaluation", message)
    
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process messages sent to the orchestrator."""
        if message.message_type == "run_cycle":
            result = await self.daily_cycle()
            return AgentResponse(success=True, data=result)
        elif message.message_type == "get_status":
            status = {
                "active_agents": len([a for a in self.agents.values() if a.is_running()]),
                "total_agents": len(self.agents),
                "agent_status": {name: agent.get_status() for name, agent in self.agents.items()}
            }
            return AgentResponse(success=True, data=status)
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def run_continuous_cycle(self) -> None:
        """Run the daily cycle continuously at specified intervals."""
        while self._running:
            try:
                await self.daily_cycle()
                await asyncio.sleep(self.cycle_interval_hours * 3600)  # Convert to seconds
            except Exception as e:
                self.logger.error(f"Error in continuous cycle: {str(e)}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying
