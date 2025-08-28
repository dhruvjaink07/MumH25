"""
Data schemas and models for the patient surge management system.
"""
from typing import Dict, List, Optional, Union
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class SurgeLevel(str, Enum):
    """Surge alert levels."""
    NORMAL = "normal"
    WATCH = "watch"
    ALERT = "alert"


class Department(str, Enum):
    """Hospital departments."""
    ER = "emergency"
    ICU = "icu"
    PULMONOLOGY = "pulmonology"
    CARDIOLOGY = "cardiology"
    PEDIATRICS = "pediatrics"
    OPD = "outpatient"


class StaffRole(str, Enum):
    """Staff roles."""
    PHYSICIAN = "physician"
    NURSE = "nurse"
    TECHNICIAN = "technician"
    RESPIRATORY_THERAPIST = "respiratory_therapist"
    PHARMACIST = "pharmacist"


class PatientData(BaseModel):
    """Patient visit data."""
    timestamp: datetime
    department: Department
    acuity_level: int = Field(ge=1, le=5)  # 1=critical, 5=non-urgent
    chief_complaint: Optional[str] = None
    wait_time_minutes: Optional[int] = None
    lwbs: bool = False  # Left without being seen
    

class ExternalSignal(BaseModel):
    """External data signal."""
    timestamp: datetime
    signal_type: str
    value: float
    location: Optional[str] = None
    metadata: Optional[Dict] = None


class WeatherData(ExternalSignal):
    """Weather data."""
    temperature_c: float
    humidity_percent: float
    aqi: Optional[int] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None


class EventData(ExternalSignal):
    """Event/festival data."""
    event_name: str
    event_type: str
    expected_attendance: Optional[int] = None
    start_date: datetime
    end_date: datetime


class ForecastOutput(BaseModel):
    """Demand forecast output."""
    department: Department
    forecast_horizon_hours: int
    point_forecast: float
    lower_bound: float
    upper_bound: float
    confidence_level: float = 0.9
    attribution_scores: Dict[str, float] = {}


class SurgeClassification(BaseModel):
    """Surge classification result."""
    timestamp: datetime
    level: SurgeLevel
    department: Department
    confidence: float
    drivers: List[str]
    forecast_window_hours: int
    
    
class StaffingRecommendation(BaseModel):
    """Staffing recommendation."""
    department: Department
    shift_start: datetime
    role: StaffRole
    recommended_count: int
    current_count: int
    delta: int
    cost_impact: float
    justification: str


class SupplyRecommendation(BaseModel):
    """Supply recommendation."""
    sku: str
    item_name: str
    current_stock: int
    recommended_order: int
    safety_stock_level: int
    lead_time_days: int
    unit_cost: float
    total_cost: float
    urgency: str  # "low", "medium", "high"


class PatientAdvisory(BaseModel):
    """Patient advisory message."""
    advisory_id: str
    target_cohort: str  # "general", "copd", "asthma", "pediatric", etc.
    message_type: str  # "sms", "email", "app_notification", "ivr"
    title: str
    content: str
    action_items: List[str]
    send_time: datetime
    language: str = "en"
    

class PerformanceMetrics(BaseModel):
    """Performance metrics."""
    timestamp: datetime
    metric_type: str
    value: float
    target: Optional[float] = None
    department: Optional[Department] = None
