"""
Simple Atlassian Web Login Client
Direct authentication with Atlassian without OAuth setup complexity
"""

import requests
import base64
from requests.auth import HTTPBasicAuth
import json


class SimpleAtlassianClient:
    def __init__(self):
        self.base_url = None
        self.auth = None
        self.session = requests.Session()
    
    def authenticate(self, jira_url, email, api_token):
        """
        Authenticate with Atlassian using email and API token
        """
        try:
            # Clean up URL
            if not jira_url.startswith('http'):
                jira_url = 'https://' + jira_url
            if not jira_url.endswith('.atlassian.net'):
                if not jira_url.endswith('/'):
                    jira_url += '.atlassian.net'
                else:
                    jira_url = jira_url[:-1] + '.atlassian.net'
            
            self.base_url = jira_url
            self.auth = HTTPBasicAuth(email, api_token)
            
            # Test authentication
            response = self.session.get(
                f"{self.base_url}/rest/api/3/myself",
                auth=self.auth,
                timeout=10
            )
            
            if response.status_code == 200:
                user_info = response.json()
                return {
                    'success': True,
                    'user': {
                        'displayName': user_info.get('displayName'),
                        'emailAddress': user_info.get('emailAddress'),
                        'accountId': user_info.get('accountId')
                    }
                }
            else:
                return {
                    'success': False,
                    'error': f'Authentication failed: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Connection error: {str(e)}'
            }
    
    def get_projects(self):
        """Get list of available projects"""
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
        except:
            return []
    
    def get_users(self):
        """Get list of users in the instance"""
        try:
            response = self.session.get(
                f"{self.base_url}/rest/api/3/users/search",
                auth=self.auth,
                params={'maxResults': 100},
                timeout=10
            )
            
            if response.status_code == 200:
                users = response.json()
                return [
                    {
                        'accountId': user['accountId'],
                        'displayName': user['displayName'],
                        'emailAddress': user.get('emailAddress', '')
                    }
                    for user in users if user.get('active', True)
                ]
            return []
        except:
            return []
    
    def search_issues(self, jql="", max_results=100):
        """Search for issues using JQL"""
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
                    
                    # Extract assignee info
                    assignee = fields.get('assignee')
                    assignee_name = assignee.get('displayName') if assignee else 'Unassigned'
                    
                    # Extract creator info
                    creator = fields.get('creator', {})
                    creator_name = creator.get('displayName', 'Unknown')
                    
                    # Extract status
                    status = fields.get('status', {})
                    status_name = status.get('name', 'Unknown')
                    
                    # Extract priority
                    priority = fields.get('priority')
                    priority_name = priority.get('name') if priority else 'None'
                    
                    # Extract project info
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
                    'error': f'Search failed: {response.status_code}'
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
            user_filter = ' OR '.join([f'assignee = "{user}"' for user in users])
            jql_parts.append(f'({user_filter})')
        
        jql = ' AND '.join(jql_parts) if jql_parts else 'created >= -7d'
        
        return self.search_issues(jql, max_results=1000)
