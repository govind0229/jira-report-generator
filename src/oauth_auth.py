"""
OAuth authentication module for JIRA with Okta SSO support.
"""

import os
import json
import secrets
from datetime import datetime, timedelta
from urllib.parse import urlencode, parse_qs
from requests_oauthlib import OAuth2Session
from flask import session, request, url_for, redirect
from src.security import CredentialManager


class JiraOAuthManager:
    def __init__(self):
        self.config = self._load_oauth_config()
        self.cred_manager = CredentialManager()
        
    def _load_oauth_config(self):
        """Load OAuth configuration"""
        config_path = 'config/oauth_config.json'
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        else:
            # Return default config template
            return {
                "jira_base_url": "https://your-company.atlassian.net",
                "oauth_config": {
                    "client_id": "your-oauth-client-id",
                    "client_secret": "your-oauth-client-secret",
                    "authorization_base_url": "https://your-company.okta.com/oauth2/default/v1/authorize",
                    "token_url": "https://your-company.okta.com/oauth2/default/v1/token",
                    "scope": ["openid", "profile", "email"],
                                "redirect_uri": "http://localhost:5001/auth/callback"
                }
            }
    
    def save_oauth_config(self, config):
        """Save OAuth configuration securely"""
        config_path = 'config/oauth_config.json'
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Set restrictive permissions
        os.chmod(config_path, 0o600)
        
        self.config = config
    
    def is_configured(self):
        """Check if OAuth is properly configured"""
        required_fields = [
            'jira_base_url',
            'oauth_config.client_id',
            'oauth_config.client_secret',
            'oauth_config.authorization_base_url',
            'oauth_config.token_url'
        ]
        
        for field in required_fields:
            keys = field.split('.')
            value = self.config
            try:
                for key in keys:
                    value = value[key]
                if not value or value.startswith('your-'):
                    return False
            except (KeyError, TypeError):
                return False
        
        return True
    
    def initiate_oauth_flow(self):
        """Start the OAuth authorization flow"""
        if not self.is_configured():
            raise ValueError("OAuth not configured. Please run oauth setup first.")
        
        oauth_config = self.config['oauth_config']
        
        # Create OAuth2Session
        oauth = OAuth2Session(
            oauth_config['client_id'],
            scope=oauth_config['scope'],
            redirect_uri=oauth_config['redirect_uri']
        )
        
        # Generate authorization URL
        authorization_url, state = oauth.authorization_url(
            oauth_config['authorization_base_url'],
            # Add Okta-specific parameters if needed
            access_type="offline",
            prompt="consent"
        )
        
        # Store state in session for security
        session['oauth_state'] = state
        session['oauth_timestamp'] = datetime.now().isoformat()
        
        return authorization_url
    
    def handle_oauth_callback(self, authorization_response_url):
        """Handle the OAuth callback and exchange code for token"""
        if not self.is_configured():
            raise ValueError("OAuth not configured")
        
        # Verify state to prevent CSRF attacks
        if 'oauth_state' not in session:
            raise ValueError("No OAuth state found in session")
        
        # Check if the OAuth flow is not too old (5 minutes max)
        if 'oauth_timestamp' in session:
            timestamp = datetime.fromisoformat(session['oauth_timestamp'])
            if datetime.now() - timestamp > timedelta(minutes=5):
                raise ValueError("OAuth flow expired. Please try again.")
        
        oauth_config = self.config['oauth_config']
        
        # Create OAuth2Session with the stored state
        oauth = OAuth2Session(
            oauth_config['client_id'],
            state=session['oauth_state'],
            redirect_uri=oauth_config['redirect_uri']
        )
        
        # Exchange authorization code for access token
        token = oauth.fetch_token(
            oauth_config['token_url'],
            authorization_response=authorization_response_url,
            client_secret=oauth_config['client_secret']
        )
        
        # Store token securely
        self._store_oauth_token(token)
        
        # Get user info
        user_info = self._get_user_info(oauth)
        
        # Store user info in session
        session['user_info'] = user_info
        session['authenticated'] = True
        session['auth_method'] = 'oauth'
        
        # Clear OAuth flow data
        session.pop('oauth_state', None)
        session.pop('oauth_timestamp', None)
        
        return user_info
    
    def _store_oauth_token(self, token):
        """Store OAuth token securely"""
        token_data = {
            'access_token': token.get('access_token'),
            'refresh_token': token.get('refresh_token'),
            'token_type': token.get('token_type', 'Bearer'),
            'expires_at': token.get('expires_at'),
            'scope': token.get('scope'),
            'created_at': datetime.now().isoformat()
        }
        
        # Encrypt and store token
        self.cred_manager.encrypt_credentials({
            'auth_method': 'oauth',
            'jira_base_url': self.config['jira_base_url'],
            'oauth_token': token_data
        })
    
    def _get_user_info(self, oauth_session):
        """Get user information from OAuth provider"""
        try:
            # For Okta, the userinfo endpoint is typically:
            # https://your-domain.okta.com/oauth2/default/v1/userinfo
            userinfo_url = self.config['oauth_config']['authorization_base_url'].replace(
                '/authorize', '/userinfo'
            )
            
            response = oauth_session.get(userinfo_url)
            response.raise_for_status()
            
            user_data = response.json()
            
            return {
                'email': user_data.get('email'),
                'name': user_data.get('name'),
                'preferred_username': user_data.get('preferred_username'),
                'sub': user_data.get('sub'),  # Subject identifier
                'groups': user_data.get('groups', [])
            }
        
        except Exception as e:
            print(f"Warning: Could not fetch user info: {e}")
            return {
                'email': 'unknown@company.com',
                'name': 'OAuth User',
                'preferred_username': 'oauth_user'
            }
    
    def get_stored_token(self):
        """Get stored OAuth token"""
        try:
            credentials = self.cred_manager.decrypt_credentials()
            if credentials.get('auth_method') == 'oauth':
                return credentials.get('oauth_token')
        except Exception:
            pass
        return None
    
    def is_token_valid(self):
        """Check if stored token is valid"""
        token = self.get_stored_token()
        if not token:
            return False
        
        # Check if token has expired
        if 'expires_at' in token:
            expires_at = token['expires_at']
            if isinstance(expires_at, (int, float)):
                if datetime.now().timestamp() >= expires_at:
                    return False
        
        return True
    
    def refresh_token_if_needed(self):
        """Refresh OAuth token if it's expired"""
        token = self.get_stored_token()
        if not token:
            return False
        
        if not self.is_token_valid() and token.get('refresh_token'):
            try:
                oauth_config = self.config['oauth_config']
                
                oauth = OAuth2Session(
                    oauth_config['client_id'],
                    token=token
                )
                
                # Refresh the token
                new_token = oauth.refresh_token(
                    oauth_config['token_url'],
                    refresh_token=token['refresh_token'],
                    client_id=oauth_config['client_id'],
                    client_secret=oauth_config['client_secret']
                )
                
                # Store the new token
                self._store_oauth_token(new_token)
                return True
                
            except Exception as e:
                print(f"Failed to refresh token: {e}")
                return False
        
        return self.is_token_valid()
    
    def logout(self):
        """Clear authentication data"""
        # Clear session
        keys_to_remove = ['user_info', 'authenticated', 'auth_method', 'oauth_state', 'oauth_timestamp']
        for key in keys_to_remove:
            session.pop(key, None)
        
        # Optionally revoke token at OAuth provider
        self._revoke_token()
    
    def _revoke_token(self):
        """Revoke the OAuth token"""
        try:
            token = self.get_stored_token()
            if token and token.get('access_token'):
                # Some OAuth providers support token revocation
                # Implementation depends on your Okta configuration
                pass
        except Exception as e:
            print(f"Failed to revoke token: {e}")
    
    def get_authenticated_session(self):
        """Get an authenticated session for API calls"""
        if not self.refresh_token_if_needed():
            raise ValueError("No valid authentication token available")
        
        token = self.get_stored_token()
        if not token:
            raise ValueError("No authentication token found")
        
        # Create authenticated session
        oauth = OAuth2Session(
            self.config['oauth_config']['client_id'],
            token=token
        )
        
        return oauth
    
    def is_authenticated(self):
        """Check if user is currently authenticated"""
        return (
            session.get('authenticated', False) and 
            session.get('auth_method') == 'oauth' and
            self.is_token_valid()
        )
