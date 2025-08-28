"""
Test script to verify the data pipeline is working properly.
"""
import asyncio
import sys
from agents.data_ingestion import DataIngestionAgent
from agents.signal_fusion import SignalFusionAgent
from agents.demand_forecast import DemandForecastAgent
from agents.base import AgentConfig, AgentMessage
from datetime import datetime
import json


async def test_complete_data_pipeline():
    """Test the complete data pipeline from ingestion to forecasting."""
    
    print("🔍 TESTING DATA PIPELINE")
    print("=" * 50)
    
    # Step 1: Test Data Ingestion
    print("\n1️⃣ Testing Data Ingestion...")
    data_config = AgentConfig(name='test_data', enabled=True)
    data_agent = DataIngestionAgent(data_config)
    await data_agent.initialize()
    
    data_message = AgentMessage(
        sender='test',
        recipient='data_ingestion', 
        message_type='collect_data',
        payload={},
        timestamp=datetime.now()
    )
    
    data_response = await data_agent.process(data_message)
    
    if data_response.success:
        raw_data = data_response.data
        print("✅ Data Ingestion: SUCCESS")
        print(f"   📊 Patient records: {len(raw_data.get('patient_data', []))}")
        print(f"   🌤️  Weather records: {len(raw_data.get('weather_data', []))}")
        print(f"   🎉 Event records: {len(raw_data.get('event_data', []))}")
        print(f"   🚗 Mobility records: {len(raw_data.get('mobility_data', []))}")
        print(f"   🧪 Lab records: {len(raw_data.get('lab_data', []))}")
        
        # Sample data quality check
        patient_data = raw_data.get('patient_data', [])
        if patient_data:
            sample = patient_data[0]
            required_fields = ['timestamp', 'department', 'acuity_level']
            missing_fields = [f for f in required_fields if f not in sample]
            if missing_fields:
                print(f"   ⚠️  Missing fields in patient data: {missing_fields}")
            else:
                print("   ✅ Patient data structure: VALID")
        
    else:
        print("❌ Data Ingestion: FAILED")
        print(f"   Error: {data_response.error}")
        return False
    
    # Step 2: Test Signal Fusion
    print("\n2️⃣ Testing Signal Fusion...")
    fusion_config = AgentConfig(name='test_fusion', enabled=True)
    fusion_agent = SignalFusionAgent(fusion_config)
    
    fusion_message = AgentMessage(
        sender='test',
        recipient='signal_fusion',
        message_type='transform_data',
        payload={'raw_data': raw_data},
        timestamp=datetime.now()
    )
    
    fusion_response = await fusion_agent.process(fusion_message)
    
    if fusion_response.success:
        features = fusion_response.data
        print("✅ Signal Fusion: SUCCESS")
        print(f"   🔄 Features processed: {features.get('feature_count', 0)}")
        print(f"   ⏰ Transform timestamp: {features.get('transformation_timestamp', 'Unknown')}")
    else:
        print("❌ Signal Fusion: FAILED")
        print(f"   Error: {fusion_response.error}")
        return False
    
    # Step 3: Test Demand Forecasting
    print("\n3️⃣ Testing Demand Forecasting...")
    forecast_config = AgentConfig(name='test_forecast', enabled=True)
    forecast_agent = DemandForecastAgent(forecast_config)
    await forecast_agent.initialize()
    
    forecast_message = AgentMessage(
        sender='test',
        recipient='demand_forecast',
        message_type='generate_forecasts',
        payload={
            'features': features,
            'horizons': [24, 72, 168]
        },
        timestamp=datetime.now()
    )
    
    forecast_response = await forecast_agent.process(forecast_message)
    
    if forecast_response.success:
        forecasts = forecast_response.data.get('forecasts', [])
        print("✅ Demand Forecasting: SUCCESS")
        print(f"   📈 Forecasts generated: {len(forecasts)}")
        
        if forecasts:
            # Show sample forecast
            sample_forecast = forecasts[0]
            print(f"   📋 Sample forecast:")
            print(f"      Department: {sample_forecast.get('department')}")
            print(f"      Horizon: {sample_forecast.get('forecast_horizon_hours')}h")
            print(f"      Prediction: {sample_forecast.get('point_forecast', 0):.1f} patients")
            print(f"      Confidence: {sample_forecast.get('confidence_level', 0):.0%}")
            
            # Check forecast quality
            valid_forecasts = [f for f in forecasts if f.get('point_forecast', 0) > 0]
            print(f"   ✅ Valid forecasts: {len(valid_forecasts)}/{len(forecasts)}")
            
    else:
        print("❌ Demand Forecasting: FAILED")
        print(f"   Error: {forecast_response.error}")
        return False
    
    # Step 4: Data Quality Summary
    print("\n📊 DATA PIPELINE SUMMARY")
    print("=" * 50)
    
    # Check data volumes
    total_data_points = (
        len(raw_data.get('patient_data', [])) +
        len(raw_data.get('weather_data', [])) +
        len(raw_data.get('event_data', [])) +
        len(raw_data.get('mobility_data', [])) +
        len(raw_data.get('lab_data', []))
    )
    
    print(f"📈 Total data points collected: {total_data_points}")
    print(f"🔄 Pipeline stages passed: 3/3")
    print(f"✅ Data pipeline status: HEALTHY")
    
    # Test data temporal coverage
    if patient_data:
        timestamps = [p.get('timestamp') for p in patient_data if p.get('timestamp')]
        if timestamps:
            print(f"⏰ Data time range: {len(set(timestamps))} unique timestamps")
    
    return True


async def main():
    """Main test function."""
    success = await test_complete_data_pipeline()
    
    if success:
        print("\n🎉 DATA PIPELINE TEST: PASSED")
        print("All components are working correctly!")
    else:
        print("\n💥 DATA PIPELINE TEST: FAILED")
        print("Issues detected in the pipeline.")


if __name__ == "__main__":
    asyncio.run(main())
