"""
Configuration management for the patient surge management system.
"""
import os
from typing import Dict, Any
import yaml
from pydantic import BaseModel


class SystemConfig(BaseModel):
    """System-wide configuration."""
    
    # System settings
    log_level: str = "INFO"
    cycle_interval_hours: int = 1
    max_forecast_horizon_hours: int = 168  # 7 days
    
    # Agent settings
    agent_timeout_seconds: int = 30
    agent_retry_attempts: int = 3
    
    # Surge detection thresholds
    watch_threshold_percentile: int = 75
    alert_threshold_percentile: int = 90
    confidence_threshold: float = 0.7
    
    # Resource optimization
    staffing_budget_limit: float = 5000.0  # Daily budget for additional staffing
    safety_stock_multiplier: float = 1.2
    
    # Advisory settings
    advisory_languages: list = ["en"]
    high_priority_cohorts: list = ["copd", "asthma", "immunocompromised"]
    
    # Data sources (placeholder for production)
    emr_api_url: str = "http://localhost:8080/emr"
    weather_api_key: str = "your_weather_api_key"
    events_api_url: str = "http://localhost:8080/events"


def load_config(config_path: str | None = None) -> SystemConfig:
    """Load configuration from file or environment."""
    
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)
        return SystemConfig(**config_data)
    
    # Load from environment variables if no file
    env_config = {}
    
    # Map environment variables to config fields
    env_mapping = {
        "LOG_LEVEL": "log_level",
        "CYCLE_INTERVAL_HOURS": "cycle_interval_hours",
        "WEATHER_API_KEY": "weather_api_key",
        "EMR_API_URL": "emr_api_url"
    }
    
    for env_var, config_field in env_mapping.items():
        if os.getenv(env_var):
            env_config[config_field] = os.getenv(env_var)
    
    return SystemConfig(**env_config)


# Default configuration instance
default_config = SystemConfig()
