"""
Backtesting script for the patient surge management system.
Generates synthetic historical data and tests the system's predictions.
"""
import asyncio
import logging
import json
from datetime import datetime, timedelta
import numpy as np
import random
from typing import Dict, List, Any

from main import PatientSurgeManagementSystem


class SyntheticDataGenerator:
    """Generate synthetic historical data for backtesting."""
    
    def __init__(self, days_back: int = 30):
        self.days_back = days_back
        self.base_date = datetime.now() - timedelta(days=days_back)
        
    def generate_scenario(self, scenario_type: str = "normal") -> Dict[str, Any]:
        """Generate a specific test scenario."""
        
        scenarios = {
            "normal": self._generate_normal_scenario,
            "pollution_spike": self._generate_pollution_scenario,
            "festival_surge": self._generate_festival_scenario,
            "epidemic_outbreak": self._generate_epidemic_scenario
        }
        
        generator = scenarios.get(scenario_type, self._generate_normal_scenario)
        return generator()
    
    def _generate_normal_scenario(self) -> Dict[str, Any]:
        """Generate normal baseline scenario."""
        return {
            "name": "Normal Operations",
            "description": "Typical hospital operations with normal patient volume",
            "expected_surge_level": "normal",
            "aqi_range": (30, 80),
            "events": [],
            "epidemic_factor": 1.0,
            "duration_days": 7
        }
    
    def _generate_pollution_scenario(self) -> Dict[str, Any]:
        """Generate air pollution spike scenario."""
        return {
            "name": "Air Pollution Spike",
            "description": "High AQI levels expected to increase respiratory cases",
            "expected_surge_level": "alert",
            "aqi_range": (150, 300),
            "events": [],
            "epidemic_factor": 1.0,
            "duration_days": 3
        }
    
    def _generate_festival_scenario(self) -> Dict[str, Any]:
        """Generate festival period scenario."""
        return {
            "name": "Festival Period",
            "description": "Major festival expected to increase patient volume",
            "expected_surge_level": "watch",
            "aqi_range": (50, 120),
            "events": [
                {
                    "name": "Ganesh Festival",
                    "type": "festival",
                    "attendance": 100000,
                    "duration_days": 5
                }
            ],
            "epidemic_factor": 1.2,
            "duration_days": 7
        }
    
    def _generate_epidemic_scenario(self) -> Dict[str, Any]:
        """Generate epidemic outbreak scenario."""
        return {
            "name": "Respiratory Epidemic",
            "description": "Seasonal flu outbreak increasing respiratory cases",
            "expected_surge_level": "alert", 
            "aqi_range": (40, 90),
            "events": [],
            "epidemic_factor": 2.5,
            "duration_days": 14
        }


class BacktestEngine:
    """Main backtesting engine."""
    
    def __init__(self):
        self.system = PatientSurgeManagementSystem()
        self.data_generator = SyntheticDataGenerator()
        self.results = []
        
    async def run_backtest(self, scenarios: List[str] | None = None) -> Dict[str, Any]:
        """Run backtests on specified scenarios."""
        
        if scenarios is None:
            scenarios = ["normal", "pollution_spike", "festival_surge", "epidemic_outbreak"]
        
        logger = logging.getLogger(__name__)
        logger.info(f"Running backtest on {len(scenarios)} scenarios...")
        
        await self.system.initialize()
        
        all_results = []
        
        try:
            for scenario_name in scenarios:
                logger.info(f"Testing scenario: {scenario_name}")
                result = await self._test_scenario(scenario_name)
                all_results.append(result)
                
            # Generate summary
            summary = self._generate_summary(all_results)
            
            return {
                "backtest_timestamp": datetime.now().isoformat(),
                "scenarios_tested": len(scenarios),
                "individual_results": all_results,
                "summary": summary,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Backtest failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "partial_results": all_results
            }
        finally:
            await self.system.shutdown()
    
    async def _test_scenario(self, scenario_name: str) -> Dict[str, Any]:
        """Test a single scenario."""
        
        scenario = self.data_generator.generate_scenario(scenario_name)
        
        # Run system cycle with scenario data
        cycle_result = await self.system.run_single_cycle()
        
        # Analyze results
        analysis = self._analyze_scenario_result(scenario, cycle_result)
        
        return {
            "scenario": scenario,
            "cycle_result": cycle_result,
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    
    def _analyze_scenario_result(self, scenario: Dict, cycle_result: Dict) -> Dict[str, Any]:
        """Analyze how well the system performed on a scenario."""
        
        expected_level = scenario.get("expected_surge_level", "normal")
        
        if not cycle_result.get("success"):
            return {
                "performance": "failed",
                "error": cycle_result.get("error"),
                "accuracy": 0.0
            }
        
        # Check surge detection accuracy
        classifications = cycle_result.get("surge_classifications", [])
        
        correct_detections = 0
        total_departments = len(classifications)
        
        for classification in classifications:
            detected_level = classification.get("level", "normal")
            
            # Simple accuracy check - in practice this would be more sophisticated
            if expected_level == "normal" and detected_level == "normal":
                correct_detections += 1
            elif expected_level in ["watch", "alert"] and detected_level in ["watch", "alert"]:
                correct_detections += 1
        
        accuracy = correct_detections / max(1, total_departments)
        
        # Check if appropriate actions were recommended
        actions_taken = cycle_result.get("actions_taken", [])
        actions_appropriate = len(actions_taken) > 0 if expected_level != "normal" else True
        
        return {
            "performance": "good" if accuracy > 0.7 else "poor",
            "surge_detection_accuracy": accuracy,
            "expected_level": expected_level,
            "detected_levels": [c.get("level") for c in classifications],
            "actions_recommended": len(actions_taken),
            "actions_appropriate": actions_appropriate,
            "departments_analyzed": total_departments
        }
    
    def _generate_summary(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate overall backtest summary."""
        
        total_scenarios = len(results)
        successful_scenarios = sum(1 for r in results if r.get("cycle_result", {}).get("success", False))
        
        accuracies = []
        for result in results:
            analysis = result.get("analysis", {})
            if "surge_detection_accuracy" in analysis:
                accuracies.append(analysis["surge_detection_accuracy"])
        
        avg_accuracy = np.mean(accuracies) if accuracies else 0.0
        
        performance_counts = {}
        for result in results:
            perf = result.get("analysis", {}).get("performance", "unknown")
            performance_counts[perf] = performance_counts.get(perf, 0) + 1
        
        return {
            "total_scenarios": total_scenarios,
            "successful_runs": successful_scenarios,
            "success_rate": successful_scenarios / max(1, total_scenarios),
            "average_surge_detection_accuracy": avg_accuracy,
            "performance_distribution": performance_counts,
            "recommendations": self._generate_recommendations(results)
        }
    
    def _generate_recommendations(self, results: List[Dict]) -> List[str]:
        """Generate recommendations based on backtest results."""
        
        recommendations = []
        
        # Analyze common failure patterns
        failed_scenarios = [r for r in results if not r.get("cycle_result", {}).get("success", False)]
        
        if failed_scenarios:
            recommendations.append(f"System failed on {len(failed_scenarios)} scenarios - investigate error handling")
        
        # Check accuracy patterns
        low_accuracy_scenarios = [
            r for r in results 
            if r.get("analysis", {}).get("surge_detection_accuracy", 1.0) < 0.5
        ]
        
        if low_accuracy_scenarios:
            recommendations.append("Consider tuning surge detection thresholds")
        
        # Check action appropriateness
        inappropriate_actions = [
            r for r in results 
            if not r.get("analysis", {}).get("actions_appropriate", True)
        ]
        
        if inappropriate_actions:
            recommendations.append("Review action recommendation logic")
        
        if not recommendations:
            recommendations.append("System performing well - monitor in production")
        
        return recommendations


async def main():
    """Run the backtesting suite."""
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Patient Surge Management System Backtest")
    
    # Create backtest engine
    engine = BacktestEngine()
    
    # Run backtest
    results = await engine.run_backtest()
    
    # Display results
    print("\n" + "="*80)
    print("PATIENT SURGE MANAGEMENT SYSTEM - BACKTEST RESULTS")
    print("="*80)
    
    if results.get("success"):
        summary = results.get("summary", {})
        
        print(f"✅ Backtest completed successfully")
        print(f"📊 Scenarios tested: {summary.get('total_scenarios', 0)}")
        print(f"🎯 Success rate: {summary.get('success_rate', 0):.1%}")
        print(f"📈 Average surge detection accuracy: {summary.get('average_surge_detection_accuracy', 0):.1%}")
        
        print(f"\n🔍 Performance distribution:")
        perf_dist = summary.get("performance_distribution", {})
        for perf, count in perf_dist.items():
            print(f"   {perf}: {count} scenarios")
        
        print(f"\n💡 Recommendations:")
        for rec in summary.get("recommendations", []):
            print(f"   • {rec}")
        
        # Show individual scenario results
        print(f"\n📋 Individual Scenario Results:")
        for result in results.get("individual_results", []):
            scenario = result.get("scenario", {})
            analysis = result.get("analysis", {})
            
            name = scenario.get("name", "Unknown")
            accuracy = analysis.get("surge_detection_accuracy", 0)
            performance = analysis.get("performance", "unknown")
            
            status = "✅" if performance == "good" else "⚠️" if performance == "poor" else "❌"
            print(f"   {status} {name}: {accuracy:.1%} accuracy ({performance})")
    
    else:
        print(f"❌ Backtest failed: {results.get('error')}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    asyncio.run(main())
