"""
Security module for encrypting and decrypting JIRA credentials.
"""

import os
import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import getpass


class CredentialManager:
    def __init__(self, credentials_file='config/credentials.enc'):
        self.credentials_file = credentials_file
        self.key_file = 'config/.key'
        
    def _generate_key_from_password(self, password):
        """Generate encryption key from password"""
        password = password.encode()
        salt = b'jira_report_salt'  # In production, use random salt
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def _get_or_create_key(self):
        """Get encryption key from file or create new one"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            # Create new key with user password
            password = getpass.getpass("Set master password for credential encryption: ")
            key = self._generate_key_from_password(password)
            
            # Ensure config directory exists
            os.makedirs(os.path.dirname(self.key_file), exist_ok=True)
            
            with open(self.key_file, 'wb') as f:
                f.write(key)
            
            # Set restrictive permissions
            os.chmod(self.key_file, 0o600)
            return key
    
    def encrypt_credentials(self, credentials):
        """Encrypt and store credentials"""
        key = self._get_or_create_key()
        fernet = Fernet(key)
        
        # Convert credentials to JSON and encrypt
        credentials_json = json.dumps(credentials)
        encrypted_data = fernet.encrypt(credentials_json.encode())
        
        # Ensure config directory exists
        os.makedirs(os.path.dirname(self.credentials_file), exist_ok=True)
        
        # Store encrypted credentials
        with open(self.credentials_file, 'wb') as f:
            f.write(encrypted_data)
        
        # Set restrictive permissions
        os.chmod(self.credentials_file, 0o600)
        print("Credentials encrypted and stored successfully!")
    
    def decrypt_credentials(self):
        """Decrypt and return credentials"""
        if not os.path.exists(self.credentials_file):
            raise FileNotFoundError("Encrypted credentials file not found. Run setup_credentials.py first.")
        
        if not os.path.exists(self.key_file):
            # Try to recreate key with password
            password = getpass.getpass("Enter master password: ")
            key = self._generate_key_from_password(password)
        else:
            with open(self.key_file, 'rb') as f:
                key = f.read()
        
        fernet = Fernet(key)
        
        try:
            with open(self.credentials_file, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt and parse JSON
            decrypted_data = fernet.decrypt(encrypted_data)
            credentials = json.loads(decrypted_data.decode())
            return credentials
        
        except Exception as e:
            raise ValueError(f"Failed to decrypt credentials. Wrong password? Error: {e}")
    
    def update_credentials(self, new_credentials):
        """Update existing credentials"""
        self.encrypt_credentials(new_credentials)
    
    def credentials_exist(self):
        """Check if encrypted credentials file exists"""
        return os.path.exists(self.credentials_file)


def validate_jira_connection(server, username, token):
    """Validate JIRA connection with provided credentials"""
    try:
        from atlassian import Jira
        jira = Jira(url=server, username=username, password=token)
        # Test connection by getting server info
        server_info = jira.server_info()
        return True, f"Connected to JIRA: {server_info.get('serverTitle', 'Unknown')}"
    except Exception as e:
        return False, f"Connection failed: {str(e)}"
