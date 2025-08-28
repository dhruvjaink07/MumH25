"""
Advisory agent for generating patient communications and guidance.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import random

from agents.base import BaseAgent, AgentMessage, AgentResponse
from models.schemas import PatientAdvisory, SurgeLevel


class AdvisoryAgent(BaseAgent):
    """
    Agent responsible for generating targeted patient advisories,
    triage guidance, and public health communications.
    """
    
    def __init__(self, config):
        super().__init__(config)
        self.advisory_templates = {}
        self.cohort_definitions = {}
        
    async def initialize(self) -> None:
        """Initialize advisory templates and cohort definitions."""
        self.logger.info("Initializing advisory templates...")
        
        # Define patient cohorts
        self.cohort_definitions = {
            "general": {"description": "General population"},
            "copd": {"description": "Patients with COPD", "risk_factors": ["respiratory"]},
            "asthma": {"description": "Patients with asthma", "risk_factors": ["respiratory", "pollution"]},
            "cardiac": {"description": "Cardiac patients", "risk_factors": ["cardiovascular"]},
            "pediatric": {"description": "Children under 12", "risk_factors": ["respiratory", "infectious"]},
            "elderly": {"description": "Patients over 65", "risk_factors": ["respiratory", "cardiovascular"]},
            "immunocompromised": {"description": "Immunocompromised patients", "risk_factors": ["infectious"]}
        }
        
        # Advisory message templates
        self.advisory_templates = {
            "pollution_alert": {
                "title": "Air Quality Alert - Health Advisory",
                "general": "Poor air quality detected. Limit outdoor activities and use masks when outside.",
                "copd": "URGENT: Poor air quality alert. Stay indoors, use prescribed inhalers, seek immediate care if breathing worsens.",
                "asthma": "Air quality alert. Keep rescue inhalers accessible, avoid outdoor exercise, consider telehealth consultation.",
                "elderly": "Poor air quality may affect breathing. Stay indoors, use air purifiers if available.",
                "pediatric": "Keep children indoors due to poor air quality. Watch for coughing or breathing difficulties."
            },
            "festival_surge": {
                "title": "Festival Period - Healthcare Guidance",
                "general": "Expect longer wait times during festival period. Use telehealth for non-urgent needs.",
                "cardiac": "Festival crowds may increase stress. Monitor symptoms closely, have emergency contacts ready.",
                "pediatric": "Busy festival period. Schedule routine visits before/after festival dates."
            },
            "respiratory_surge": {
                "title": "Respiratory Illness Alert",
                "general": "Increased respiratory illness in the community. Practice good hygiene, consider mask wearing.",
                "copd": "Respiratory surge detected. Monitor symptoms closely, have action plan ready.",
                "asthma": "Higher respiratory illness rates. Avoid crowds, maintain medication routine.",
                "immunocompromised": "URGENT: Respiratory illness surge. Minimize exposure, contact healthcare provider for guidance."
            }
        }
        
    async def process(self, message: AgentMessage) -> AgentResponse:
        """Process advisory generation requests."""
        if message.message_type == "generate_advisories":
            classification = message.payload.get("classification", {})
            advisories = await self._generate_advisories(classification)
            return AgentResponse(success=True, data={"advisories": advisories})
        else:
            return AgentResponse(
                success=False,
                error=f"Unknown message type: {message.message_type}"
            )
    
    async def _generate_advisories(self, classification: Dict) -> List[Dict]:
        """Generate targeted advisories based on surge classification."""
        
        department = classification.get("department")
        level = classification.get("level")
        drivers = classification.get("drivers", [])
        confidence = classification.get("confidence", 0.5)
        
        self.logger.info(
            f"Generating advisories for {department} surge (level: {level}, drivers: {drivers})"
        )
        
        advisories = []
        
        # Only generate advisories for Watch/Alert levels
        if level not in [SurgeLevel.WATCH.value, SurgeLevel.ALERT.value]:
            return advisories
        
        # Determine advisory type based on drivers
        advisory_type = self._determine_advisory_type(drivers, department)
        
        # Generate advisories for relevant cohorts
        relevant_cohorts = self._identify_relevant_cohorts(advisory_type, department)
        
        for cohort in relevant_cohorts:
            advisory = self._create_advisory(
                advisory_type, cohort, level, classification, confidence
            )
            if advisory:
                advisories.append(advisory)
        
        # Generate internal staff advisory
        staff_advisory = self._create_staff_advisory(classification)
        if staff_advisory:
            advisories.append(staff_advisory)
        
        return advisories
    
    def _determine_advisory_type(self, drivers: List[str], department: str) -> str:
        """Determine the type of advisory to generate based on drivers."""
        
        # Map drivers to advisory types
        if any(d in ["air_quality", "pollution"] for d in drivers):
            return "pollution_alert"
        elif any(d in ["festival_event"] for d in drivers):
            return "festival_surge"
        elif any(d in ["epidemic", "respiratory"] for d in drivers) or department == "pulmonology":
            return "respiratory_surge"
        else:
            return "general_surge"
    
    def _identify_relevant_cohorts(self, advisory_type: str, department: str) -> List[str]:
        """Identify patient cohorts relevant to the advisory."""
        
        cohort_relevance = {
            "pollution_alert": ["general", "copd", "asthma", "elderly", "pediatric"],
            "festival_surge": ["general", "cardiac", "pediatric"],
            "respiratory_surge": ["general", "copd", "asthma", "immunocompromised", "elderly"],
            "general_surge": ["general"]
        }
        
        # Add department-specific cohorts
        dept_cohorts = {
            "pulmonology": ["copd", "asthma"],
            "cardiology": ["cardiac"],
            "pediatrics": ["pediatric"],
            "emergency": ["general"]
        }
        
        base_cohorts = cohort_relevance.get(advisory_type, ["general"])
        dept_specific = dept_cohorts.get(department, [])
        
        # Combine and deduplicate
        all_cohorts = list(set(base_cohorts + dept_specific))
        
        return all_cohorts
    
    def _create_advisory(
        self, 
        advisory_type: str, 
        cohort: str, 
        level: str, 
        classification: Dict,
        confidence: float
    ) -> Optional[Dict]:
        """Create a specific advisory message."""
        
        template = self.advisory_templates.get(advisory_type, {})
        if not template:
            return None
        
        # Get cohort-specific message, fallback to general
        message_content = template.get(cohort, template.get("general", ""))
        if not message_content:
            return None
        
        # Customize message based on urgency
        if level == SurgeLevel.ALERT.value:
            urgency_prefix = "URGENT ALERT: "
            priority = "high"
        else:
            urgency_prefix = ""
            priority = "medium"
        
        # Add specific guidance based on classification
        additional_guidance = self._generate_additional_guidance(classification, cohort)
        
        full_content = urgency_prefix + message_content
        if additional_guidance:
            full_content += f" {additional_guidance}"
        
        # Generate action items
        action_items = self._generate_action_items(advisory_type, cohort, level)
        
        advisory = {
            "advisory_id": f"{advisory_type}_{cohort}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "target_cohort": cohort,
            "message_type": self._select_message_channel(cohort, level),
            "title": template.get("title", "Health Advisory"),
            "content": full_content,
            "action_items": action_items,
            "send_time": self._calculate_send_time(level),
            "language": "en",
            "priority": priority,
            "expiry_time": (datetime.now() + timedelta(hours=48)).isoformat(),
            "metadata": {
                "advisory_type": advisory_type,
                "surge_level": level,
                "confidence": confidence,
                "department": classification.get("department"),
                "drivers": classification.get("drivers", [])
            }
        }
        
        return advisory
    
    def _generate_additional_guidance(self, classification: Dict, cohort: str) -> str:
        """Generate additional guidance based on specific classification details."""
        
        department = classification.get("department")
        forecast_window = classification.get("forecast_window_hours", 24)
        
        guidance_parts = []
        
        # Time-specific guidance
        if forecast_window <= 24:
            guidance_parts.append("Effect expected within 24 hours.")
        elif forecast_window <= 72:
            guidance_parts.append("Effect expected within 72 hours.")
        
        # Department-specific guidance
        dept_guidance = {
            "emergency": "Consider using urgent care for non-emergency needs.",
            "pulmonology": "Respiratory clinic appointments may be delayed.",
            "cardiology": "Cardiac monitoring services may experience delays.",
            "pediatrics": "Pediatric services may be busier than usual."
        }
        
        if department in dept_guidance:
            guidance_parts.append(dept_guidance[department])
        
        # Cohort-specific additions
        if cohort in ["copd", "asthma"] and "respiratory" in str(classification.get("drivers", [])):
            guidance_parts.append("Have your emergency action plan ready.")
        
        return " ".join(guidance_parts)
    
    def _generate_action_items(self, advisory_type: str, cohort: str, level: str) -> List[str]:
        """Generate specific action items for the advisory."""
        
        action_templates = {
            "pollution_alert": {
                "general": ["Check air quality index", "Limit outdoor activities", "Use masks when outside"],
                "copd": ["Stay indoors", "Use prescribed medications", "Have emergency contacts ready"],
                "asthma": ["Keep rescue inhaler accessible", "Avoid outdoor exercise", "Monitor symptoms"]
            },
            "festival_surge": {
                "general": ["Use telehealth for routine needs", "Expect longer wait times", "Plan ahead for urgent needs"],
                "cardiac": ["Monitor stress levels", "Have emergency contacts ready", "Take medications as prescribed"]
            },
            "respiratory_surge": {
                "general": ["Practice good hand hygiene", "Wear masks in crowded areas", "Stay home if feeling unwell"],
                "immunocompromised": ["Minimize public exposure", "Contact healthcare provider", "Have emergency plan ready"]
            }
        }
        
        base_actions = action_templates.get(advisory_type, {}).get(cohort, 
                      action_templates.get(advisory_type, {}).get("general", []))
        
        # Add urgency-specific actions
        if level == SurgeLevel.ALERT.value:
            base_actions.append("Seek immediate care if symptoms worsen")
        
        return base_actions
    
    def _select_message_channel(self, cohort: str, level: str) -> str:
        """Select appropriate communication channel."""
        
        # High-risk cohorts get SMS for urgent alerts
        high_risk_cohorts = ["copd", "asthma", "cardiac", "immunocompromised"]
        
        if level == SurgeLevel.ALERT.value and cohort in high_risk_cohorts:
            return "sms"
        elif cohort == "general":
            return "app_notification"
        else:
            return "email"
    
    def _calculate_send_time(self, level: str) -> str:
        """Calculate when to send the advisory."""
        
        if level == SurgeLevel.ALERT.value:
            # Send immediately for alerts
            send_time = datetime.now() + timedelta(minutes=5)
        else:
            # Send within 30 minutes for watch
            send_time = datetime.now() + timedelta(minutes=30)
        
        return send_time.isoformat()
    
    def _create_staff_advisory(self, classification: Dict) -> Dict:
        """Create internal staff advisory."""
        
        department = classification.get("department")
        level = classification.get("level")
        forecast_window = classification.get("forecast_window_hours", 24)
        drivers = classification.get("drivers", [])
        
        title = f"Surge Alert - {department.title()} Department"
        
        content = f"""
        INTERNAL STAFF ALERT
        
        Department: {department.title()}
        Alert Level: {level.upper()}
        Timeframe: Next {forecast_window} hours
        Primary Drivers: {', '.join(drivers)}
        
        Expected Impact:
        - Increased patient volume
        - Possible resource constraints
        - Extended wait times
        
        Recommended Actions:
        - Review staffing schedules
        - Check supply levels
        - Prepare triage protocols
        - Coordinate with other departments
        """
        
        return {
            "advisory_id": f"staff_{department}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "target_cohort": "hospital_staff",
            "message_type": "internal_notification",
            "title": title,
            "content": content.strip(),
            "action_items": [
                "Review staffing assignments",
                "Check equipment and supplies",
                "Activate surge protocols if needed",
                "Monitor patient flow closely"
            ],
            "send_time": datetime.now().isoformat(),
            "language": "en",
            "priority": "high" if level == SurgeLevel.ALERT.value else "medium",
            "metadata": {
                "advisory_type": "staff_internal",
                "department": department,
                "classification": classification
            }
        }
