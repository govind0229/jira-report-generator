"""
OAuth-enabled JIRA API client for fetching ticket data and user information.
"""

import requests
from datetime import datetime, timedelta
from src.security import CredentialManager
from src.oauth_auth import JiraOAuthManager

# Constants
DATETIME_FORMAT = '%Y-%m-%dT%H:%M:%S'


class JiraOAuthClient:
    def __init__(self):
        self.jira = None
        self.base_url = None
        self.oauth_manager = JiraOAuthManager()
        self.session = None
        self._connect()
    
    def _connect(self):
        """Connect to JIRA using OAuth authentication"""
        try:
            if not self.oauth_manager.is_configured():
                raise ConnectionError("OAuth not configured. Please run setup_oauth.py first.")
            
            if not self.oauth_manager.is_authenticated():
                raise ConnectionError("User not authenticated. Please login through the web interface.")
            
            # Get authenticated session
            self.session = self.oauth_manager.get_authenticated_session()
            self.base_url = self.oauth_manager.config['jira_base_url']
            
            # Test connection
            response = self.session.get(f"{self.base_url}/rest/api/3/serverInfo")
            response.raise_for_status()
            
            server_info = response.json()
            print(f"Connected to JIRA: {server_info.get('serverTitle', 'Unknown')}")
            
        except Exception as e:
            raise ConnectionError(f"Failed to connect to JIRA: {e}")
    
    def _make_request(self, endpoint, params=None):
        """Make authenticated API request to JIRA"""
        if not self.session:
            self._connect()
        
        url = f"{self.base_url}/rest/api/3/{endpoint}"
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            raise
    
    def get_users(self, project_key=None):
        """Get list of JIRA users"""
        try:
            if project_key:
                # Get users assignable to project
                endpoint = "user/assignable/search"
                params = {"project": project_key, "maxResults": 50}
            else:
                # Get users with permissions
                endpoint = "users/search"
                params = {"maxResults": 50}
            
            users_data = self._make_request(endpoint, params)
            
            user_list = []
            # Handle both single user object and list of users
            users = users_data if isinstance(users_data, list) else [users_data]
            
            for user in users:
                user_info = {
                    'accountId': user.get('accountId', ''),
                    'displayName': user.get('displayName', ''),
                    'emailAddress': user.get('emailAddress', 'N/A'),
                    'active': user.get('active', True)
                }
                if user_info['displayName']:  # Only add users with names
                    user_list.append(user_info)
            
            return user_list
            
        except Exception as e:
            print(f"Error fetching users: {e}")
            return []
    
    def get_projects(self):
        """Get list of JIRA projects"""
        try:
            projects_data = self._make_request("project")
            
            project_list = []
            for project in projects_data:
                project_info = {
                    'key': project.get('key', ''),
                    'name': project.get('name', ''),
                    'projectTypeKey': project.get('projectTypeKey', 'unknown')
                }
                project_list.append(project_info)
            
            return project_list
            
        except Exception as e:
            print(f"Error fetching projects: {e}")
            return []
    
    def get_tickets_by_date_range(self, start_date, end_date, assignee=None, project_key=None):
        """Get tickets within date range"""
        try:
            # Format dates for JQL
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            # Build JQL query
            jql_parts = [f"created >= '{start_str}' AND created <= '{end_str}'"]
            
            if assignee:
                jql_parts.append(f"assignee = '{assignee}'")
            
            if project_key:
                jql_parts.append(f"project = '{project_key}'")
            
            jql = " AND ".join(jql_parts)
            
            # Search tickets using REST API
            search_data = self._make_request("search", {
                "jql": jql,
                "maxResults": 1000,
                "fields": [
                    "summary", "status", "priority", "assignee", "reporter",
                    "created", "updated", "project", "issuetype", "resolution",
                    "resolutiondate", "customfield_10016"  # Story points
                ]
            })
            
            return self._process_issues(search_data.get('issues', []))
        
        except Exception as e:
            print(f"Error fetching tickets: {e}")
            return []
    
    def get_tickets_by_updated_date(self, start_date, end_date, assignee=None, project_key=None):
        """Get tickets updated within date range"""
        try:
            # Format dates for JQL
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            # Build JQL query
            jql_parts = [f"updated >= '{start_str}' AND updated <= '{end_str}'"]
            
            if assignee:
                jql_parts.append(f"assignee = '{assignee}'")
            
            if project_key:
                jql_parts.append(f"project = '{project_key}'")
            
            jql = " AND ".join(jql_parts)
            
            # Search tickets using REST API
            search_data = self._make_request("search", {
                "jql": jql,
                "maxResults": 1000,
                "fields": [
                    "summary", "status", "priority", "assignee", "reporter",
                    "created", "updated", "project", "issuetype", "resolution",
                    "resolutiondate", "customfield_10016"  # Story points
                ]
            })
            
            return self._process_issues(search_data.get('issues', []))
        
        except Exception as e:
            print(f"Error fetching updated tickets: {e}")
            return []
    
    def _process_issues(self, issues):
        """Process JIRA issues into structured data"""
        processed_issues = []
        
        for issue in issues:
            try:
                fields = issue.get('fields', {})
                
                issue_data = {
                    'key': issue.get('key', ''),
                    'summary': fields.get('summary', ''),
                    'status': fields.get('status', {}).get('name', 'Unknown'),
                    'priority': fields.get('priority', {}).get('name', 'None') if fields.get('priority') else 'None',
                    'assignee': fields.get('assignee', {}).get('displayName', 'Unassigned') if fields.get('assignee') else 'Unassigned',
                    'assignee_id': fields.get('assignee', {}).get('accountId') if fields.get('assignee') else None,
                    'reporter': fields.get('reporter', {}).get('displayName', 'Unknown') if fields.get('reporter') else 'Unknown',
                    'created': self._parse_datetime(fields.get('created', '')),
                    'updated': self._parse_datetime(fields.get('updated', '')),
                    'project': fields.get('project', {}).get('key', ''),
                    'project_name': fields.get('project', {}).get('name', ''),
                    'issue_type': fields.get('issuetype', {}).get('name', ''),
                    'resolution': fields.get('resolution', {}).get('name', 'Unresolved') if fields.get('resolution') else 'Unresolved',
                    'resolution_date': None,
                    'time_in_status': {},
                    'story_points': fields.get('customfield_10016'),  # Common story points field
                }
                
                # Get resolution date
                if fields.get('resolutiondate'):
                    issue_data['resolution_date'] = self._parse_datetime(fields.get('resolutiondate'))
                
                # Note: For detailed status history, we'd need additional API calls
                # For now, we'll skip this to keep the implementation simple
                issue_data['time_in_status'] = {}
                
                processed_issues.append(issue_data)
                
            except Exception as e:
                print(f"Error processing issue {issue.get('key', 'unknown')}: {e}")
                continue
        
        return processed_issues
    
    def _parse_datetime(self, date_string):
        """Parse datetime string from JIRA"""
        if not date_string:
            return None
        try:
            # Handle different datetime formats
            if 'T' in date_string:
                # Remove timezone info for parsing
                date_part = date_string.split('+')[0].split('-')[0:3]
                time_part = date_string.split('T')[1].split('+')[0].split('.')[0]
                clean_date = f"{'-'.join(date_part)}T{time_part}"
                return datetime.strptime(clean_date[:19], DATETIME_FORMAT)
            return None
        except (ValueError, TypeError, IndexError):
            return None
    
    def get_weekly_data(self, week_offset=0, assignee=None, project_key=None):
        """Get data for a specific week (0 = current week, -1 = last week, etc.)"""
        today = datetime.now()
        days_since_monday = today.weekday()
        
        # Calculate start of the target week
        week_start = today - timedelta(days=days_since_monday) + timedelta(weeks=week_offset)
        week_end = week_start + timedelta(days=6)
        
        # Reset time to start/end of day
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_end.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        return {
            'created': self.get_tickets_by_date_range(week_start, week_end, assignee, project_key),
            'updated': self.get_tickets_by_updated_date(week_start, week_end, assignee, project_key),
            'week_start': week_start,
            'week_end': week_end
        }


# For backward compatibility, create an alias
JiraClient = JiraOAuthClient
