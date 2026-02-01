"""
Calisthenics Coach Pro - Test Runner
Comprehensive test runner for all test suites
"""

import pytest
import sys
import os
from pathlib import Path
import coverage
import time

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

class TestRunner:
    """Test runner for Calisthenics Coach Pro"""
    
    def __init__(self):
        self.test_dir = Path(__file__).parent
        self.coverage = coverage.Coverage()
        
    def run_unit_tests(self):
        """Run unit tests"""
        print("🧪 Running Unit Tests...")
        
        unit_test_files = [
            "test_profile_system.py",
            "test_nutrition_system.py", 
            "test_workout_system.py"
        ]
        
        results = {}
        
        for test_file in unit_test_files:
            print(f"  Running {test_file}...")
            
            result = pytest.main([
                str(self.test_dir / test_file),
                "-v",
                "--tb=short"
            ])
            
            results[test_file] = result
        
        return results
    
    def run_integration_tests(self):
        """Run integration tests"""
        print("🔗 Running Integration Tests...")
        
        result = pytest.main([
            str(self.test_dir / "test_integration_workflows.py"),
            "-v",
            "--tb=short"
        ])
        
        return {"integration_tests": result}
    
    def run_performance_tests(self):
        """Run performance and accessibility tests"""
        print("⚡ Running Performance & Accessibility Tests...")
        
        result = pytest.main([
            str(self.test_dir / "test_performance_accessibility.py"),
            "-v",
            "--tb=short"
        ])
        
        return {"performance_tests": result}
    
    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Running Complete Test Suite...")
        print("=" * 50)
        
        start_time = time.time()
        
        # Start coverage
        self.coverage.start()
        
        try:
            # Run all test suites
            unit_results = self.run_unit_tests()
            integration_results = self.run_integration_tests()
            performance_results = self.run_performance_tests()
            
            # Stop coverage
            self.coverage.stop()
            self.coverage.save()
            
            # Generate results summary
            all_results = {**unit_results, **integration_results, **performance_results}
            
            end_time = time.time()
            total_time = end_time - start_time
            
            self.print_summary(all_results, total_time)
            
            return all_results
            
        except Exception as e:
            print(f"❌ Test execution failed: {e}")
            return {"error": str(e)}
    
    def print_summary(self, results, total_time):
        """Print test results summary"""
        print("\n" + "=" * 50)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 50)
        
        passed = sum(1 for result in results.values() if result == 0)
        failed = sum(1 for result in results.values() if result != 0)
        total = len(results)
        
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Total: {total}")
        print(f"⏱️  Time: {total_time:.2f}s")
        
        if failed == 0:
            print("\n🎉 ALL TESTS PASSED!")
        else:
            print(f"\n⚠️  {failed} test suite(s) failed")
        
        # Print individual results
        print("\n📋 Individual Results:")
        for test_name, result in results.items():
            status = "✅ PASS" if result == 0 else "❌ FAIL"
            print(f"  {test_name}: {status}")
        
        print("=" * 50)
    
    def generate_coverage_report(self):
        """Generate coverage report"""
        print("📊 Generating Coverage Report...")
        
        try:
            self.coverage.html_report(directory="tests/coverage_html")
            print("✅ Coverage report generated in tests/coverage_html/")
            
            # Print coverage summary
            total_coverage = self.coverage.report()
            print(f"📈 Total Coverage: {total_coverage:.1f}%")
            
        except Exception as e:
            print(f"❌ Coverage report generation failed: {e}")


def main():
    """Main test runner entry point"""
    runner = TestRunner()
    
    if len(sys.argv) > 1:
        test_type = sys.argv[1]
        
        if test_type == "unit":
            runner.run_unit_tests()
        elif test_type == "integration":
            runner.run_integration_tests()
        elif test_type == "performance":
            runner.run_performance_tests()
        elif test_type == "coverage":
            runner.generate_coverage_report()
        else:
            print("Usage: python test_runner.py [unit|integration|performance|coverage]")
    else:
        # Run all tests
        runner.run_all_tests()
        runner.generate_coverage_report()


if __name__ == "__main__":
    main()