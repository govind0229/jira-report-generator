#!/usr/bin/env python3
"""
Atlassian Login Troubleshooting Tool
Helps diagnose and fix common authentication issues
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_atlassian_client import EnhancedAtlassianClient


def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_section(title):
    print(f"\n{'-'*40}")
    print(f"  {title}")
    print(f"{'-'*40}")

def test_credentials():
    """Interactive credential testing"""
    print_header("Atlassian Login Troubleshooting Tool")
    
    print("This tool will help diagnose your Atlassian login issues.")
    print("Please provide your credentials for testing.")
    
    # Get credentials
    print_section("Enter Your Credentials")
    
    jira_url = input("JIRA URL (e.g., company.atlassian.net): ").strip()
    email = input("Email address: ").strip()
    
    print("\nAPI Token (will be hidden): ", end='')
    try:
        import getpass
        api_token = getpass.getpass()
    except:
        api_token = input()
    
    if not all([jira_url, email, api_token]):
        print("❌ All fields are required!")
        return
    
    print_section("Testing Connection")
    
    # Create client and test
    client = EnhancedAtlassianClient()
    result = client.test_connection(jira_url, email, api_token)
    
    if result['success']:
        print("✅ SUCCESS! Authentication working perfectly!")
        
        user = result['user']
        server = result['server_info']
        
        print(f"\n👤 User Information:")
        print(f"   Name: {user['displayName']}")
        print(f"   Email: {user['emailAddress']}")
        print(f"   Account ID: {user['accountId']}")
        print(f"   Account Type: {user['accountType']}")
        
        print(f"\n🖥️  Server Information:")
        print(f"   JIRA Version: {server['version']}")
        print(f"   Deployment: {server['deployment_type']}")
        
        print(f"\n🎯 Your credentials are working! You can now:")
        print("   • Use the web application at http://localhost:5002")
        print("   • Generate JIRA reports")
        print("   • Access all your JIRA data")
        
    else:
        print("❌ AUTHENTICATION FAILED!")
        print(f"\n🔍 Error Details:")
        print(f"   {result['error']}")
        
        print_section("Common Solutions")
        
        solutions = [
            "1. 🔑 Check API Token:",
            "   • Go to https://id.atlassian.com/manage-profile/security/api-tokens",
            "   • Create a new token if needed",
            "   • Copy the entire token without spaces",
            "",
            "2. 📧 Verify Email Address:",
            "   • Use the exact email address from your Atlassian account",
            "   • Check for typos",
            "",
            "3. 🌐 Check JIRA URL:",
            "   • Use format: company.atlassian.net",
            "   • Or full URL: https://company.atlassian.net",
            "   • Ensure you have access to this JIRA instance",
            "",
            "4. 🔒 Account Permissions:",
            "   • Verify your account has JIRA access",
            "   • Check if you can login to JIRA in browser",
            "   • Ensure REST API access is not restricted"
        ]
        
        for solution in solutions:
            print(f"   {solution}")

def test_specific_issues():
    """Test for specific common issues"""
    print_header("Specific Issue Testing")
    
    issues = {
        "1": "Test URL format validation",
        "2": "Test email format validation", 
        "3": "Test API token format",
        "4": "Test common authentication errors",
        "5": "Check JIRA instance accessibility"
    }
    
    print("Select a specific test:")
    for key, desc in issues.items():
        print(f"   {key}. {desc}")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    client = EnhancedAtlassianClient()
    
    if choice == "1":
        test_urls = [
            "company.atlassian.net",
            "https://company.atlassian.net",
            "company",
            "https://company.atlassian.net/",
            "invalid-url"
        ]
        
        print("\n🌐 Testing URL formats:")
        for url in test_urls:
            validated_url, error = client.validate_url(url)
            if error:
                print(f"   ❌ '{url}' → {error}")
            else:
                print(f"   ✅ '{url}' → {validated_url}")
    
    elif choice == "2":
        test_emails = [
            "user@company.com",
            "user.name@company.com",
            "invalid-email",
            "user@",
            "@company.com"
        ]
        
        print("\n📧 Testing email formats:")
        for email in test_emails:
            valid, error = client.validate_email(email)
            if error:
                print(f"   ❌ '{email}' → {error}")
            else:
                print(f"   ✅ '{email}' → Valid")
    
    elif choice == "3":
        test_tokens = [
            "ATATT3xFfGF0abcd1234567890abcdef",  # Valid format
            "short",  # Too short
            "Bearer ATATT3xFfGF0abcd1234567890abcdef",  # Bearer prefix
            "token with spaces"  # Contains spaces
        ]
        
        print("\n🔑 Testing API token formats:")
        for token in test_tokens:
            valid, error = client.validate_token(token)
            if error:
                print(f"   ❌ Token → {error}")
            else:
                print(f"   ✅ Token → Valid format")
    
    else:
        print("Invalid choice")

def main():
    """Main menu"""
    print_header("Atlassian Authentication Troubleshooter")
    
    print("Choose an option:")
    print("1. Test my credentials (recommended)")
    print("2. Run specific issue tests")
    print("3. Show common solutions")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        test_credentials()
    elif choice == "2":
        test_specific_issues()
    elif choice == "3":
        show_common_solutions()
    else:
        print("Invalid choice")

def show_common_solutions():
    """Show common solutions"""
    print_header("Common Atlassian Login Solutions")
    
    solutions = [
        ("🔑 API Token Issues:", [
            "• Create new token at: https://id.atlassian.com/manage-profile/security/api-tokens",
            "• Use your email address (not username)",
            "• Copy entire token without spaces",
            "• Token should start with 'ATATT' for Atlassian Cloud"
        ]),
        
        ("🌐 URL Format Issues:", [
            "• Use: company.atlassian.net (not .com)",
            "• Or full URL: https://company.atlassian.net", 
            "• Remove trailing slashes",
            "• Ensure you're using the correct subdomain"
        ]),
        
        ("📧 Email Issues:", [
            "• Use exact email from Atlassian account",
            "• Check for typos and extra spaces",
            "• Some orgs use different email domains"
        ]),
        
        ("🔒 Permission Issues:", [
            "• Verify JIRA access in browser first",
            "• Check if REST API is enabled",
            "• Contact admin if account is restricted",
            "• Ensure you're in correct Atlassian organization"
        ])
    ]
    
    for title, items in solutions:
        print(f"\n{title}")
        for item in items:
            print(f"   {item}")

if __name__ == "__main__":
    main()
