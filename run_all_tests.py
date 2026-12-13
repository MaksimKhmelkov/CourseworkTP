"""
Unified test runner for Music Generator project.
Runs all test modules to verify the complete pipeline.
"""

import sys

# Import test functions from our test modules
from test_exceptions import test_exceptions
from test_presets import test_presets
from test_instruments import test_instruments
from test_melody import test_melody
from test_renderer import test_renderer
from test_encoder import test_encoder
from test_main import test_validator


def run_all_tests():
    """Run all test suites and report results."""
    print("=" * 60)
    print("RUNNING ALL TESTS FOR MUSIC GENERATOR")
    print("=" * 60)
    
    # List of tests and their corresponding Lab connection
    tests = [
        ("Exceptions Hierarchy (Lab 5)", test_exceptions),
        ("Genre Presets (Lab 1)", test_presets),
        ("Audio Instruments", test_instruments),
        ("Melody Generation", test_melody),
        ("Audio Renderer (WAV)", test_renderer),
        ("MP3 Encoder", test_encoder),
        ("Input Validation (Lab 2)", test_validator)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        print(f"\nRunning: {name}")
        print("-" * 40)
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"FAILED: {e}")
            failed += 1
        print("-" * 40)
            
    print("\n" + "=" * 60)
    print(f"FINAL RESULTS: {passed} suites passed, {failed} suites failed.")
    print("=" * 60)
    
    if failed > 0:
        sys.exit(1)
    else:
        print("\nALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_all_tests()