"""
Data ingestion agent for collecting data from multiple sources.
"""
from typing import Dict, List, Any
import asyncio
from datetime import datetime, timedelta
import random
import numpy as np

from agents.base import BaseAgent, AgentMessage, AgentResponse
from models.schemas import PatientData, WeatherData, EventData, Department


class DataIngestionAgent(BaseAgent):
    """
    Agent responsible for ingesting data from multiple sources:
    - EMR/HIS systems
    - Weather and air quality APIs
    - Event calendars
    - Mobility data
    - Lab systems
    """
    
    async def initialize(self) -> None:
        """Initialize data connections."""
        self.logger.info("Initializing data connections...")
        # In production, initialize actual API connections here
        self.data_sources = {
            "emr": {"status": "connected"},
            "weather": {"status": "connected"}, 
            "events": {"status": "connected"},
            "mobility": {"status": "connected"},
            "lab": {"status": "connected"}
        }
        
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process data ingestion requests."""
        if message.message_type == "collect_data":
            data = await self._collect_all_data()
            return AgentResponse(success=True, data=data)
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _collect_all_data(self) -> Dict[str, Any]:
        """Collect data from all sources."""
        self.logger.info("Collecting data from all sources...")
        
        # Collect in parallel for efficiency
        tasks = [
            self._collect_patient_data(),
            self._collect_weather_data(),
            self._collect_event_data(),
            self._collect_mobility_data(),
            self._collect_lab_data()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            "patient_data": results[0] if not isinstance(results[0], Exception) else [],
            "weather_data": results[1] if not isinstance(results[1], Exception) else [],
            "event_data": results[2] if not isinstance(results[2], Exception) else [],
            "mobility_data": results[3] if not isinstance(results[3], Exception) else [],
            "lab_data": results[4] if not isinstance(results[4], Exception) else [],
            "collection_timestamp": datetime.now().isoformat()
        }
    
    async def _collect_patient_data(self) -> List[Dict]:
        """Collect patient visit data from EMR/HIS."""
        self.logger.debug("Collecting patient data...")
        
        # Simulate collecting last 24 hours of patient data
        data = []
        base_time = datetime.now() - timedelta(hours=24)
        
        for hour in range(24):
            timestamp = base_time + timedelta(hours=hour)
            
            # Simulate different departments with varying volumes
            for dept in Department:
                # Base volumes with some randomness
                base_volumes = {
                    Department.ER: 15,
                    Department.ICU: 2,
                    Department.PULMONOLOGY: 8,
                    Department.CARDIOLOGY: 6,
                    Department.PEDIATRICS: 10,
                    Department.OPD: 25
                }
                
                volume = max(0, int(np.random.poisson(base_volumes[dept])))
                
                for _ in range(volume):
                    data.append({
                        "timestamp": timestamp.isoformat(),
                        "department": dept.value,
                        "acuity_level": random.randint(1, 5),
                        "chief_complaint": self._generate_chief_complaint(dept),
                        "wait_time_minutes": random.randint(10, 180),
                        "lwbs": random.random() < 0.05  # 5% LWBS rate
                    })
        
        return data
    
    async def _collect_weather_data(self) -> List[Dict]:
        """Collect weather and air quality data."""
        self.logger.debug("Collecting weather data...")
        
        data = []
        base_time = datetime.now() - timedelta(hours=24)
        
        for hour in range(24):
            timestamp = base_time + timedelta(hours=hour)
            
            # Simulate weather data with some correlation to patient volumes
            temp = 25 + 10 * np.sin(hour * np.pi / 12) + random.gauss(0, 3)
            humidity = 60 + random.gauss(0, 15)
            aqi = max(0, int(random.gauss(80, 30)))  # Moderate AQI with spikes
            
            data.append({
                "timestamp": timestamp.isoformat(),
                "signal_type": "weather",
                "temperature_c": temp,
                "humidity_percent": max(0, min(100, humidity)),
                "aqi": aqi,
                "pm25": aqi * 0.6 + random.gauss(0, 5),
                "pm10": aqi * 0.8 + random.gauss(0, 8),
                "location": "Mumbai"
            })
        
        return data
    
    async def _collect_event_data(self) -> List[Dict]:
        """Collect event and festival data."""
        self.logger.debug("Collecting event data...")
        
        # Simulate upcoming events
        events = []
        now = datetime.now()
        
        # Check for events in next 7 days
        for day in range(7):
            date = now + timedelta(days=day)
            
            # Random chance of events
            if random.random() < 0.2:  # 20% chance per day
                events.append({
                    "timestamp": date.isoformat(),
                    "signal_type": "event",
                    "event_name": random.choice([
                        "Ganesh Festival", "Diwali Celebration", "Cricket Match", 
                        "Concert", "Religious Gathering"
                    ]),
                    "event_type": random.choice(["festival", "sports", "cultural", "religious"]),
                    "expected_attendance": random.randint(1000, 50000),
                    "start_date": date.isoformat(),
                    "end_date": (date + timedelta(days=random.randint(1, 3))).isoformat()
                })
        
        return events
    
    async def _collect_mobility_data(self) -> List[Dict]:
        """Collect mobility and traffic data."""
        self.logger.debug("Collecting mobility data...")
        
        data = []
        base_time = datetime.now() - timedelta(hours=24)
        
        for hour in range(24):
            timestamp = base_time + timedelta(hours=hour)
            
            # Simulate mobility patterns
            base_mobility = 50  # Baseline mobility index
            hour_of_day = hour % 24
            
            # Peak hours have higher mobility
            if 7 <= hour_of_day <= 9 or 17 <= hour_of_day <= 19:
                mobility_factor = 1.5
            elif 22 <= hour_of_day or hour_of_day <= 5:
                mobility_factor = 0.3
            else:
                mobility_factor = 1.0
                
            mobility = base_mobility * mobility_factor + random.gauss(0, 10)
            
            data.append({
                "timestamp": timestamp.isoformat(),
                "signal_type": "mobility",
                "value": max(0, mobility),
                "location": "Mumbai",
                "metadata": {
                    "traffic_density": random.uniform(0.3, 1.0),
                    "public_transport_usage": random.uniform(0.4, 0.9)
                }
            })
        
        return data
    
    async def _collect_lab_data(self) -> List[Dict]:
        """Collect laboratory test results data."""
        self.logger.debug("Collecting lab data...")
        
        data = []
        base_time = datetime.now() - timedelta(hours=24)
        
        # Simulate lab results for infectious disease monitoring
        test_types = [
            "respiratory_panel", "flu_pcr", "covid_pcr", 
            "strep_throat", "pneumonia_markers"
        ]
        
        for hour in range(24):
            timestamp = base_time + timedelta(hours=hour)
            
            for test_type in test_types:
                # Simulate test volumes and positivity rates
                volume = random.randint(5, 30)
                positive_rate = random.uniform(0.05, 0.25)  # 5-25% positivity
                
                positives = int(volume * positive_rate)
                
                data.append({
                    "timestamp": timestamp.isoformat(),
                    "signal_type": "lab_result",
                    "test_type": test_type,
                    "total_tests": volume,
                    "positive_tests": positives,
                    "positivity_rate": positive_rate,
                    "location": "Mumbai"
                })
        
        return data
    
    def _generate_chief_complaint(self, department: Department) -> str:
        """Generate realistic chief complaints by department."""
        complaints = {
            Department.ER: [
                "chest_pain", "shortness_of_breath", "abdominal_pain", 
                "trauma", "fever", "allergic_reaction"
            ],
            Department.PULMONOLOGY: [
                "chronic_cough", "breathing_difficulty", "asthma_exacerbation",
                "copd_flare", "pneumonia_symptoms"
            ],
            Department.CARDIOLOGY: [
                "chest_pain", "palpitations", "hypertension", 
                "heart_failure_symptoms", "arrhythmia"
            ],
            Department.PEDIATRICS: [
                "fever", "respiratory_infection", "gastroenteritis",
                "vaccination", "growth_concerns"
            ],
            Department.ICU: [
                "respiratory_failure", "sepsis", "cardiac_arrest",
                "multi_organ_failure", "post_operative"
            ],
            Department.OPD: [
                "routine_checkup", "medication_refill", "follow_up",
                "screening", "consultation"
            ]
        }
        
        return random.choice(complaints.get(department, ["general_complaint"]))
