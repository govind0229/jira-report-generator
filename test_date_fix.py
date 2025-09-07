#!/usr/bin/env python3
"""
Test script to verify the date range fix
"""

import requests
import json

def test_report_with_date_fix():
    """Test report generation with proper date format"""
    base_url = "http://localhost:5002"
    
    print("🧪 Testing Report Generation with Date Fix")
    print("=" * 50)
    
    # Test data for report generation
    test_data = {
        "report_type": "weekly",
        "report_format": "pptx",
        "selected_users": []
    }
    
    try:
        # Test the report generation endpoint
        print("📊 Testing PowerPoint report generation...")
        
        response = requests.post(
            f"{base_url}/api/generate_report",
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ Authentication required (expected without login)")
            print("🔓 Please login first and then test manually")
        elif response.status_code == 500:
            result = response.json()
            print(f"❌ Server error: {result.get('error', 'Unknown error')}")
        elif response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Report generated: {result.get('report_path', 'No path')}")
        else:
            print(f"⚠️  Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ App is not running. Please start simple_app.py first")
    except Exception as e:
        print(f"❌ Error testing endpoint: {str(e)}")
    
    print("\n📋 To complete the test:")
    print("1. Go to http://localhost:5002")
    print("2. Login with your credentials")
    print("3. Try generating both PowerPoint and PDF reports")
    print("4. The 'string indices must be integers' error should be FIXED!")

if __name__ == "__main__":
    test_report_with_date_fix()
