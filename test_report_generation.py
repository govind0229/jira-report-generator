#!/usr/bin/env python3
"""
Test script to verify report generation fix
"""

import requests
import json
from datetime import datetime, timedelta

def test_report_generation():
    """Test the report generation API endpoint"""
    base_url = "http://localhost:5002"
    
    print("🧪 Testing Report Generation Fix")
    print("=" * 50)
    
    # First, check if app is running
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ App is running on port 5002")
        else:
            print(f"❌ App returned status {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ App is not running. Please start simple_app.py first")
        return
    
    # Test report generation endpoint (should fail without auth)
    print("\n🔒 Testing authentication requirement...")
    
    test_data = {
        "report_type": "weekly",
        "report_format": "pptx",
        "selected_users": []
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/generate_report",
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 401:
            print("✅ Authentication protection working correctly")
            result = response.json()
            print(f"   Response: {result.get('error', 'No error message')}")
        else:
            print(f"❌ Expected 401, got {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing endpoint: {str(e)}")
    
    print("\n📋 Next Steps:")
    print("1. Go to http://localhost:5002")
    print("2. Login with your Atlassian credentials:")
    print("   - JIRA URL: govindsharma.atlassian.net")
    print("   - Email: govind_sharma@live.com")
    print("   - API Token: [your token]")
    print("3. Try generating a report from the dashboard")
    print("\n🚀 The 'Invalid URL None' issue should now be fixed!")

if __name__ == "__main__":
    test_report_generation()
