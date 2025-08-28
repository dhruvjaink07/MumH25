"""
Test suite for the patient surge management system.
"""
import pytest
import asyncio
from datetime import datetime
from agents.base import AgentConfig, AgentMessage, AgentResponse
from agents.data_ingestion import DataIngestionAgent
from agents.demand_forecast import DemandForecastAgent
from agents.surge_classifier import SurgeClassifierAgent


class TestDataIngestionAgent:
    """Test the data ingestion agent."""
    
    @pytest.mark.asyncio
    async def test_data_collection(self):
        """Test basic data collection functionality."""
        config = AgentConfig(name="test_data_ingestion")
        agent = DataIngestionAgent(config)
        
        await agent.initialize()
        
        message = AgentMessage(
            sender="test",
            recipient="data_ingestion",
            message_type="collect_data",
            payload={},
            timestamp=datetime.now()
        )
        
        response = await agent.process(message)
        
        assert response.success
        assert "patient_data" in response.data
        assert "weather_data" in response.data
        assert isinstance(response.data["patient_data"], list)


class TestDemandForecastAgent:
    """Test the demand forecasting agent."""
    
    @pytest.mark.asyncio
    async def test_forecast_generation(self):
        """Test forecast generation."""
        config = AgentConfig(name="test_forecast")
        agent = DemandForecastAgent(config)
        
        await agent.initialize()
        
        # Mock features data
        features = {
            "patient_data": [{"department": "emergency", "timestamp": datetime.now().isoformat()}],
            "weather_data": [{"aqi": 50, "temperature_c": 25}],
            "event_data": [],
            "mobility_data": [{"value": 50}],
            "lab_data": [{"positivity_rate": 0.1}]
        }
        
        message = AgentMessage(
            sender="test",
            recipient="demand_forecast", 
            message_type="generate_forecasts",
            payload={"features": features, "horizons": [24, 72]},
            timestamp=datetime.now()
        )
        
        response = await agent.process(message)
        
        assert response.success
        assert "forecasts" in response.data
        forecasts = response.data["forecasts"]
        assert len(forecasts) > 0
        
        # Check forecast structure
        forecast = forecasts[0]
        assert "department" in forecast
        assert "point_forecast" in forecast
        assert "lower_bound" in forecast
        assert "upper_bound" in forecast


class TestSurgeClassifierAgent:
    """Test the surge classification agent."""
    
    @pytest.mark.asyncio
    async def test_surge_classification(self):
        """Test surge level classification."""
        config = AgentConfig(name="test_classifier")
        agent = SurgeClassifierAgent(config)
        
        await agent.initialize()
        
        # Mock forecast data
        forecasts = [
            {
                "department": "emergency",
                "forecast_horizon_hours": 24,
                "point_forecast": 20.0,
                "lower_bound": 15.0,
                "upper_bound": 25.0,
                "attribution_scores": {"aqi": 0.3, "hour_of_day": 0.2}
            }
        ]
        
        message = AgentMessage(
            sender="test",
            recipient="surge_classifier",
            message_type="classify_surge", 
            payload={"forecasts": forecasts},
            timestamp=datetime.now()
        )
        
        response = await agent.process(message)
        
        assert response.success
        assert "classifications" in response.data
        classifications = response.data["classifications"]
        assert len(classifications) > 0
        
        # Check classification structure
        classification = classifications[0]
        assert "level" in classification
        assert "department" in classification
        assert "confidence" in classification
        assert classification["level"] in ["normal", "watch", "alert"]


@pytest.mark.asyncio
async def test_agent_message_flow():
    """Test message flow between agents."""
    
    # Create agents
    data_config = AgentConfig(name="data_agent")
    forecast_config = AgentConfig(name="forecast_agent")
    
    data_agent = DataIngestionAgent(data_config)
    forecast_agent = DemandForecastAgent(forecast_config)
    
    await data_agent.initialize()
    await forecast_agent.initialize()
    
    # Test data collection
    data_message = AgentMessage(
        sender="test",
        recipient="data_agent",
        message_type="collect_data",
        payload={},
        timestamp=datetime.now()
    )
    
    data_response = await data_agent.process(data_message)
    assert data_response.success
    
    # Use data for forecasting
    forecast_message = AgentMessage(
        sender="test",
        recipient="forecast_agent",
        message_type="generate_forecasts",
        payload={
            "features": data_response.data,
            "horizons": [24]
        },
        timestamp=datetime.now()
    )
    
    forecast_response = await forecast_agent.process(forecast_message)
    assert forecast_response.success
    assert len(forecast_response.data["forecasts"]) > 0


if __name__ == "__main__":
    pytest.main([__file__])
