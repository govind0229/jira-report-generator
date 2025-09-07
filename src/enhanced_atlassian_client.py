"""
Enhanced Atlassian Authentication with detailed debugging
Helps troubleshoot login issues with clear error messages
"""

import requests
from requests.auth import HTTPBasicAuth
import json
import re


class EnhancedAtlassianClient:
    def __init__(self):
        self.base_url = None
        self.auth = None
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    
    def validate_url(self, jira_url):
        """Validate and clean JIRA URL"""
        if not jira_url:
            return None, "JIRA URL is required"
        
        # Remove whitespace
        jira_url = jira_url.strip()
        
        # Handle different URL formats
        if jira_url.startswith('http://') or jira_url.startswith('https://'):
            # Full URL provided
            url = jira_url
        else:
            # Add https if not provided
            if '.' in jira_url and not jira_url.startswith('http'):
                url = 'https://' + jira_url
            else:
                return None, "Invalid URL format. Use: company.atlassian.net"
        
        # Ensure it ends with .atlassian.net for cloud instances
        if '.atlassian.net' not in url and 'atlassian.com' not in url:
            if not url.endswith('/'):
                url += '.atlassian.net'
            else:
                url = url[:-1] + '.atlassian.net'
        
        # Remove trailing slash
        url = url.rstrip('/')
        
        return url, None
    
    def validate_email(self, email):
        """Validate email format"""
        if not email:
            return False, "Email is required"
        
        email = email.strip()
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            return False, "Invalid email format"
        
        return True, None
    
    def validate_token(self, token):
        """Validate API token format"""
        if not token:
            return False, "API token is required"
        
        token = token.strip()
        
        # Basic token format check
        if len(token) < 10:
            return False, "API token appears too short"
        
        # Check for common mistakes
        if token.startswith('Bearer '):
            return False, "Remove 'Bearer ' prefix from token"
        
        if ' ' in token:
            return False, "API token should not contain spaces"
        
        return True, None
    
    def configure_credentials(self, jira_url, email, api_token):
        """Configure client credentials without testing connection"""
        url, url_error = self.validate_url(jira_url)
        if url_error:
            raise ValueError(f"URL Error: {url_error}")
        
        email_valid, email_error = self.validate_email(email)
        if not email_valid:
            raise ValueError(f"Email Error: {email_error}")
        
        token_valid, token_error = self.validate_token(api_token)
        if not token_valid:
            raise ValueError(f"Token Error: {token_error}")
        
        # Store credentials
        self.base_url = url
        self.auth = HTTPBasicAuth(email.strip(), api_token.strip())
        
        return True

    def test_connection(self, jira_url, email, api_token):
        """Test connection with detailed error reporting"""
        # Validate inputs
        url, url_error = self.validate_url(jira_url)
        if url_error:
            return {'success': False, 'error': f"URL Error: {url_error}"}
        
        email_valid, email_error = self.validate_email(email)
        if not email_valid:
            return {'success': False, 'error': f"Email Error: {email_error}"}
        
        token_valid, token_error = self.validate_token(api_token)
        if not token_valid:
            return {'success': False, 'error': f"Token Error: {token_error}"}
        
        # Store for actual authentication
        self.base_url = url
        self.auth = HTTPBasicAuth(email.strip(), api_token.strip())
        
        try:
            # Test basic connectivity first
            test_url = f"{self.base_url}/rest/api/3/serverInfo"
            
            response = self.session.get(
                test_url,
                auth=self.auth,
                timeout=15
            )
            
            if response.status_code == 200:
                server_info = response.json()
                
                # Test user authentication
                user_url = f"{self.base_url}/rest/api/3/myself"
                user_response = self.session.get(
                    user_url,
                    auth=self.auth,
                    timeout=10
                )
                
                if user_response.status_code == 200:
                    user_info = user_response.json()
                    return {
                        'success': True,
                        'message': 'Authentication successful!',
                        'server_info': {
                            'version': server_info.get('version', 'Unknown'),
                            'deployment_type': server_info.get('deploymentType', 'Unknown')
                        },
                        'user': {
                            'displayName': user_info.get('displayName'),
                            'emailAddress': user_info.get('emailAddress'),
                            'accountId': user_info.get('accountId'),
                            'accountType': user_info.get('accountType', 'Unknown')
                        }
                    }
                else:
                    return self._handle_auth_error(user_response)
            
            else:
                return self._handle_connection_error(response)
                
        except requests.exceptions.ConnectTimeout:
            return {
                'success': False,
                'error': 'Connection timeout. Check your JIRA URL and internet connection.'
            }
        except requests.exceptions.ConnectionError as e:
            if 'Name or service not known' in str(e):
                return {
                    'success': False,
                    'error': f'Cannot resolve JIRA URL: {self.base_url}. Check the URL format.'
                }
            return {
                'success': False,
                'error': f'Connection error: {str(e)}'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Request error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def _handle_auth_error(self, response):
        """Handle authentication-specific errors"""
        if response.status_code == 401:
            return {
                'success': False,
                'error': 'Authentication failed. Please check:\n' +
                        '• Email address is correct\n' +
                        '• API token is valid and not expired\n' +
                        '• Account has access to JIRA'
            }
        elif response.status_code == 403:
            return {
                'success': False,
                'error': 'Access forbidden. Your account may not have permission to access JIRA REST API.'
            }
        else:
            try:
                error_data = response.json()
                error_msg = error_data.get('message', 'Unknown authentication error')
            except:
                error_msg = f'HTTP {response.status_code}: Authentication failed'
            
            return {
                'success': False,
                'error': f'Authentication error: {error_msg}'
            }
    
    def _handle_connection_error(self, response):
        """Handle connection-specific errors"""
        if response.status_code == 404:
            return {
                'success': False,
                'error': f'JIRA instance not found at {self.base_url}. Please check the URL.'
            }
        elif response.status_code >= 500:
            return {
                'success': False,
                'error': f'JIRA server error ({response.status_code}). The server may be down.'
            }
        else:
            return {
                'success': False,
                'error': f'Connection failed with HTTP {response.status_code}'
            }
    
    def authenticate(self, jira_url, email, api_token):
        """Main authentication method - simplified wrapper"""
        return self.test_connection(jira_url, email, api_token)
    
    def get_projects(self):
        """Get list of projects with error handling"""
        try:
            response = self.session.get(
                f"{self.base_url}/rest/api/3/project",
                auth=self.auth,
                timeout=10
            )
            
            if response.status_code == 200:
                projects = response.json()
                return [
                    {
                        'key': project['key'],
                        'name': project['name'],
                        'id': project['id']
                    }
                    for project in projects
                ]
            return []
        except Exception:
            return []
    
    def get_users(self):
        """Get list of users in the instance with enhanced error handling"""
        try:
            # Try multiple endpoints for user discovery
            user_endpoints = [
                f"{self.base_url}/rest/api/3/users/search?maxResults=100",
                f"{self.base_url}/rest/api/3/user/search?maxResults=100",
                f"{self.base_url}/rest/api/3/users?maxResults=100"
            ]
            
            for endpoint in user_endpoints:
                try:
                    response = self.session.get(
                        endpoint,
                        auth=self.auth,
                        timeout=15
                    )
                    
                    if response.status_code == 200:
                        users_data = response.json()
                        
                        # Handle different response formats
                        if isinstance(users_data, list):
                            users = users_data
                        elif isinstance(users_data, dict) and 'values' in users_data:
                            users = users_data['values']
                        else:
                            continue  # Try next endpoint
                        
                        # Extract user information
                        user_list = []
                        for user in users:
                            if user.get('active', True):  # Only active users
                                user_info = {
                                    'accountId': user.get('accountId', ''),
                                    'displayName': user.get('displayName', 'Unknown User'),
                                    'emailAddress': user.get('emailAddress', ''),
                                    'accountType': user.get('accountType', 'atlassian')
                                }
                                
                                # Skip if essential info is missing
                                if user_info['accountId'] and user_info['displayName']:
                                    user_list.append(user_info)
                        
                        # If we got users, return them
                        if user_list:
                            return user_list[:50]  # Limit to 50 users for performance
                    
                except Exception:
                    continue  # Try next endpoint
            
            # If all endpoints fail, try to get users from recent issues
            return self._get_users_from_issues()
            
        except Exception:
            # Fallback: return empty list
            return []
    
    def _get_users_from_issues(self):
        """Fallback method to get users from recent issues"""
        try:
            # Search for recent issues to extract user information
            response = self.session.get(
                f"{self.base_url}/rest/api/3/search",
                auth=self.auth,
                params={
                    'jql': 'created >= -30d',
                    'maxResults': 100,
                    'fields': 'assignee,creator,reporter'
                },
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                users_dict = {}
                
                for issue in data.get('issues', []):
                    fields = issue.get('fields', {})
                    
                    # Extract users from different fields
                    for field_name in ['assignee', 'creator', 'reporter']:
                        user = fields.get(field_name)
                        if user and user.get('accountId'):
                            account_id = user['accountId']
                            if account_id not in users_dict:
                                users_dict[account_id] = {
                                    'accountId': account_id,
                                    'displayName': user.get('displayName', 'Unknown User'),
                                    'emailAddress': user.get('emailAddress', ''),
                                    'accountType': user.get('accountType', 'atlassian')
                                }
                
                return list(users_dict.values())[:30]  # Limit to 30 users
            
            return []
            
        except Exception:
            return []
    
    def search_issues(self, jql="", max_results=100):
        """Search issues with enhanced error handling"""
        try:
            params = {
                'jql': jql or 'created >= -7d',
                'maxResults': max_results,
                'fields': [
                    'summary', 'status', 'assignee', 'creator', 'priority',
                    'created', 'updated', 'resolutiondate', 'project',
                    'issuetype', 'timetracking', 'components', 'labels'
                ]
            }
            
            response = self.session.get(
                f"{self.base_url}/rest/api/3/search",
                auth=self.auth,
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                issues = []
                
                for issue in data.get('issues', []):
                    fields = issue.get('fields', {})
                    
                    # Safe extraction with defaults
                    assignee = fields.get('assignee')
                    assignee_name = assignee.get('displayName') if assignee else 'Unassigned'
                    
                    creator = fields.get('creator', {})
                    creator_name = creator.get('displayName', 'Unknown')
                    
                    status = fields.get('status', {})
                    status_name = status.get('name', 'Unknown')
                    
                    priority = fields.get('priority')
                    priority_name = priority.get('name') if priority else 'None'
                    
                    project = fields.get('project', {})
                    project_key = project.get('key', 'Unknown')
                    
                    issues.append({
                        'key': issue['key'],
                        'summary': fields.get('summary', ''),
                        'status': status_name,
                        'assignee': assignee_name,
                        'creator': creator_name,
                        'priority': priority_name,
                        'project': project_key,
                        'created': fields.get('created'),
                        'updated': fields.get('updated'),
                        'resolutiondate': fields.get('resolutiondate'),
                        'issuetype': fields.get('issuetype', {}).get('name', 'Unknown')
                    })
                
                return {
                    'success': True,
                    'issues': issues,
                    'total': data.get('total', 0)
                }
            else:
                return {
                    'success': False,
                    'error': f'Search failed: HTTP {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Search error: {str(e)}'
            }
    
    def get_user_activity(self, date_from=None, date_to=None, users=None):
        """Get user activity for specified date range"""
        
        # Build JQL query
        jql_parts = []
        
        if date_from:
            jql_parts.append(f'created >= "{date_from}"')
        if date_to:
            jql_parts.append(f'created <= "{date_to}"')
        
        if users:
            user_filter = ' OR '.join([f'assignee in ("{user}")' for user in users])
            jql_parts.append(f'({user_filter})')
        
        jql = ' AND '.join(jql_parts) if jql_parts else 'created >= -7d'
        
        return self.search_issues(jql, max_results=1000)
