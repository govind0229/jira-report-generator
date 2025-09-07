"""
Secure Credential Manager for JIRA Report Generator
Handles encrypted storage and retrieval of user credentials
"""

import os
import json
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from datetime import datetime, timedelta


class CredentialManager:
    def __init__(self, storage_dir="config"):
        """Initialize credential manager with secure storage directory"""
        self.storage_dir = storage_dir
        self.credentials_file = os.path.join(storage_dir, "credentials.enc")
        self.master_key_file = os.path.join(storage_dir, "master.key")
        
        # Ensure storage directory exists
        os.makedirs(storage_dir, exist_ok=True)
        
        # Initialize encryption key
        self._init_encryption_key()
    
    def _init_encryption_key(self):
        """Initialize or load encryption key"""
        if os.path.exists(self.master_key_file):
            # Load existing key
            with open(self.master_key_file, 'rb') as f:
                self._master_key = f.read()
        else:
            # Generate new master key
            self._master_key = Fernet.generate_key()
            with open(self.master_key_file, 'wb') as f:
                f.write(self._master_key)
            # Set restrictive permissions
            os.chmod(self.master_key_file, 0o600)
        
        self._cipher_suite = Fernet(self._master_key)
    
    def _derive_user_key(self, user_id, password=None):
        """Derive user-specific encryption key"""
        if password:
            # Use password-based key derivation
            salt = user_id.encode()[:16].ljust(16, b'0')
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            return Fernet(key)
        else:
            # Use master key for automatic login
            return self._cipher_suite
    
    def save_credentials(self, user_id, jira_url, email, api_token, save_password=False, password=None):
        """Save encrypted credentials for a user"""
        try:
            # Load existing credentials
            all_credentials = self._load_all_credentials()
            
            # Prepare credential data
            credential_data = {
                'jira_url': jira_url,
                'email': email,
                'api_token': api_token,
                'created_at': datetime.now().isoformat(),
                'last_used': datetime.now().isoformat(),
                'auto_login': not save_password  # Auto-login if no password set
            }
            
            # Choose encryption method
            if save_password and password:
                # Encrypt with user password
                cipher = self._derive_user_key(user_id, password)
                credential_data['encrypted_with_password'] = True
            else:
                # Encrypt with master key for auto-login
                cipher = self._cipher_suite
                credential_data['encrypted_with_password'] = False
            
            # Encrypt the credential data
            encrypted_data = cipher.encrypt(json.dumps(credential_data).encode())
            
            # Store in user's credentials
            all_credentials[user_id] = {
                'encrypted_data': base64.b64encode(encrypted_data).decode(),
                'user_hash': hashlib.sha256(user_id.encode()).hexdigest()[:16],
                'has_password': save_password,
                'created_at': datetime.now().isoformat()
            }
            
            # Save to file
            self._save_all_credentials(all_credentials)
            
            return {
                'success': True,
                'message': 'Credentials saved securely',
                'auto_login_enabled': not save_password
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to save credentials: {str(e)}'
            }
    
    def load_credentials(self, user_id, password=None):
        """Load and decrypt credentials for a user"""
        try:
            all_credentials = self._load_all_credentials()
            
            if user_id not in all_credentials:
                return {
                    'success': False,
                    'error': 'No saved credentials found for this user'
                }
            
            user_creds = all_credentials[user_id]
            encrypted_data = base64.b64decode(user_creds['encrypted_data'])
            
            # Choose decryption method
            if user_creds.get('has_password', False):
                if not password:
                    return {
                        'success': False,
                        'error': 'Password required to decrypt credentials',
                        'requires_password': True
                    }
                cipher = self._derive_user_key(user_id, password)
            else:
                cipher = self._cipher_suite
            
            # Decrypt credentials
            decrypted_data = cipher.decrypt(encrypted_data)
            credentials = json.loads(decrypted_data.decode())
            
            # Update last used time
            credentials['last_used'] = datetime.now().isoformat()
            self._update_last_used(user_id, credentials, cipher)
            
            return {
                'success': True,
                'credentials': {
                    'jira_url': credentials['jira_url'],
                    'email': credentials['email'],
                    'api_token': credentials['api_token']
                },
                'last_used': credentials.get('last_used'),
                'auto_login': credentials.get('auto_login', False)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to load credentials: {str(e)}'
            }
    
    def list_saved_users(self):
        """List all users with saved credentials (without exposing sensitive data)"""
        try:
            all_credentials = self._load_all_credentials()
            users = []
            
            for user_id, data in all_credentials.items():
                # Try to decrypt to get basic info (only for auto-login accounts)
                if not data.get('has_password', False):
                    try:
                        encrypted_data = base64.b64decode(data['encrypted_data'])
                        decrypted_data = self._cipher_suite.decrypt(encrypted_data)
                        credentials = json.loads(decrypted_data.decode())
                        
                        users.append({
                            'user_id': user_id,
                            'email': credentials.get('email', 'Unknown'),
                            'jira_url': credentials.get('jira_url', 'Unknown'),
                            'last_used': credentials.get('last_used'),
                            'auto_login': True,
                            'created_at': data.get('created_at')
                        })
                    except Exception:
                        # Skip corrupted entries
                        continue
                else:
                    # Password-protected account
                    users.append({
                        'user_id': user_id,
                        'email': 'Protected',
                        'jira_url': 'Protected',
                        'last_used': None,
                        'auto_login': False,
                        'created_at': data.get('created_at')
                    })
            
            return {
                'success': True,
                'users': users
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to list users: {str(e)}',
                'users': []
            }
    
    def delete_credentials(self, user_id):
        """Delete saved credentials for a user"""
        try:
            all_credentials = self._load_all_credentials()
            
            if user_id in all_credentials:
                del all_credentials[user_id]
                self._save_all_credentials(all_credentials)
                return {
                    'success': True,
                    'message': 'Credentials deleted successfully'
                }
            else:
                return {
                    'success': False,
                    'error': 'No credentials found for this user'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to delete credentials: {str(e)}'
            }
    
    def _load_all_credentials(self):
        """Load all encrypted credentials from file"""
        if os.path.exists(self.credentials_file):
            try:
                with open(self.credentials_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_all_credentials(self, credentials):
        """Save all credentials to encrypted file"""
        with open(self.credentials_file, 'w') as f:
            json.dump(credentials, f, indent=2)
        # Set restrictive permissions
        os.chmod(self.credentials_file, 0o600)
    
    def _update_last_used(self, user_id, credentials, cipher):
        """Update last used timestamp for user"""
        try:
            all_credentials = self._load_all_credentials()
            if user_id in all_credentials:
                # Re-encrypt with updated timestamp
                encrypted_data = cipher.encrypt(json.dumps(credentials).encode())
                all_credentials[user_id]['encrypted_data'] = base64.b64encode(encrypted_data).decode()
                self._save_all_credentials(all_credentials)
        except Exception:
            pass  # Ignore errors in updating last used time
    
    def cleanup_old_credentials(self, days_old=90):
        """Clean up credentials older than specified days"""
        try:
            all_credentials = self._load_all_credentials()
            cutoff_date = datetime.now() - timedelta(days=days_old)
            
            to_delete = []
            for user_id, data in all_credentials.items():
                created_at = datetime.fromisoformat(data.get('created_at', '1900-01-01'))
                if created_at < cutoff_date:
                    to_delete.append(user_id)
            
            for user_id in to_delete:
                del all_credentials[user_id]
            
            if to_delete:
                self._save_all_credentials(all_credentials)
            
            return {
                'success': True,
                'deleted_count': len(to_delete),
                'message': f'Cleaned up {len(to_delete)} old credential entries'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to cleanup credentials: {str(e)}'
            }
