"""
OAuth setup utility for JIRA report generator with Okta SSO.
Run this script to configure OAuth authentication.
"""

from src.oauth_auth import JiraOAuthManager
import json


def main():
    print("JIRA Report Generator - OAuth Setup")
    print("=" * 50)
    
    oauth_manager = JiraOAuthManager()
    
    # Check if OAuth is already configured
    if oauth_manager.is_configured():
        update = input("OAuth already configured. Update configuration? (y/N): ").lower().strip()
        if update != 'y':
            print("Setup cancelled.")
            return
    
    print("\nOAuth Configuration Setup")
    print("Please gather the following information from your Okta admin:\n")
    
    # Get JIRA base URL
    jira_url = input("JIRA Base URL (e.g., https://company.atlassian.net): ").strip()
    if not jira_url.startswith('http'):
        jira_url = 'https://' + jira_url
    
    # Get Okta domain
    okta_domain = input("Okta Domain (e.g., company.okta.com): ").strip()
    if not okta_domain.startswith('http'):
        okta_domain = 'https://' + okta_domain
    
    # Get OAuth application details
    print("\nOAuth Application Details:")
    print("(These should be created in your Okta admin console)")
    
    client_id = input("OAuth Client ID: ").strip()
    client_secret = input("OAuth Client Secret: ").strip()
    
    # Get authorization server (default or custom)
    auth_server = input("Authorization Server ID (default for 'default'): ").strip()
    if not auth_server:
        auth_server = "default"
    
    # Build configuration
    config = {
        "jira_base_url": jira_url,
        "oauth_config": {
            "client_id": client_id,
            "client_secret": client_secret,
            "authorization_base_url": f"{okta_domain}/oauth2/{auth_server}/v1/authorize",
            "token_url": f"{okta_domain}/oauth2/{auth_server}/v1/token",
            "scope": ["openid", "profile", "email"],
            "redirect_uri": "http://localhost:5001/auth/callback"
        }
    }
    
    print("\n" + "=" * 50)
    print("Configuration Summary:")
    print(f"JIRA URL: {config['jira_base_url']}")
    print(f"Okta Domain: {okta_domain}")
    print(f"Authorization Server: {auth_server}")
    print(f"Client ID: {client_id}")
    print(f"Redirect URI: {config['oauth_config']['redirect_uri']}")
    print("=" * 50)
    
    confirm = input("\nSave this configuration? (y/N): ").lower().strip()
    if confirm != 'y':
        print("Configuration not saved.")
        return
    
    try:
        # Save configuration
        oauth_manager.save_oauth_config(config)
        print("\n✅ OAuth configuration saved successfully!")
        
        print("\n📋 Next Steps:")
        print("1. Ensure your Okta application is configured with:")
        print(f"   - Redirect URI: {config['oauth_config']['redirect_uri']}")
        print("   - Grant Types: Authorization Code, Refresh Token")
        print("   - Scopes: openid, profile, email")
        print("\n2. Start the application: python app.py")
        print("3. Click 'Login with Okta' to authenticate")
        
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")


def setup_okta_app_instructions():
    """Display instructions for setting up Okta application"""
    print("\n" + "=" * 60)
    print("OKTA APPLICATION SETUP INSTRUCTIONS")
    print("=" * 60)
    
    print("""
1. Log in to your Okta Admin Console
2. Go to Applications → Applications
3. Click 'Create App Integration'
4. Select:
   - Sign-in method: OIDC - OpenID Connect
   - Application type: Web Application
   
5. Configure the application:
   - App integration name: JIRA Report Generator
   - Grant types: 
     ☑ Authorization Code
     ☑ Refresh Token
   - Sign-in redirect URIs: http://localhost:5000/oauth/callback
   - Sign-out redirect URIs: http://localhost:5000/logout
   - Assignments: Assign to appropriate users/groups
   
6. Save the application and note:
   - Client ID
   - Client Secret
   
7. Under Okta API Scopes, ensure these are granted:
   - openid
   - profile  
   - email
   
8. Test the configuration with a user account that has:
   - Access to the OAuth application
   - Access to JIRA (same domain/SSO)
""")


if __name__ == "__main__":
    print("Select setup option:")
    print("1. Configure OAuth settings")
    print("2. Show Okta app setup instructions")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        main()
    elif choice == "2":
        setup_okta_app_instructions()
    else:
        print("Invalid choice. Please run again and select 1 or 2.")
