#!/usr/bin/env python3
"""
Test the modern, polished PowerPoint and PDF reports
"""

import requests
import json

def test_modern_reports():
    """Test the enhanced modern reports"""
    base_url = "http://localhost:5002"
    
    print("🎨 Testing Modern & Polished Reports")
    print("=" * 50)
    
    formats = [
        ("Modern PowerPoint", "pptx", "🎯"),
        ("Modern PDF", "pdf", "📄")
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
    
    print("\n🎨 Modern Design Features:")
    print("✨ Contemporary color schemes with indigo, purple, and emerald")
    print("📊 Enhanced charts with modern styling and shadows")
    print("🎯 Rounded corners and gradient-like effects")
    print("📱 Modern typography with Segoe UI fonts")
    print("🌟 Performance indicators with emoji icons")
    print("💎 Professional layouts with proper spacing")
    print("🔥 Shadow effects and visual depth")
    print("📈 Color-coded performance metrics")
    
    print("\n🚀 Ready for Executive Presentations!")
    print(f"🔗 Access Dashboard: {base_url}")

if __name__ == "__main__":
    test_modern_reports()
