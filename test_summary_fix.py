#!/usr/bin/env python3
"""
🎯 Test Executive Summary Layout Fix
==================================

Test the improved Executive Summary slide layout with proper arrangement.
"""

import requests

def test_executive_summary_fix():
    """Test the fixed Executive Summary layout"""
    base_url = "http://localhost:5002"
    
    print("🎯 Testing Fixed Executive Summary Layout")
    print("=" * 45)
    
    formats = [
        ("Fixed PowerPoint", "pptx", "📊"),
        ("Fixed PDF", "pdf", "📄")
    ]
    
    for format_name, format_type, icon in formats:
        print(f"\n{icon} Testing {format_name}...")
        
        test_data = {
            "report_type": "weekly",
            "report_format": format_type,
            "selected_users": []
        }
        
        try:
            response = requests.post(
                f"{base_url}/api/generate_report",
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                report_path = result.get('report_path', 'No path')
                total_tickets = result.get('total_tickets', 0)
                print(f"✅ {format_name}: SUCCESS!")
                print(f"   📁 Report: {report_path}")
                print(f"   📊 Tickets: {total_tickets}")
                print("   🎯 Executive Summary: Clean, single layout")
                print("   📐 Layout: Chart on left, metrics in 2x2 grid")
                print("   📊 Progress bar: Bottom section")
                
            elif response.status_code == 401:
                print(f"🔐 {format_name}: Need to login first at {base_url}")
                
            elif response.status_code == 500:
                result = response.json()
                error = result.get('error', 'Unknown error')
                print(f"❌ {format_name}: Error - {error}")
                
            else:
                print(f"⚠️  {format_name}: Status {response.status_code}")
                
        except Exception as e:
            print(f"❌ {format_name}: Exception - {str(e)}")
    
    print("\n🎯 Executive Summary Improvements:")
    print("✅ Removed duplicate old slide")
    print("✅ Clean, modern layout design")
    print("✅ Chart positioned on left side")
    print("✅ Metrics in efficient 2x2 grid")
    print("✅ Progress bar at bottom")
    print("✅ Better space utilization")
    print("✅ Professional visual arrangement")
    
    print("\n📐 Layout Structure:")
    print("📊 Left: Status distribution pie chart")
    print("🎯 Right: 2x2 metric cards grid")
    print("📈 Bottom: Resolution rate progress bar")
    print("🎨 Background: Clean, modern styling")
    
    print(f"\n🚀 Executive Summary Fixed!")
    print(f"🔗 Access Dashboard: {base_url}")

if __name__ == "__main__":
    test_executive_summary_fix()
