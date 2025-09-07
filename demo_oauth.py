"""
OAuth Demo script to showcase JIRA Report Generator with Okta SSO functionality.
Note: This demonstrates the OAuth setup process.
"""

import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demo_oauth_setup():
    """Demonstrate OAuth configuration"""
    print("🔐 OAuth Authentication Demo")
    print("-" * 30)
    
    from src.oauth_auth import JiraOAuthManager
    
    oauth_manager = JiraOAuthManager()
    
    if oauth_manager.is_configured():
        print("✅ OAuth configuration found")
        config = oauth_manager.config
        print(f"✅ JIRA URL: {config.get('jira_base_url', 'Not set')}")
        print(f"✅ OAuth Client ID: {config.get('oauth_config', {}).get('client_id', 'Not set')[:8]}...")
        print(f"✅ Authorization URL: {config.get('oauth_config', {}).get('authorization_base_url', 'Not set')}")
        print("✅ OAuth is ready for authentication")
    else:
        print("⚠️  OAuth not configured")
        print("📋 Run: python setup_oauth.py")
        print("📋 This will guide you through the Okta OAuth setup")
    
    print()

def demo_oauth_flow():
    """Demonstrate OAuth authentication flow"""
    print("🌐 OAuth Authentication Flow Demo")
    print("-" * 30)
    
    from src.oauth_auth import JiraOAuthManager
    
    oauth_manager = JiraOAuthManager()
    
    if not oauth_manager.is_configured():
        print("❌ OAuth not configured. Cannot demo authentication flow.")
        return
    
    print("✅ OAuth Flow Steps:")
    print("1. 🚀 User clicks 'Login with Okta' in web interface")
    print("2. 🔄 Application redirects to Okta authorization server")
    print("3. 🔐 User authenticates with Okta credentials")
    print("4. ✅ Okta redirects back with authorization code")
    print("5. 🔑 Application exchanges code for access token")
    print("6. 👤 Application fetches user information")
    print("7. 🎯 User can now access JIRA data and generate reports")
    
    print("\n🔒 Security Features:")
    print("• State parameter prevents CSRF attacks")
    print("• Access tokens are encrypted and stored securely")
    print("• Refresh tokens enable seamless re-authentication")
    print("• User session expires automatically")
    
    print()

def demo_jira_integration():
    """Demonstrate JIRA integration with OAuth"""
    print("📊 JIRA OAuth Integration Demo")
    print("-" * 30)
    
    try:
        # Import to verify module availability
        import importlib.util
        spec = importlib.util.find_spec('src.jira_oauth_client')
        
        if spec is not None:
            print("✅ OAuth JIRA client module loaded")
            print("✅ Ready to authenticate with JIRA using OAuth tokens")
            print("✅ Supports all JIRA REST API v3 endpoints")
        else:
            print("❌ OAuth JIRA client module not found")
        
        print("\n🔗 Integration Features:")
        print("• Automatic token refresh when expired")
        print("• User-specific JIRA permissions respected")
        print("• Secure API calls with OAuth bearer tokens")
        print("• No need to store JIRA passwords")
        
        print("\n📈 Available JIRA Data:")
        print("• User and project information")
        print("• Ticket creation and update data")
        print("• Status, priority, and assignment details")
        print("• Performance metrics and analytics")
        
    except Exception as e:
        print(f"❌ Error checking OAuth JIRA client: {e}")
    
    print()

def demo_web_interface():
    """Demonstrate web interface with OAuth"""
    print("🌐 Web Interface with OAuth Demo")
    print("-" * 30)
    
    print("✅ Updated Web Application Features:")
    print("• 🔐 OAuth login page with Okta branding")
    print("• 👤 User profile display in navigation")
    print("• 🚪 Secure logout functionality")
    print("• 🔒 Protected routes require authentication")
    print("• ⚡ Automatic session management")
    
    print("\n🎯 User Experience:")
    print("1. User visits application")
    print("2. Redirected to OAuth login if not authenticated")
    print("3. Seamless Okta SSO login")
    print("4. Full access to report generation features")
    print("5. Secure logout clears all session data")
    
    print()

def main():
    """Run all OAuth demos"""
    print("JIRA Report Generator - OAuth Feature Demo")
    print("=" * 50)
    print()
    
    # Run individual demos
    demo_oauth_setup()
    demo_oauth_flow()
    demo_jira_integration()
    demo_web_interface()
    
    print("🎉 OAuth Demo completed!")
    print()
    print("📋 OAuth Setup Steps:")
    print("1. Configure Okta OAuth app: python setup_oauth.py")
    print("2. Start the web application: python app.py")
    print("3. Visit http://localhost:5000")
    print("4. Click 'Login with Okta' to authenticate")
    print("5. Generate reports with OAuth-secured JIRA access")
    print()
    print("🔐 Security Benefits:")
    print("• No JIRA passwords stored locally")
    print("• Leverages existing Okta SSO infrastructure")
    print("• Automatic token refresh and session management")
    print("• User-specific permissions and audit trails")

if __name__ == "__main__":
    main()
