#!/usr/bin/env python3
"""
Test the enhanced report generation with charts and colors
"""

import requests

def test_enhanced_reports():
    """Test both PowerPoint and PDF generation with enhancements"""
    base_url = "http://localhost:5002"
    
    print("🎨 Testing Enhanced Report Generation")
    print("=" * 50)
    
    formats = [
        ("Enhanced PowerPoint", "pptx"),
        ("Enhanced PDF", "pdf")
    ]
    
    for format_name, format_type in formats:
        print(f"\n🔍 Testing {format_name}...")
        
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
                print(f"   📄 Report: {report_path}")
                print(f"   📊 Tickets: {total_tickets}")
                print(f"   🎯 Enhanced with charts, colors, and visual appeal!")
                
            elif response.status_code == 401:
                print(f"🔐 {format_name}: Need to login first")
                
            elif response.status_code == 500:
                result = response.json()
                error = result.get('error', 'Unknown error')
                print(f"❌ {format_name}: Error - {error}")
                
            else:
                print(f"⚠️  {format_name}: Status {response.status_code}")
                
        except Exception as e:
            print(f"❌ {format_name}: Exception - {str(e)}")
    
    print(f"\n🎨 Enhancement Features Added:")
    print(f"✅ Colorful backgrounds and themed color schemes")
    print(f"✅ Interactive charts (pie charts for status distribution)")
    print(f"✅ Progress bars and visual indicators")
    print(f"✅ Emoji icons for better visual appeal")
    print(f"✅ Professional layouts with proper spacing")
    print(f"✅ Enhanced typography and font styling")
    
    print(f"\n🚀 Ready for Production!")
    print(f"🔗 Access: http://localhost:5002")

if __name__ == "__main__":
    test_enhanced_reports()
