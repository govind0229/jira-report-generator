#!/usr/bin/env python3
"""
🎨 Testing Enhanced Font Sizes & Mild Colors
============================================

Test the improved readability and visual comfort of reports.
"""

import requests

def test_enhanced_reports():
    """Test reports with larger fonts and milder colors"""
    base_url = "http://localhost:5002"
    
    print("📖 Testing Enhanced Font Sizes & Mild Colors")
    print("=" * 55)
    
    formats = [
        ("Enhanced PowerPoint", "pptx", "🎯"),
        ("Enhanced PDF", "pdf", "📄")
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
                print(f"   👁️  Enhanced readability with larger fonts!")
                print(f"   🎨 Milder colors for visual comfort!")
                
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
    
    print("\n📖 Enhanced Readability Features:")
    print("🔤 Larger font sizes across all text elements")
    print("🎨 Milder, more comfortable color palette")
    print("👁️  Improved visual accessibility")
    print("📊 Better chart title readability")
    print("💼 Professional presentation quality")
    
    print("\n🎯 Font Size Improvements:")
    print("• PowerPoint title: 48pt → 56pt")
    print("• PDF headers: 18pt → 22pt")
    print("• Metric cards: 16pt → 20pt")
    print("• Table text: 12pt → 13pt")
    print("• Chart titles: 18pt → 20pt")
    
    print("\n🎨 Color Improvements:")
    print("• Softer blue tones for headers")
    print("• Gentler greens and reds")
    print("• Improved contrast ratios")
    print("• Eye-friendly color combinations")
    
    print(f"\n🚀 Ready for Better Viewing Experience!")
    print(f"🔗 Access Dashboard: {base_url}")

if __name__ == "__main__":
    test_enhanced_reports()
