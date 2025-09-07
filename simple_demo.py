#!/usr/bin/env python3
"""
Simple Atlassian Web Login Demo
No OAuth setup required - just enter your Atlassian credentials directly!
"""

def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_step(step_num, title, description):
    print(f"\n🔸 Step {step_num}: {title}")
    print(f"   {description}")

def main():
    print_header("Simple Atlassian Web Login - No OAuth Setup Required!")
    
    print("🎉 Perfect! Your simplified JIRA Report Generator is ready!")
    print("🌐 Application URL: http://localhost:5002")
    
    print_header("What's Different - No OAuth Complexity!")
    
    differences = [
        "❌ No OAuth setup required",
        "❌ No Okta configuration needed", 
        "❌ No setup_oauth.py to run",
        "✅ Direct Atlassian.net login",
        "✅ Simple email + API token authentication",
        "✅ Instant access to reports",
        "✅ Same powerful report generation"
    ]
    
    for diff in differences:
        print(f"   {diff}")
    
    print_header("Simple Login Process")
    
    print_step(1, "Open Web Browser", 
              "Navigate to http://localhost:5002")
    
    print_step(2, "Enter Atlassian Details", 
              "Fill in: JIRA URL, Email, and API Token")
    
    print_step(3, "Test Connection (Optional)", 
              "Click 'Test Connection' to verify credentials work")
    
    print_step(4, "Login to JIRA", 
              "Click 'Login to JIRA' button")
    
    print_step(5, "Generate Reports", 
              "Select date range, users, format and generate!")
    
    print_header("What You Need to Login")
    
    print("\n📝 Required Information:")
    
    requirements = [
        "🌐 JIRA URL: your-company.atlassian.net",
        "📧 Email: your.email@company.com", 
        "🔑 API Token: (get from Atlassian)"
    ]
    
    for req in requirements:
        print(f"   {req}")
    
    print_header("How to Get Your API Token")
    
    print("\n🔑 Getting Your Atlassian API Token:")
    print("1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens")
    print("2. Click 'Create API token'")
    print("3. Give it a name: 'JIRA Report Generator'")
    print("4. Copy the generated token")
    print("5. Paste it in the web form")
    
    print("\n💡 Tips:")
    print("• Save your API token securely - you won't see it again!")
    print("• API tokens work just like passwords but are more secure")
    print("• You can revoke tokens anytime from your Atlassian profile")
    
    print_header("Available Features")
    
    print("\n📊 Report Types:")
    report_types = [
        "📅 Weekly Reports (last 7 days)",
        "📈 Custom Date Range Reports",
        "👥 All Users or Specific User Reports",
        "📄 PowerPoint (.pptx) Format",
        "📋 PDF Document Format"
    ]
    
    for rtype in report_types:
        print(f"   {rtype}")
    
    print("\n📈 Report Contents:")
    contents = [
        "🎯 Team Performance Overview",
        "👤 Individual User Metrics",
        "📊 Ticket Status Distribution",
        "⏱️  Average Resolution Times",
        "🏆 Top Performer Rankings",
        "📋 Detailed Ticket Analysis",
        "📈 Trend Analysis and Charts"
    ]
    
    for content in contents:
        print(f"   {content}")
    
    print_header("Security & Privacy")
    
    security_features = [
        "🔒 Credentials used only for current session",
        "❌ No passwords stored permanently",
        "🔐 API token authentication (more secure than passwords)",
        "👤 Access only to data you can already see in JIRA",
        "🚪 Secure logout clears all session data",
        "💾 Reports saved locally on your machine"
    ]
    
    for feature in security_features:
        print(f"   {feature}")
    
    print_header("Live Demo - Try It Now!")
    
    print("\n🚀 Your application is running at: http://localhost:5002")
    
    print("\n📋 Quick Demo Steps:")
    demo_steps = [
        "1. Open http://localhost:5002 in your browser",
        "2. Enter: your-company.atlassian.net",
        "3. Enter your email address",
        "4. Get API token from Atlassian and paste it",
        "5. Click 'Test Connection' to verify (optional)",
        "6. Click 'Login to JIRA'",
        "7. Select report options and generate!"
    ]
    
    for step in demo_steps:
        print(f"   {step}")
    
    print_header("Troubleshooting")
    
    print("\n🔧 Common Issues:")
    issues = [
        "❓ 'Authentication failed' → Check email and API token",
        "❓ 'Connection error' → Verify JIRA URL format",
        "❓ 'No tickets found' → Check date range and user permissions",
        "❓ 'Forbidden' → Verify JIRA project access permissions"
    ]
    
    for issue in issues:
        print(f"   {issue}")
    
    print("\n💡 Pro Tips:")
    tips = [
        "• Use company.atlassian.net format (without https://)",
        "• API tokens work better than passwords",
        "• Weekly reports are great for regular team updates",
        "• Custom date ranges help with sprint/milestone analysis",
        "• PowerPoint format is perfect for presentations"
    ]
    
    for tip in tips:
        print(f"   {tip}")
    
    print_header("Ready to Generate Your First Report!")
    
    print("✨ No setup required - just login and start generating reports!")
    print("🌐 Open: http://localhost:5002")
    print("📊 Perfect for DevOps teams needing quick JIRA insights!")
    
    print("\n🎯 Benefits:")
    benefits = [
        "⚡ Instant access - no OAuth configuration",
        "🔐 Secure API token authentication",
        "📈 Professional performance reports",
        "👥 Team and individual metrics",
        "📁 Multiple export formats",
        "🖥️  User-friendly web interface"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")

if __name__ == "__main__":
    main()
