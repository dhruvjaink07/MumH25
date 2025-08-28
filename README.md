# 🏥 Patient Surge Management System

> AI-powered healthcare resource optimization system for predicting and managing patient surges in hospital environments.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/react-18.0+-blue.svg)](https://reactjs.org/)
[![Node.js 16+](https://img.shields.io/badge/node.js-16+-green.svg)](https://nodejs.org/)

## 🎯 Overview

The Patient Surge Management System is a comprehensive AI-driven solution designed to predict, monitor, and manage patient surges in healthcare facilities. Built for **MumbaiHacks25**, this system combines real-time data analytics, machine learning predictions, and clinical decision support to optimize hospital resource allocation.

### 🏆 **Key Capabilities**

- **🤖 AI-Powered Surge Prediction**: Forecasts patient volume increases up to 72 hours in advance
- **⚡ Real-time Clinical Decision Support**: Automated patient assessment and treatment recommendations
- **📊 Resource Optimization**: Dynamic staffing, bed management, and supply chain coordination
- **🎯 Multi-source Data Integration**: Weather, events, mobility, lab results, and EMR data
- **📱 Modern Healthcare UI**: React-based dashboard for healthcare professionals

## System Goals

1. **Forecast** near-term patient volume by department and acuity
2. **Convert** demand forecasts into actionable staffing rosters and supply purchase orders
3. **Trigger** targeted patient advisories and triage guidance before surges
4. **Learn** continuously from outcomes to improve future recommendations

## 🚀 Quick Start

### **Backend (Python System)**
```bash
# Install dependencies
pip install -r requirements.txt

# Run the AI agent system
python main.py
```
**Backend starts at**: http://localhost:8000

### **Frontend (React UI)**
```bash
# Navigate to frontend
cd frontend

# Install and start React app
npm install && npm start
```
**UI opens at**: http://localhost:3000

### **🎯 Access Points**
- **📊 Patient Dashboard**: http://localhost:3000/ (Emergency queue management)
- **🆕 Patient Intake**: http://localhost:3000/intake (New patient assessment)
- **📈 Surge Analytics**: http://localhost:3000/surge (Predictions & analytics)

## Architecture

The system consists of 10 specialized agents coordinated by an orchestrator:

```mermaid
graph TB
    O[OrchestratorAgent] --> DI[DataIngestionAgent]
    O --> SF[SignalFusionAgent]
    O --> DF[DemandForecastAgent]
    O --> SC[SurgeClassifierAgent]
    O --> RO[ResourceOptimizerAgent]
    O --> SUP[SupplyChainAgent]
    O --> ADV[AdvisoryAgent]
    O --> EVAL[EvaluationAgent]
    O --> GOV[GovernanceAgent]
    
    DI --> SF
    SF --> DF
    DF --> SC
    SC --> RO
    SC --> SUP
    SC --> ADV
    DF --> EVAL
    RO --> EVAL
    SUP --> EVAL
    ADV --> EVAL
    
    GOV --> RO
    GOV --> SUP
    GOV --> ADV
    
    subgraph "External Data"
        EXT1[EMR/HIS]
        EXT2[Weather/AQI]
        EXT3[Events Calendar]
        EXT4[Mobility Data]
        EXT5[Lab Systems]
    end
    
    EXT1 --> DI
    EXT2 --> DI
    EXT3 --> DI
    EXT4 --> DI
    EXT5 --> DI
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run synthetic backtest:**
   ```bash
   python run_backtest.py
   ```

3. **Start the system:**
   ```bash
   python main.py
   ```

## Project Structure

```
├── agents/                 # Core agent implementations
│   ├── base.py            # Base agent class
│   ├── orchestrator.py    # Main orchestrator
│   ├── data_ingestion.py  # Data collection agent
│   ├── signal_fusion.py   # Feature engineering agent
│   ├── demand_forecast.py # Forecasting agent
│   ├── surge_classifier.py # Surge detection agent
│   ├── resource_optimizer.py # Staffing optimization
│   ├── supply_chain.py    # Supply management agent
│   ├── advisory.py        # Patient advisory agent
│   ├── evaluation.py      # Performance monitoring
│   └── governance.py      # Privacy & compliance
├── models/                # ML models and schemas
│   ├── forecasting.py     # Ensemble forecasting models
│   ├── optimization.py    # Resource optimization models
│   └── schemas.py         # Data schemas
├── data/                  # Data management
│   ├── generators.py      # Synthetic data generation
│   ├── connectors.py      # External data connectors
│   └── processors.py      # Data preprocessing
├── utils/                 # Utilities
│   ├── config.py          # Configuration management
│   ├── messaging.py       # Inter-agent communication
│   └── monitoring.py      # KPI tracking
├── tests/                 # Test suite
├── main.py               # System entry point
├── run_backtest.py       # Backtesting script
└── requirements.txt      # Dependencies
```

## Key Features

- **Multi-source data ingestion** (EMR, weather, events, mobility)
- **Ensemble forecasting** with uncertainty quantification
- **Automated resource optimization** for staffing and supplies
- **Targeted patient advisories** with A/B testing
- **Continuous learning** from outcomes
- **Privacy-preserving** operations with audit trails

## KPIs & Monitoring

- **Forecast Accuracy:** MAPE, P50/P90 calibration, surge recall@P90
- **Operations:** Door-to-doc time, LWBS %, bed occupancy variance
- **Supply Chain:** Stockout rate, order fill time, wastage/expiry
- **Patient Advisory:** Engagement rate, redirection to telehealth
- **Clinical:** Return-to-ED within 72h for triaged-out cases

## Tech Stack

- **Data:** DuckDB, Pandas, Polars
- **ML:** XGBoost, LightGBM, PyTorch, StatsModels
- **Optimization:** OR-Tools (MIP/CP-SAT)
- **API:** FastAPI, Pydantic
- **Orchestration:** AsyncIO-based agent coordination
- **Monitoring:** Custom KPI tracking with alerts

## License

MIT License
