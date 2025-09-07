"""
Credential setup utility for JIRA report generator.
Run this script to securely store your JIRA credentials.
"""

from src.security import CredentialManager, validate_jira_connection
import getpass


def main():
    print("JIRA Report Generator - Credential Setup")
    print("=" * 50)
    
    cred_manager = CredentialManager()
    
    # Check if credentials already exist
    if cred_manager.credentials_exist():
        update = input("Credentials already exist. Update them? (y/N): ").lower().strip()
        if update != 'y':
            print("Setup cancelled.")
            return
    
    print("\nEnter your JIRA credentials:")
    
    # Get JIRA server URL
    server = input("JIRA Server URL (e.g., https://company.atlassian.net): ").strip()
    if not server.startswith('http'):
        server = 'https://' + server
    
    # Get username
    username = input("JIRA Username/Email: ").strip()
    
    # Get API token
    print("\nFor security, use an API token instead of your password.")
    print("Create one at: https://id.atlassian.com/manage-profile/security/api-tokens")
    token = getpass.getpass("JIRA API Token: ").strip()
    
    # Validate credentials
    print("\nValidating credentials...")
    is_valid, message = validate_jira_connection(server, username, token)
    
    if not is_valid:
        print(f"❌ Validation failed: {message}")
        retry = input("Try again? (y/N): ").lower().strip()
        if retry == 'y':
            main()
        return
    
    print(f"✅ {message}")
    
    # Store credentials
    credentials = {
        'server': server,
        'username': username,
        'token': token
    }
    
    try:
        cred_manager.encrypt_credentials(credentials)
        print("\n✅ Credentials encrypted and stored successfully!")
        print("You can now run the JIRA report generator.")
        
    except Exception as e:
        print(f"❌ Error storing credentials: {e}")


if __name__ == "__main__":
    main()
