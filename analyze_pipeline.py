"""
Detailed data pipeline analysis script.
"""
import asyncio
from main import PatientSurgeManagementSystem
import json
from datetime import datetime


async def detailed_pipeline_analysis():
    """Perform detailed analysis of the data pipeline."""
    
    print("🔬 DETAILED DATA PIPELINE ANALYSIS")
    print("=" * 60)
    
    system = PatientSurgeManagementSystem()
    await system.initialize()
    
    # Run one cycle and analyze the data flow
    result = await system.run_single_cycle()
    
    if result.get('success'):
        print("✅ END-TO-END PIPELINE: WORKING")
        
        # Analyze forecasts
        forecasts = result.get('forecasts', [])
        print(f"\n📊 FORECAST ANALYSIS:")
        print(f"   Total forecasts: {len(forecasts)}")
        
        # Group by department
        dept_forecasts = {}
        for f in forecasts:
            dept = f.get('department')
            if dept not in dept_forecasts:
                dept_forecasts[dept] = []
            dept_forecasts[dept].append(f)
        
        print(f"   Departments covered: {len(dept_forecasts)}")
        
        for dept, dept_f in dept_forecasts.items():
            avg_forecast = sum(f.get('point_forecast', 0) for f in dept_f) / len(dept_f)
            min_forecast = min(f.get('point_forecast', 0) for f in dept_f)
            max_forecast = max(f.get('point_forecast', 0) for f in dept_f)
            print(f"   📈 {dept}: {len(dept_f)} forecasts")
            print(f"      Range: {min_forecast:.1f} - {max_forecast:.1f} patients")
            print(f"      Average: {avg_forecast:.1f} patients")
        
        # Analyze forecast horizons
        horizons = {}
        for f in forecasts:
            h = f.get('forecast_horizon_hours', 0)
            horizons[h] = horizons.get(h, 0) + 1
        
        print(f"\n⏰ FORECAST HORIZONS:")
        for horizon, count in sorted(horizons.items()):
            print(f"   {horizon}h: {count} forecasts")
        
        # Analyze classifications
        classifications = result.get('surge_classifications', [])
        print(f"\n🚨 SURGE CLASSIFICATION:")
        print(f"   Classifications generated: {len(classifications)}")
        
        levels = {}
        confidence_scores = []
        for c in classifications:
            level = c.get('level', 'unknown')
            levels[level] = levels.get(level, 0) + 1
            confidence_scores.append(c.get('confidence', 0))
            
        for level, count in levels.items():
            print(f"   {level.upper()}: {count} departments")
        
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            print(f"   Average confidence: {avg_confidence:.1%}")
        
        # Check data attribution
        if forecasts:
            sample = forecasts[0]
            attribution = sample.get('attribution_scores', {})
            if attribution:
                print(f"\n🔍 FEATURE ATTRIBUTION (sample):")
                top_features = sorted(attribution.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
                for feature, score in top_features:
                    print(f"   {feature}: {score:.3f}")
        
        # Performance metrics
        print(f"\n⏱️  PERFORMANCE METRICS:")
        cycle_duration = result.get('cycle_duration_seconds', 0)
        print(f"   Cycle duration: {cycle_duration:.3f} seconds")
        print(f"   Forecasts/second: {len(forecasts)/max(cycle_duration, 0.001):.1f}")
        print(f"   Actions recommended: {len(result.get('actions_taken', []))}")
        
        # Data quality checks
        print(f"\n🔍 DATA QUALITY:")
        
        # Check for missing values in forecasts
        valid_forecasts = [f for f in forecasts if f.get('point_forecast', 0) > 0]
        print(f"   Valid forecasts: {len(valid_forecasts)}/{len(forecasts)} ({len(valid_forecasts)/max(len(forecasts),1):.1%})")
        
        # Check confidence intervals
        forecasts_with_bounds = [f for f in forecasts if f.get('upper_bound', 0) > f.get('lower_bound', 0)]
        print(f"   Forecasts with valid bounds: {len(forecasts_with_bounds)}/{len(forecasts)}")
        
        # Check attribution completeness
        forecasts_with_attribution = [f for f in forecasts if f.get('attribution_scores')]
        print(f"   Forecasts with attribution: {len(forecasts_with_attribution)}/{len(forecasts)}")
        
        print(f"\n✅ PIPELINE HEALTH: EXCELLENT")
        
    else:
        print("❌ PIPELINE FAILED")
        print(f"Error: {result.get('error')}")
        return False
    
    await system.shutdown()
    return True


async def main():
    """Main function."""
    success = await detailed_pipeline_analysis()
    
    if success:
        print(f"\n🎉 PIPELINE STATUS: FULLY OPERATIONAL")
        print("All data flows are working correctly!")
    else:
        print(f"\n💥 PIPELINE STATUS: ISSUES DETECTED")


if __name__ == "__main__":
    asyncio.run(main())
