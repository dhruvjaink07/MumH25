# 📊 **Data Sources Overview: Where The Data Lives**

## **Current Data Status: 100% SYNTHETIC** 🎯

The system currently uses **NO REAL DATA FILES** - everything is generated in real-time using synthetic data generators.

---

## **📍 Data Generation Locations**

### **1. Primary Data Generator: `agents/data_ingestion.py`**

**Location**: `e:\Hackathons\MumbaiHacks25\Round1\agents\data_ingestion.py`

**What It Generates**:
```python
# 🏥 Patient Data (Lines 75-106)
- 24 hours of patient visits
- 6 departments (ER, ICU, Pulmonology, Cardiology, Pediatrics, OPD)
- 1,500+ patient records per cycle
- Realistic volumes: ER=15/hour, ICU=2/hour, OPD=25/hour
- Acuity levels, wait times, chief complaints

# 🌤️ Weather Data (Lines 109-134)  
- 24 hours of weather readings
- Temperature (Mumbai climate simulation)
- Humidity, AQI, PM2.5, PM10
- Sinusoidal temperature patterns + noise

# 🎪 Event Data (Lines 137-163)
- 7-day event calendar
- Festivals, concerts, sports events
- Random 20% chance per day
- Expected attendance numbers

# 🚗 Mobility Data (Lines 166-191)
- 24 hours of traffic/mobility
- Peak hour patterns (7-9 AM, 5-7 PM)
- Public transport usage simulation

# 🧪 Lab Data (Lines 204-232)
- Infectious disease test results
- 5 test types (respiratory, flu, COVID, etc.)
- Positivity rates 5-25%
- Volume simulation
```

### **2. Backtest Data Generator: `run_backtest.py`**

**Location**: `e:\Hackathons\MumbaiHacks25\Round1\run_backtest.py`

**What It Generates**:
```python
# 📈 Historical Data (Lines 16-95)
class SyntheticDataGenerator:
    - 30 days of historical patient data
    - Seasonal patterns (weekday vs weekend)
    - Holiday effects
    - Weather correlations
    - Event impact simulation
```

---

## **🔍 Where Data is Generated (Code Locations)**

### **Real-Time Data Collection**
```python
# File: agents/data_ingestion.py
async def _collect_all_data(self) -> Dict[str, Any]:
    tasks = [
        self._collect_patient_data(),     # Line 48: Patient visits
        self._collect_weather_data(),     # Line 109: Weather/AQI  
        self._collect_event_data(),       # Line 137: Events/festivals
        self._collect_mobility_data(),    # Line 166: Traffic/mobility
        self._collect_lab_data()          # Line 204: Lab results
    ]
    
    results = await asyncio.gather(*tasks)
    return {
        "patient_data": results[0],       # ~1,500 records
        "weather_data": results[1],       # 24 records  
        "event_data": results[2],         # 0-7 records
        "mobility_data": results[3],      # 24 records
        "lab_data": results[4],           # 120 records
    }
```

### **Data Volume Per Cycle**
| Data Type | Records Generated | Time Period |
|-----------|------------------|-------------|
| **Patient Data** | ~1,500 records | Last 24 hours |
| **Weather Data** | 24 records | Last 24 hours |
| **Event Data** | 0-7 records | Next 7 days |
| **Mobility Data** | 24 records | Last 24 hours |
| **Lab Data** | 120 records | Last 24 hours |
| **TOTAL** | **~1,668 records** | **Per cycle** |

---

## **📊 Data Characteristics**

### **Realistic Patterns**
✅ **Temporal**: Hour-of-day patterns (rush hours, night lows)  
✅ **Seasonal**: Temperature follows sinusoidal daily cycle  
✅ **Department-Specific**: Different volumes per medical department  
✅ **Stochastic**: Random noise added for realism  
✅ **Correlated**: Weather affects patient volumes  

### **Mumbai-Specific Elements**
🏙️ **Location**: All data tagged with "Mumbai"  
🏙️ **Climate**: 25°C base temperature with daily variation  
🏙️ **Events**: Local festivals (Ganesh, Diwali) included  
🏙️ **AQI**: Moderate pollution levels (80 ± 30)  

---

## **🚫 What's NOT Included (Real Data)**

### **No External Data Files**
❌ No CSV files  
❌ No JSON data files  
❌ No database connections  
❌ No API calls to real services  
❌ No Excel spreadsheets  
❌ No historical datasets  

### **No Real Integrations**
❌ No EMR/HIS connections  
❌ No weather API calls  
❌ No event calendar APIs  
❌ No traffic/mobility APIs  
❌ No lab system integrations  

---

## **🔄 Data Flow Architecture**

```
[Data Ingestion Agent] 
         ↓
[Generates 5 Data Types]
         ↓
[Signal Fusion Agent] ← Combines & validates data
         ↓  
[Demand Forecast Agent] ← Uses for ML predictions
         ↓
[Other Agents] ← Process forecasts & classifications
```

---

## **💾 Where Data is Stored**

### **Runtime Only**
- **Location**: In-memory Python dictionaries
- **Persistence**: None - regenerated each cycle
- **Format**: Pydantic models → JSON-serializable dicts

### **Example Data Structure**
```python
{
    "patient_data": [
        {
            "timestamp": "2025-08-28T10:30:00",
            "department": "ER", 
            "acuity_level": 3,
            "chief_complaint": "chest_pain",
            "wait_time_minutes": 45
        },
        # ... 1,500 more records
    ],
    "weather_data": [...],
    "event_data": [...],
    "mobility_data": [...],
    "lab_data": [...]
}
```

---

## **🚀 For Production: Real Data Sources**

To connect to real data, you would replace the synthetic generators with:

### **Real EMR Integration**
```python
# Replace synthetic generation with:
async def _collect_patient_data(self):
    return await emr_client.get_recent_visits(hours=24)
```

### **Real Weather API**
```python  
# Replace synthetic generation with:
async def _collect_weather_data(self):
    return await weather_api.get_current_conditions("Mumbai")
```

### **Real Event Calendar**
```python
# Replace synthetic generation with:
async def _collect_event_data(self):
    return await calendar_api.get_upcoming_events(days=7)
```

---

## **🎯 Summary: Data is Code-Generated**

**The "data" you've been seeing is:**
- ✅ **Generated in real-time** by Python functions
- ✅ **Realistic patterns** with proper statistics
- ✅ **Mumbai-specific** characteristics  
- ✅ **Consistent volumes** (1,668 records per cycle)
- ✅ **Properly structured** using Pydantic schemas

**Perfect for demonstration - no external dependencies required!** 🚀
