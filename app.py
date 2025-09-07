"""
Flask web application for JIRA report generator with OAuth authentication.
"""

from flask import Flask, render_template, request, send_file, flash, redirect, url_for, jsonify, session
from datetime import datetime
import os
from src.jira_oauth_client import JiraOAuthClient
from src.data_processor import DataProcessor
from src.report_generator import ReportGenerator
from src.oauth_auth import JiraOAuthManager

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configure session
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True

# Global variables
jira_client = None
data_processor = DataProcessor()
report_generator = ReportGenerator()
oauth_manager = JiraOAuthManager()


def init_jira_client():
    """Initialize JIRA client"""
    global jira_client
    try:
        jira_client = JiraOAuthClient()
        return True
    except Exception as e:
        print(f"Failed to initialize JIRA client: {e}")
        return False


def require_auth(f):
    """Decorator to require OAuth authentication"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not oauth_manager.is_authenticated():
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Main page"""
    # Check if OAuth is configured
    if not oauth_manager.is_configured():
        flash('OAuth not configured. Please run setup_oauth.py first.', 'error')
        return render_template('oauth_setup_required.html')
    
    # Check if user is authenticated
    if not oauth_manager.is_authenticated():
        return redirect(url_for('login'))
    
    # Initialize JIRA client if not already done
    if jira_client is None:
        if not init_jira_client():
            flash('Failed to connect to JIRA. Please try logging in again.', 'error')
            return redirect(url_for('login'))
    
    return render_template('index.html')


@app.route('/login')
def login():
    """Initiate OAuth login"""
    if not oauth_manager.is_configured():
        flash('OAuth not configured. Please run setup_oauth.py first.', 'error')
        return render_template('oauth_setup_required.html')
    
    try:
        authorization_url = oauth_manager.initiate_oauth_flow()
        return redirect(authorization_url)
    except Exception as e:
        flash(f'OAuth login failed: {str(e)}', 'error')
        return render_template('login_error.html')


@app.route('/oauth/callback')
def oauth_callback():
    """Handle OAuth callback"""
    try:
        # Get the full callback URL
        authorization_response = request.url
        
        # Handle the callback
        user_info = oauth_manager.handle_oauth_callback(authorization_response)
        
        flash(f'Successfully logged in as {user_info.get("name", "User")}', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        flash(f'OAuth callback failed: {str(e)}', 'error')
        return render_template('login_error.html')


@app.route('/logout')
def logout():
    """Logout and clear session"""
    oauth_manager.logout()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


@app.route('/api/users')
@require_auth
def get_users():
    """Get list of JIRA users"""
    if jira_client is None:
        return jsonify({'error': 'JIRA client not initialized'}), 500
    
    try:
        project_key = request.args.get('project')
        users = jira_client.get_users(project_key)
        return jsonify(users)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects')
@require_auth
def get_projects():
    """Get list of JIRA projects"""
    if jira_client is None:
        return jsonify({'error': 'JIRA client not initialized'}), 500
    
    try:
        projects = jira_client.get_projects()
        return jsonify(projects)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/generate_report', methods=['POST'])
@require_auth
def generate_report():
    """Generate and download report"""
    try:
        # Get form data
        report_type = request.form.get('report_type', 'weekly')
        report_format = request.form.get('format', 'pptx')
        selected_users = request.form.getlist('users[]')
        project_key = request.form.get('project')
        
        # Handle date range
        if report_type == 'weekly':
            week_offset = int(request.form.get('week_offset', 0))
            data = jira_client.get_weekly_data(week_offset, None, project_key)
            tickets = data['created'] + data['updated']
            date_range = {
                'start': data['week_start'],
                'end': data['week_end']
            }
        else:  # custom date range
            start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d')
            end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d')
            
            # Get all tickets in date range
            created_tickets = jira_client.get_tickets_by_date_range(start_date, end_date, None, project_key)
            updated_tickets = jira_client.get_tickets_by_updated_date(start_date, end_date, None, project_key)
            tickets = created_tickets + updated_tickets
            
            date_range = {
                'start': start_date,
                'end': end_date
            }
        
        if not tickets:
            flash('No tickets found for the selected criteria.', 'warning')
            return redirect(url_for('index'))
        
        # Process data
        data_processor.process_ticket_data(tickets)
        team_summary = data_processor.generate_team_summary()
        user_metrics = data_processor.generate_user_performance_metrics()
        
        # Filter user metrics if specific users selected
        if selected_users:
            user_metrics = {user: metrics for user, metrics in user_metrics.items() if user in selected_users}
        
        # Generate report
        if report_format == 'pptx':
            report_path = report_generator.create_powerpoint_report(
                team_summary, user_metrics, {}, date_range, selected_users
            )
        else:  # pdf
            report_path = report_generator.create_pdf_report(
                team_summary, user_metrics, {}, date_range, selected_users
            )
        
        # Clean up temporary files
        report_generator.cleanup_temp_files()
        
        return send_file(report_path, as_attachment=True)
        
    except Exception as e:
        flash(f'Error generating report: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/preview')
@require_auth
def preview_data():
    """Preview data before generating report"""
    try:
        # Get parameters from query string
        report_type = request.args.get('report_type', 'weekly')
        project_key = request.args.get('project')
        
        # Get data based on type
        if report_type == 'weekly':
            week_offset = int(request.args.get('week_offset', 0))
            data = jira_client.get_weekly_data(week_offset, None, project_key)
            tickets = data['created'] + data['updated']
            date_range = f"{data['week_start'].strftime('%Y-%m-%d')} to {data['week_end'].strftime('%Y-%m-%d')}"
        else:
            start_date = datetime.strptime(request.args.get('start_date'), '%Y-%m-%d')
            end_date = datetime.strptime(request.args.get('end_date'), '%Y-%m-%d')
            
            created_tickets = jira_client.get_tickets_by_date_range(start_date, end_date, None, project_key)
            updated_tickets = jira_client.get_tickets_by_updated_date(start_date, end_date, None, project_key)
            tickets = created_tickets + updated_tickets
            date_range = f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        
        if not tickets:
            return jsonify({
                'error': 'No tickets found for the selected criteria.'
            }), 404
        
        # Process and return summary
        data_processor.process_ticket_data(tickets)
        team_summary = data_processor.generate_team_summary()
        user_metrics = data_processor.generate_user_performance_metrics()
        
        return jsonify({
            'date_range': date_range,
            'team_summary': team_summary,
            'user_count': len(user_metrics),
            'top_performers': list(user_metrics.keys())[:5]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True
    )
