"""
Data processing and analysis module for JIRA reports.
"""

import pandas as pd
from datetime import datetime


class DataProcessor:
    def __init__(self):
        self.data = None
    
    def process_ticket_data(self, tickets_data):
        """Process raw ticket data into analyzable format"""
        if not tickets_data:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(tickets_data)
        
        # Add calculated fields
        df['days_to_resolve'] = df.apply(self._calculate_resolution_time, axis=1)
        df['age_in_days'] = df.apply(self._calculate_age, axis=1)
        df['is_resolved'] = df['resolution'] != 'Unresolved'
        
        self.data = df
        return df
    
    def _calculate_resolution_time(self, row):
        """Calculate days to resolve a ticket"""
        if row['resolution_date'] is None:
            return None
        return (row['resolution_date'] - row['created']).days
    
    def _calculate_age(self, row):
        """Calculate current age of ticket in days"""
        return (datetime.now() - row['created']).days
    
    def generate_user_performance_metrics(self, assignee_filter=None):
        """Generate performance metrics for users"""
        if self.data is None or self.data.empty:
            return {}
        
        df = self.data
        if assignee_filter:
            df = df[df['assignee'] == assignee_filter]
        
        metrics = {}
        
        for assignee in df['assignee'].unique():
            if assignee == 'Unassigned':
                continue
                
            user_tickets = df[df['assignee'] == assignee]
            
            # Basic counts
            total_tickets = len(user_tickets)
            resolved_tickets = len(user_tickets[user_tickets['is_resolved']])
            open_tickets = total_tickets - resolved_tickets
            
            # Resolution metrics
            resolved_data = user_tickets[user_tickets['is_resolved'] & user_tickets['days_to_resolve'].notna()]
            avg_resolution_time = resolved_data['days_to_resolve'].mean() if not resolved_data.empty else 0
            
            # Priority distribution
            priority_dist = user_tickets['priority'].value_counts().to_dict()
            
            # Status distribution
            status_dist = user_tickets['status'].value_counts().to_dict()
            
            # Issue type distribution
            type_dist = user_tickets['issue_type'].value_counts().to_dict()
            
            metrics[assignee] = {
                'total_tickets': total_tickets,
                'resolved_tickets': resolved_tickets,
                'open_tickets': open_tickets,
                'resolution_rate': (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0,
                'avg_resolution_time_days': round(avg_resolution_time, 1) if avg_resolution_time else 0,
                'priority_distribution': priority_dist,
                'status_distribution': status_dist,
                'type_distribution': type_dist,
                'oldest_open_ticket_days': user_tickets[~user_tickets['is_resolved']]['age_in_days'].max() if open_tickets > 0 else 0
            }
        
        return metrics
    
    def generate_team_summary(self):
        """Generate overall team performance summary"""
        if self.data is None or self.data.empty:
            return {}
        
        df = self.data
        
        # Overall metrics
        total_tickets = len(df)
        resolved_tickets = len(df[df['is_resolved']])
        open_tickets = total_tickets - resolved_tickets
        
        # Resolution time statistics
        resolved_data = df[df['is_resolved'] & df['days_to_resolve'].notna()]
        avg_resolution_time = resolved_data['days_to_resolve'].mean() if not resolved_data.empty else 0
        median_resolution_time = resolved_data['days_to_resolve'].median() if not resolved_data.empty else 0
        
        # Priority and status distributions
        priority_dist = df['priority'].value_counts().to_dict()
        status_dist = df['status'].value_counts().to_dict()
        type_dist = df['issue_type'].value_counts().to_dict()
        project_dist = df['project'].value_counts().to_dict()
        
        # Active assignees
        active_assignees = len(df[df['assignee'] != 'Unassigned']['assignee'].unique())
        
        return {
            'total_tickets': total_tickets,
            'resolved_tickets': resolved_tickets,
            'open_tickets': open_tickets,
            'resolution_rate': (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0,
            'avg_resolution_time_days': round(avg_resolution_time, 1) if avg_resolution_time else 0,
            'median_resolution_time_days': round(median_resolution_time, 1) if median_resolution_time else 0,
            'active_assignees': active_assignees,
            'priority_distribution': priority_dist,
            'status_distribution': status_dist,
            'type_distribution': type_dist,
            'project_distribution': project_dist
        }
    
    def generate_trend_data(self, tickets_by_week):
        """Generate trend data for multiple weeks"""
        trend_data = {}
        
        for week_label, week_data in tickets_by_week.items():
            if not week_data:
                continue
                
            df = pd.DataFrame(week_data)
            
            # Weekly metrics
            weekly_metrics = {
                'tickets_created': len(df),
                'tickets_by_priority': df['priority'].value_counts().to_dict(),
                'tickets_by_status': df['status'].value_counts().to_dict(),
                'tickets_by_assignee': df['assignee'].value_counts().to_dict(),
                'tickets_by_type': df['issue_type'].value_counts().to_dict()
            }
            
            trend_data[week_label] = weekly_metrics
        
        return trend_data
    
    def get_top_performers(self, metric='resolution_rate', limit=5):
        """Get top performing users based on specified metric"""
        metrics = self.generate_user_performance_metrics()
        
        if not metrics:
            return []
        
        # Sort users by specified metric
        sorted_users = sorted(
            metrics.items(),
            key=lambda x: x[1].get(metric, 0),
            reverse=True
        )
        
        return sorted_users[:limit]
    
    def get_workload_distribution(self):
        """Analyze workload distribution across team members"""
        if self.data is None or self.data.empty:
            return {}
        
        df = self.data
        workload = {}
        
        for assignee in df['assignee'].unique():
            if assignee == 'Unassigned':
                continue
                
            user_tickets = df[df['assignee'] == assignee]
            open_tickets = user_tickets[~user_tickets['is_resolved']]
            
            # Calculate workload score (weighted by priority)
            priority_weights = {'Highest': 5, 'High': 4, 'Medium': 3, 'Low': 2, 'Lowest': 1}
            workload_score = sum(priority_weights.get(ticket['priority'], 3) for _, ticket in open_tickets.iterrows())
            
            workload[assignee] = {
                'open_tickets': len(open_tickets),
                'workload_score': workload_score,
                'avg_ticket_age': open_tickets['age_in_days'].mean() if not open_tickets.empty else 0
            }
        
        return workload
    
    def generate_velocity_metrics(self):
        """Calculate team velocity metrics"""
        if self.data is None or self.data.empty:
            return {}
        
        df = self.data
        
        # Group by week
        df['week'] = df['created'].dt.to_period('W')
        weekly_counts = df.groupby('week').size()
        
        # Calculate velocity trends
        recent_weeks = weekly_counts.tail(4)  # Last 4 weeks
        avg_velocity = recent_weeks.mean() if not recent_weeks.empty else 0
        velocity_trend = 'stable'
        
        if len(recent_weeks) >= 2:
            first_half = recent_weeks[:len(recent_weeks)//2].mean()
            second_half = recent_weeks[len(recent_weeks)//2:].mean()
            
            if second_half > first_half * 1.1:
                velocity_trend = 'increasing'
            elif second_half < first_half * 0.9:
                velocity_trend = 'decreasing'
        
        return {
            'avg_weekly_velocity': round(avg_velocity, 1),
            'velocity_trend': velocity_trend,
            'weekly_breakdown': weekly_counts.to_dict()
        }
