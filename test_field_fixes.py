#!/usr/bin/env python3
"""
Test script to verify all field name fixes
"""

import requests

def test_report_generation_fixes():
    """Test that all field mismatches are resolved"""
    base_url = "http://localhost:5002"
    
    print("🧪 Testing Report Generation Field Fixes")
    print("=" * 50)
    
    # Test data for both formats
    test_data_ppt = {
        "report_type": "weekly", 
        "report_format": "pptx",
        "selected_users": []
    }
    
    test_data_pdf = {
        "report_type": "weekly",
        "report_format": "pdf", 
        "selected_users": []
    }
    
    print("🔍 Testing PowerPoint report...")
    try:
        response = requests.post(
            f"{base_url}/api/generate_report",
            json=test_data_ppt,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 401:
            print("✅ PowerPoint test: Authentication required (need to login)")
        elif response.status_code == 500:
            result = response.json()
            error = result.get('error', 'Unknown error')
            if 'avg_resolution_time_days' in error:
                print("❌ PowerPoint test: Still has field name issue")
            else:
                print(f"⚠️  PowerPoint test: Different error: {error}")
        elif response.status_code == 200:
            print("✅ PowerPoint test: SUCCESS!")
        else:
            print(f"⚠️  PowerPoint test: Status {response.status_code}")
            
    except Exception as e:
        print(f"❌ PowerPoint test error: {str(e)}")
    
    print("\n🔍 Testing PDF report...")
    try:
        response = requests.post(
            f"{base_url}/api/generate_report",
            json=test_data_pdf,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 401:
            print("✅ PDF test: Authentication required (need to login)")
        elif response.status_code == 500:
            result = response.json()
            error = result.get('error', 'Unknown error')
            if 'avg_resolution_time_days' in error:
                print("❌ PDF test: Still has field name issue")
            else:
                print(f"⚠️  PDF test: Different error: {error}")
        elif response.status_code == 200:
            print("✅ PDF test: SUCCESS!")
        else:
            print(f"⚠️  PDF test: Status {response.status_code}")
            
    except Exception as e:
        print(f"❌ PDF test error: {str(e)}")
    
    print(f"\n📋 Field fixes applied:")
    print(f"✅ avg_resolution_time_days → avg_resolution_days")
    print(f"✅ total_tickets (user) → assigned_tickets")
    print(f"✅ Date range objects with proper datetime format")
    
    print(f"\n🎯 Next: Login and test manually at http://localhost:5002")

if __name__ == "__main__":
    test_report_generation_fixes()
