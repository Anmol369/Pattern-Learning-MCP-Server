#!/usr/bin/env python3
"""
Test script to verify Pattern Learning MCP Server setup
"""

import sys
import os

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    try:
        os.system('chcp 65001 > nul')
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    try:
        from pattern_db import PatternDatabase
        from security_patterns import detect_vulnerabilities, get_security_recommendations, SECURITY_PATTERNS
        print("✅ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_database():
    """Test database creation and operations"""
    print("\nTesting database operations...")
    try:
        from pattern_db import PatternDatabase

        # Create database
        db = PatternDatabase("test_patterns.db")

        # Store a pattern
        pattern_id = db.store_pattern(
            category="security",
            vulnerability_type="timing_attack",
            description="Test pattern",
            fix_code="secrets.compare_digest(a, b)",
            context={"test": True}
        )
        print(f"✅ Pattern stored with ID: {pattern_id}")

        # Retrieve patterns
        patterns = db.get_patterns(category="security")
        print(f"✅ Retrieved {len(patterns)} patterns")

        # Get stats
        stats = db.get_stats()
        print(f"✅ Database stats: {stats}")

        # Clean up
        os.remove("test_patterns.db")
        print("✅ Database test passed")
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_security_patterns():
    """Test security pattern detection"""
    print("\nTesting security pattern detection...")
    try:
        from security_patterns import detect_vulnerabilities, get_security_recommendations

        # Test vulnerable code
        vulnerable_code = """
if password == stored_password:
    return True
"""
        vulns = detect_vulnerabilities(vulnerable_code)
        print(f"✅ Detected {len(vulns)} vulnerabilities")

        # Test recommendations
        context = {"task_type": "authentication", "language": "python"}
        recommendations = get_security_recommendations(context)
        print(f"✅ Got {len(recommendations)} recommendations")

        print("✅ Security pattern test passed")
        return True
    except Exception as e:
        print(f"❌ Security pattern error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Pattern Learning MCP Server - Setup Test")
    print("=" * 60)

    results = []

    results.append(test_imports())
    results.append(test_database())
    results.append(test_security_patterns())

    print("\n" + "=" * 60)
    if all(results):
        print("✅ ALL TESTS PASSED! Setup is working correctly.")
        print("\nYou can now run the demo:")
        print("  python demo_script.py")
        print("\nOr start the MCP server:")
        print("  python mcp_server.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)
    print("=" * 60)

if __name__ == "__main__":
    main()
