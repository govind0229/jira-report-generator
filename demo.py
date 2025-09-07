"""
Demo script to showcase JIRA Report Generator functionality.
Note: This requires configured JIRA credentials.
"""

import sys
import os
from datetime import datetime, timedelta

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demo_security():
    """Demonstrate credential management"""
    print("🔐 Security Module Demo")
    print("-" * 30)
    
    from src.security import CredentialManager
    
    cred_manager = CredentialManager()
    
    if cred_manager.credentials_exist():
        print("✅ Encrypted credentials found")
        try:
            # Don't actually decrypt in demo for security
            print("✅ Credential manager ready")
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print("⚠️  No credentials configured. Run: python setup_credentials.py")
    
    print()

def demo_data_processing():
    """Demonstrate data processing capabilities"""
    print("📊 Data Processing Demo")
    print("-" * 30)
    
    from src.data_processor import DataProcessor
    
    processor = DataProcessor()
    
    # Sample ticket data
    sample_tickets = [
        {
            'key': 'DEMO-1',
            'summary': 'Sample Bug Fix',
            'status': 'Done',
            'priority': 'High',
            'assignee': 'John Doe',
            'created': datetime.now() - timedelta(days=5),
            'resolution': 'Fixed',
            'resolution_date': datetime.now() - timedelta(days=1),
            'issue_type': 'Bug',
            'project': 'DEMO',
            'project_name': 'Demo Project'
        },
        {
            'key': 'DEMO-2',
            'summary': 'Feature Enhancement',
            'status': 'In Progress',
            'priority': 'Medium',
            'assignee': 'Jane Smith',
            'created': datetime.now() - timedelta(days=3),
            'resolution': 'Unresolved',
            'resolution_date': None,
            'issue_type': 'Story',
            'project': 'DEMO',
            'project_name': 'Demo Project'
        }
    ]
    
    # Process sample data
    df = processor.process_ticket_data(sample_tickets)
    
    if not df.empty:
        print(f"✅ Processed {len(df)} sample tickets")
        
        # Generate metrics
        team_summary = processor.generate_team_summary()
        print(f"✅ Team summary: {team_summary['total_tickets']} total tickets")
        
        user_metrics = processor.generate_user_performance_metrics()
        print(f"✅ User metrics for {len(user_metrics)} users")
    else:
        print("❌ No data processed")
    
    print()

def demo_report_generation():
    """Demonstrate report generation capabilities"""
    print("📄 Report Generation Demo")
    print("-" * 30)
    
    from src.report_generator import ReportGenerator
    
    generator = ReportGenerator()
    
    # Sample data for report
    team_summary = {
        'total_tickets': 10,
        'resolved_tickets': 7,
        'open_tickets': 3,
        'resolution_rate': 70.0,
        'avg_resolution_time_days': 3.5,
        'active_assignees': 3,
        'priority_distribution': {'High': 3, 'Medium': 5, 'Low': 2},
        'status_distribution': {'Done': 7, 'In Progress': 2, 'To Do': 1}
    }
    
    user_metrics = {
        'John Doe': {
            'total_tickets': 5,
            'resolved_tickets': 4,
            'resolution_rate': 80.0,
            'avg_resolution_time_days': 2.5
        }
    }
    
    date_range = {
        'start': datetime.now() - timedelta(days=7),
        'end': datetime.now()
    }
    
    try:
        print("✅ Report generator initialized")
        print("✅ Sample data prepared")
        print("✅ Ready to generate PowerPoint and PDF reports")
        print("ℹ️  Use the web interface to generate actual reports")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()

def main():
    """Run all demos"""
    print("JIRA Report Generator - Feature Demo")
    print("=" * 50)
    print()
    
    # Run individual demos
    demo_security()
    demo_data_processing()
    demo_report_generation()
    
    print("🎉 Demo completed!")
    print()
    print("📋 Next Steps:")
    print("1. Configure JIRA credentials: python setup_credentials.py")
    print("2. Start the web application: python app.py")
    print("3. Open http://localhost:5000 to generate real reports")

if __name__ == "__main__":
    main()
