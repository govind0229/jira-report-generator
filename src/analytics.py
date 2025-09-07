"""
Ticket Analytics for JIRA report generation
Processes ticket data and generates performance metrics
"""

from datetime import datetime, timedelta
from collections import defaultdict, Counter
import pandas as pd
import pandas as pd


class TicketAnalytics:
    def __init__(self):
        self.tickets = []
        self.raw_data = []
        
    def load_ticket_data(self, issues):
        """Load ticket data from JIRA issues with robust error handling"""
        self.raw_data = issues
        self.tickets = []
        
        if not issues:
            print("Warning: No issues provided to analytics")
            return
        
        print(f"Loading {len(issues)} issues for analysis...")
        
        for i, issue in enumerate(issues):
            try:
                # Handle both raw JIRA format and preprocessed format
                if isinstance(issue, dict):
                    # Check if this is raw JIRA format (has 'fields' key)
                    if 'fields' in issue:
                        fields = issue.get('fields', {})
                        key = issue.get('key', f'UNKNOWN-{i}')
                        
                        # Extract from fields
                        summary = fields.get('summary', 'No Summary')
                        
                        # Handle status (can be object or string)
                        status_obj = fields.get('status', {})
                        if isinstance(status_obj, dict):
                            status = status_obj.get('name', 'Unknown')
                        else:
                            status = str(status_obj) if status_obj else 'Unknown'
                        
                        # Handle assignee (can be object or string)
                        assignee_obj = fields.get('assignee')
                        if isinstance(assignee_obj, dict):
                            assignee = assignee_obj.get('displayName', 'Unassigned')
                        elif assignee_obj:
                            assignee = str(assignee_obj)
                        else:
                            assignee = 'Unassigned'
                        
                        # Handle creator
                        creator_obj = fields.get('creator', {})
                        if isinstance(creator_obj, dict):
                            creator = creator_obj.get('displayName', 'Unknown')
                        else:
                            creator = str(creator_obj) if creator_obj else 'Unknown'
                        
                        # Handle priority
                        priority_obj = fields.get('priority')
                        if isinstance(priority_obj, dict):
                            priority = priority_obj.get('name', 'None')
                        else:
                            priority = str(priority_obj) if priority_obj else 'None'
                        
                        # Handle project
                        project_obj = fields.get('project', {})
                        if isinstance(project_obj, dict):
                            project = project_obj.get('key', 'Unknown')
                        else:
                            project = str(project_obj) if project_obj else 'Unknown'
                        
                        # Handle issue type
                        issuetype_obj = fields.get('issuetype', {})
                        if isinstance(issuetype_obj, dict):
                            issue_type = issuetype_obj.get('name', 'Unknown')
                        else:
                            issue_type = str(issuetype_obj) if issuetype_obj else 'Unknown'
                        
                        # Date fields
                        created = fields.get('created')
                        updated = fields.get('updated')
                        resolved = fields.get('resolutiondate')
                        
                    else:
                        # Preprocessed format (already flattened)
                        key = issue.get('key', f'UNKNOWN-{i}')
                        summary = issue.get('summary', 'No Summary')
                        status = issue.get('status', 'Unknown')
                        assignee = issue.get('assignee', 'Unassigned')
                        creator = issue.get('creator', 'Unknown')
                        priority = issue.get('priority', 'None')
                        project = issue.get('project', 'Unknown')
                        issue_type = issue.get('issuetype', 'Unknown')
                        created = issue.get('created')
                        updated = issue.get('updated')
                        resolved = issue.get('resolutiondate')
                    
                    # Parse dates
                    created_date = self._parse_date(created)
                    updated_date = self._parse_date(updated)
                    resolved_date = self._parse_date(resolved)
                    
                    ticket = {
                        'key': key,
                        'summary': summary,
                        'status': status,
                        'assignee': assignee,
                        'creator': creator,
                        'priority': priority,
                        'project': project,
                        'issue_type': issue_type,
                        'created_date': created_date,
                        'updated_date': updated_date,
                        'resolved_date': resolved_date,
                        'resolution_days': self._calculate_resolution_days(created_date, resolved_date),
                        'is_resolved': self._is_ticket_resolved(status, resolved_date)
                    }
                    
                    self.tickets.append(ticket)
                    
                else:
                    print(f"Warning: Issue {i} is not a dictionary: {type(issue)}")
                    continue
                    
            except Exception as e:
                print(f"Error processing issue {i}: {str(e)}")
                print(f"Issue data: {issue}")
                continue
        
        print(f"Successfully loaded {len(self.tickets)} tickets for analysis")
        
        # Debug resolution data
        resolved_tickets = [t for t in self.tickets if t['is_resolved']]
        print(f"DEBUG: Found {len(resolved_tickets)} resolved tickets (by status or date)")
        for ticket in resolved_tickets:
            print(f"DEBUG: Resolved ticket {ticket['key']}: status={ticket['status']}, resolved_date={ticket['resolved_date']}, days={ticket['resolution_days']}")
        
        # Also check tickets with actual resolution dates
        date_resolved_tickets = [t for t in self.tickets if t['resolved_date']]
        print(f"DEBUG: Found {len(date_resolved_tickets)} tickets with actual resolution dates")
    
    def _parse_date(self, date_str):
        """Parse ISO date string to datetime object"""
        if not date_str:
            return None
        try:
            # Handle ISO format with timezone
            if 'T' in date_str:
                date_str = date_str.split('T')[0]
            return datetime.strptime(date_str, '%Y-%m-%d')
        except Exception:
            return None
    
    def _calculate_resolution_days(self, created_date, resolved_date):
        """Calculate resolution time in days"""
        if not created_date or not resolved_date:
            return None
        return (resolved_date - created_date).days
    
    def _is_ticket_resolved(self, status, resolved_date):
        """Determine if a ticket is resolved based on status and resolution date"""
        # Consider resolved if either has resolution date OR status indicates completion
        resolved_statuses = ['Done', 'Resolved', 'Closed', 'Complete', 'Completed', 'Fixed']
        return resolved_date is not None or status in resolved_statuses
    
    def generate_team_summary(self):
        """Generate overall team performance summary"""
        if not self.tickets:
            return {}
        
        total_tickets = len(self.tickets)
        resolved_tickets = len([t for t in self.tickets if t['is_resolved']])
        open_tickets = total_tickets - resolved_tickets
        
        # Status distribution
        status_counts = Counter([t['status'] for t in self.tickets])
        
        # Priority distribution
        priority_counts = Counter([t['priority'] for t in self.tickets])
        
        # Average resolution time
        resolution_times = [t['resolution_days'] for t in self.tickets if t['resolution_days']]
        avg_resolution = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        # Project distribution
        project_counts = Counter([t['project'] for t in self.tickets])
        
        # Calculate active assignees (unique users with assigned tickets)
        active_assignees = len(set(ticket['assignee'] for ticket in self.tickets 
                                 if ticket['assignee'] != 'Unassigned'))
        
        return {
            'total_tickets': total_tickets,
            'resolved_tickets': resolved_tickets,
            'open_tickets': open_tickets,
            'resolution_rate': round((resolved_tickets / total_tickets) * 100, 1) if total_tickets > 0 else 0,
            'avg_resolution_days': round(avg_resolution, 1),
            'active_assignees': active_assignees,
            'status_distribution': dict(status_counts),
            'priority_distribution': dict(priority_counts),
            'project_distribution': dict(project_counts)
        }
    
    def generate_user_performance_metrics(self):
        """Generate individual user performance metrics"""
        user_metrics = defaultdict(lambda: {
            'assigned_tickets': 0,
            'resolved_tickets': 0,
            'created_tickets': 0,
            'avg_resolution_days': 0,
            'resolution_times': [],
            'status_breakdown': defaultdict(int),
            'priority_breakdown': defaultdict(int)
        })
        
        # Process assignee metrics
        for ticket in self.tickets:
            assignee = ticket['assignee']
            creator = ticket['creator']
            
            # Assignee stats
            if assignee and assignee != 'Unassigned':
                user_metrics[assignee]['assigned_tickets'] += 1
                user_metrics[assignee]['status_breakdown'][ticket['status']] += 1
                user_metrics[assignee]['priority_breakdown'][ticket['priority']] += 1
                
                if ticket['is_resolved']:
                    user_metrics[assignee]['resolved_tickets'] += 1
                    if ticket['resolution_days']:
                        user_metrics[assignee]['resolution_times'].append(ticket['resolution_days'])
            
            # Creator stats
            if creator:
                user_metrics[creator]['created_tickets'] += 1
        
        # Calculate averages and additional fields
        for user, metrics in user_metrics.items():
            if metrics['resolution_times']:
                metrics['avg_resolution_days'] = round(
                    sum(metrics['resolution_times']) / len(metrics['resolution_times']), 1
                )
            
            # Calculate open tickets (assigned - resolved)
            metrics['open_tickets'] = metrics['assigned_tickets'] - metrics['resolved_tickets']
            
            # Calculate oldest open ticket days
            user_open_tickets = [ticket for ticket in self.tickets 
                               if ticket['assignee'] == user and ticket['resolved_date'] is None]
            if user_open_tickets:
                oldest_days = []
                for ticket in user_open_tickets:
                    if ticket['created_date']:
                        days_old = (datetime.now() - ticket['created_date']).days
                        oldest_days.append(days_old)
                metrics['oldest_open_ticket_days'] = max(oldest_days) if oldest_days else 0
            else:
                metrics['oldest_open_ticket_days'] = 0
            
            # Calculate resolution rate
            metrics['resolution_rate'] = round(
                (metrics['resolved_tickets'] / metrics['assigned_tickets']) * 100, 1
            ) if metrics['assigned_tickets'] > 0 else 0
            
            # Convert defaultdicts to regular dicts
            metrics['status_breakdown'] = dict(metrics['status_breakdown'])
            metrics['priority_breakdown'] = dict(metrics['priority_breakdown'])
            
            # Add aliases for consistency with report generator expectations
            metrics['priority_distribution'] = metrics['priority_breakdown']
            metrics['status_distribution'] = metrics['status_breakdown']
            
            # Remove resolution_times list from final output
            del metrics['resolution_times']
        
        return dict(user_metrics)
    
    def get_weekly_trends(self, weeks=4):
        """Get weekly ticket trends"""
        if not self.tickets:
            return []
        
        # Calculate week boundaries
        today = datetime.now()
        weeks_data = []
        
        for i in range(weeks):
            week_start = today - timedelta(days=(i+1)*7)
            week_end = today - timedelta(days=i*7)
            
            week_tickets = [
                t for t in self.tickets 
                if t['created_date'] and week_start <= t['created_date'] < week_end
            ]
            
            week_resolved = [
                t for t in week_tickets 
                if t['resolved_date'] and week_start <= t['resolved_date'] < week_end
            ]
            
            weeks_data.append({
                'week_start': week_start.strftime('%Y-%m-%d'),
                'week_end': week_end.strftime('%Y-%m-%d'),
                'created': len(week_tickets),
                'resolved': len(week_resolved)
            })
        
        return list(reversed(weeks_data))  # Most recent first
    
    def get_top_performers(self, limit=5):
        """Get top performing users by resolution rate and volume"""
        user_metrics = self.generate_user_performance_metrics()
        
        # Sort by resolution rate and ticket volume
        performers = []
        for user, metrics in user_metrics.items():
            if metrics['assigned_tickets'] >= 2:  # Minimum ticket threshold
                score = (metrics['resolution_rate'] * 0.7) + (metrics['assigned_tickets'] * 0.3)
                performers.append({
                    'user': user,
                    'score': score,
                    'resolution_rate': metrics['resolution_rate'],
                    'assigned_tickets': metrics['assigned_tickets'],
                    'resolved_tickets': metrics['resolved_tickets']
                })
        
        return sorted(performers, key=lambda x: x['score'], reverse=True)[:limit]
