"""
Google OAuth Configuration for JIRA Authentication
"""

import os
from authlib.integrations.flask_client import OAuth

class GoogleOAuthConfig:
    """Google OAuth configuration manager"""
    
    def __init__(self):
        self.client_id = os.environ.get('GOOGLE_CLIENT_ID')
        self.client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')
        self.discovery_url = "https://accounts.google.com/.well-known/openid_configuration"
        
    def init_oauth(self, app):
        """Initialize OAuth with Flask app"""
        oauth = OAuth(app)
        
        google = oauth.register(
            name='google',
            client_id=self.client_id,
            client_secret=self.client_secret,
            server_metadata_url=self.discovery_url,
            client_kwargs={
                'scope': 'openid email profile'
            }
        )
        
        return oauth, google
    
    def is_configured(self):
        """Check if Google OAuth is properly configured"""
        return bool(self.client_id and self.client_secret)
    
    def get_setup_instructions(self):
        """Get setup instructions for Google OAuth"""
        return {
            'steps': [
                "Go to Google Cloud Console (https://console.cloud.google.com/)",
                "Create a new project or select existing project",
                "Enable the Google+ API",
                "Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client IDs'",
                "Set Application type to 'Web application'",
                "Add authorized redirect URIs:",
                "  - http://localhost:5002/auth/google/callback",
                "  - https://yourdomain.com/auth/google/callback (for production)",
                "Copy the Client ID and Client Secret",
                "Set environment variables:",
                "  export GOOGLE_CLIENT_ID='your-client-id'",
                "  export GOOGLE_CLIENT_SECRET='your-client-secret'"
            ],
            'env_vars': {
                'GOOGLE_CLIENT_ID': 'Your Google OAuth Client ID',
                'GOOGLE_CLIENT_SECRET': 'Your Google OAuth Client Secret'
            }
        }
