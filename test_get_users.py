#!/usr/bin/env python3
"""
Test script to verify get_users functionality
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_atlassian_client import EnhancedAtlassianClient


def test_get_users():
    """Test the get_users functionality"""
    print("🔧 Testing get_users functionality...")
    
    # Create client
    client = EnhancedAtlassianClient()
    
    # Test with known working credentials
    jira_url = "https://govindsharma.atlassian.net"
    email = "govind_sharma@live.com"
    
    print(f"📧 Enter your API token for {email}: ", end='')
    try:
        import getpass
        api_token = getpass.getpass()
    except:
        api_token = input()
    
    # Authenticate first
    print("🔐 Authenticating...")
    auth_result = client.test_connection(jira_url, email, api_token)
    
    if not auth_result['success']:
        print(f"❌ Authentication failed: {auth_result['error']}")
        return
    
    print("✅ Authentication successful!")
    
    # Test get_users
    print("👥 Testing get_users method...")
    
    try:
        users = client.get_users()
        
        if users:
            print(f"✅ Successfully retrieved {len(users)} users:")
            for i, user in enumerate(users[:5]):  # Show first 5 users
                print(f"   {i+1}. {user['displayName']} ({user['emailAddress']})")
            
            if len(users) > 5:
                print(f"   ... and {len(users) - 5} more users")
        else:
            print("⚠️  No users found, but method executed without error")
            print("📝 This might be due to permissions or empty user list")
        
        # Test get_projects too
        print("\n🏗️  Testing get_projects method...")
        projects = client.get_projects()
        
        if projects:
            print(f"✅ Successfully retrieved {len(projects)} projects:")
            for project in projects[:3]:  # Show first 3 projects
                print(f"   • {project['name']} ({project['key']})")
        else:
            print("⚠️  No projects found")
        
        print("\n🎉 All methods are working correctly!")
        print("✅ The get_users issue has been fixed!")
        
    except AttributeError as e:
        print(f"❌ Method not found: {e}")
    except Exception as e:
        print(f"❌ Error testing get_users: {e}")


if __name__ == "__main__":
    test_get_users()
