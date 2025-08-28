"""
Main application entry point for the agentic patient surge management system.
"""
import asyncio
import logging
from datetime import datetime
import json
from typing import Dict, Any

from agents.base import AgentConfig
from agents.orchestrator import OrchestratorAgent
from agents.data_ingestion import DataIngestionAgent
from agents.signal_fusion import SignalFusionAgent
from agents.demand_forecast import DemandForecastAgent
from agents.surge_classifier import SurgeClassifierAgent
from agents.resource_optimizer import ResourceOptimizerAgent
from agents.advisory import AdvisoryAgent
from agents.support_agents import EvaluationAgent, GovernanceAgent, SupplyChainAgent


class PatientSurgeManagementSystem:
    """
    Main system class that initializes and coordinates all agents.
    """
    
    def __init__(self):
        self.orchestrator = None
        self.agents = {}
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self) -> None:
        """Initialize the complete system."""
        self.logger.info("Initializing Patient Surge Management System...")
        
        # Create orchestrator
        orchestrator_config = AgentConfig(
            name="orchestrator",
            enabled=True,
            log_level="INFO"
        )
        self.orchestrator = OrchestratorAgent(orchestrator_config)
        
        # Create and register agents
        await self._create_agents()
        await self._register_agents()
        
        # Start all agents
        await self.orchestrator.start_all_agents()
        
        self.logger.info("System initialization complete!")
    
    async def _create_agents(self) -> None:
        """Create all specialized agents."""
        
        # Data Ingestion Agent
        data_config = AgentConfig(name="data_ingestion", enabled=True)
        self.agents["data_ingestion"] = DataIngestionAgent(data_config)
        
        # Signal Fusion Agent
        signal_config = AgentConfig(name="signal_fusion", enabled=True)
        self.agents["signal_fusion"] = SignalFusionAgent(signal_config)
        
        # Demand Forecast Agent
        forecast_config = AgentConfig(name="demand_forecast", enabled=True)
        self.agents["demand_forecast"] = DemandForecastAgent(forecast_config)
        
        # Surge Classifier Agent
        classifier_config = AgentConfig(name="surge_classifier", enabled=True)
        self.agents["surge_classifier"] = SurgeClassifierAgent(classifier_config)
        
        # Resource Optimizer Agent
        optimizer_config = AgentConfig(name="resource_optimizer", enabled=True)
        self.agents["resource_optimizer"] = ResourceOptimizerAgent(optimizer_config)
        
        # Advisory Agent
        advisory_config = AgentConfig(name="advisory", enabled=True)
        self.agents["advisory"] = AdvisoryAgent(advisory_config)
        
        # Support Agents
        supply_config = AgentConfig(name="supply_chain", enabled=True)
        self.agents["supply_chain"] = SupplyChainAgent(supply_config)
        
        eval_config = AgentConfig(name="evaluation", enabled=True)
        self.agents["evaluation"] = EvaluationAgent(eval_config)
        
        gov_config = AgentConfig(name="governance", enabled=True)
        self.agents["governance"] = GovernanceAgent(gov_config)
        
    async def _register_agents(self) -> None:
        """Register all agents with the orchestrator."""
        if self.orchestrator:
            for agent in self.agents.values():
                self.orchestrator.register_agent(agent)
    
    async def run_single_cycle(self) -> Dict[str, Any]:
        """Run a single daily cycle."""
        if self.orchestrator:
            return await self.orchestrator.daily_cycle()
        return {"success": False, "error": "Orchestrator not initialized"}
    
    async def run_continuous(self) -> None:
        """Run the system continuously."""
        self.logger.info("Starting continuous operation...")
        if self.orchestrator:
            await self.orchestrator.run_continuous_cycle()
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status."""
        from agents.base import AgentMessage
        
        if not self.orchestrator:
            return {"error": "Orchestrator not initialized"}
        
        status_message = AgentMessage(
            sender="main",
            recipient="orchestrator",
            message_type="get_status",
            payload={},
            timestamp=datetime.now()
        )
        
        response = await self.orchestrator.process(status_message)
        return response.data or {"error": response.error} if response else {"error": "No response"}
    
    async def shutdown(self) -> None:
        """Gracefully shutdown the system."""
        self.logger.info("Shutting down system...")
        if self.orchestrator:
            await self.orchestrator.stop_all_agents()
        self.logger.info("System shutdown complete.")


class StubAgent:
    """Stub agent for components not fully implemented in this demo."""
    
    def __init__(self, config: AgentConfig):
        self.name = config.name
        self.config = config
        self._running = False
        
    async def start(self):
        self._running = True
        
    async def stop(self):
        self._running = False
        
    async def send_message(self, message):
        pass
        
    async def process_messages(self):
        while self._running:
            await asyncio.sleep(1)
            
    def is_running(self):
        return self._running
        
    def get_status(self):
        return {"name": self.name, "running": self._running, "type": "stub"}


async def main():
    """Main application entry point."""
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Patient Surge Management System")
    
    # Create and initialize system
    system = PatientSurgeManagementSystem()
    
    try:
        await system.initialize()
        
        # Run a single cycle for demonstration
        logger.info("Running demonstration cycle...")
        result = await system.run_single_cycle()
        
        # Print results
        print("\n" + "="*80)
        print("PATIENT SURGE MANAGEMENT SYSTEM - CYCLE RESULTS")
        print("="*80)
        
        if result.get("success"):
            print(f"✅ Cycle completed successfully in {result.get('cycle_duration_seconds', 0):.2f} seconds")
            
            forecasts = result.get("forecasts", [])
            print(f"\n📊 Generated {len(forecasts)} forecasts across departments")
            
            classifications = result.get("surge_classifications", [])
            alert_count = sum(1 for c in classifications if c.get("level") == "alert")
            watch_count = sum(1 for c in classifications if c.get("level") == "watch")
            
            print(f"🚨 Surge Classifications: {alert_count} Alerts, {watch_count} Watches")
            
            actions = result.get("actions_taken", [])
            print(f"⚡ Actions recommended for {len(actions)} departments")
            
            # Show sample results
            if forecasts:
                print(f"\n📈 Sample Forecast (first):")
                sample = forecasts[0]
                print(f"   Department: {sample.get('department')}")
                print(f"   Forecast: {sample.get('point_forecast', 0):.1f} patients")
                print(f"   Range: {sample.get('lower_bound', 0):.1f} - {sample.get('upper_bound', 0):.1f}")
                
            if classifications:
                print(f"\n🔍 Sample Classification:")
                sample = classifications[0]
                print(f"   Department: {sample.get('department')}")
                print(f"   Level: {sample.get('level').upper()}")
                print(f"   Drivers: {', '.join(sample.get('drivers', []))}")
                
        else:
            print(f"❌ Cycle failed: {result.get('error')}")
        
        # Get system status
        status = await system.get_system_status()
        print(f"\n🔧 System Status: {status.get('active_agents', 0)}/{status.get('total_agents', 0)} agents active")
        
        print("\n" + "="*80)
        print("Demonstration complete. In production, this would run continuously.")
        
    except Exception as e:
        logger.error(f"System error: {str(e)}")
        raise
    finally:
        await system.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
