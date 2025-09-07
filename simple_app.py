"""
Simple Atlassian Web App - Google OAuth + Direct Login with Encrypted Credential Storage
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from datetime import datetime, timedelta
import os
from src.enhanced_atlassian_client import EnhancedAtlassianClient
from src.report_generator import ReportGenerator
from src.analytics import TicketAnalytics
from src.credential_manager import CredentialManager
from src.google_oauth import GoogleOAuthConfig

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Global client instance
atlassian_client = EnhancedAtlassianClient()

# Initialize credential manager
credential_manager = CredentialManager()

# Initialize Google OAuth
google_oauth_config = GoogleOAuthConfig()
if google_oauth_config.is_configured():
    oauth, google = google_oauth_config.init_oauth(app)
else:
    oauth, google = None, None


@app.route('/')
def index():
    """Main dashboard with auto-login and saved credentials"""
    if 'authenticated' in session:
        return render_template('simple_dashboard.html', 
                             user=session.get('user'))
    
    # Check for saved users
    saved_users_result = credential_manager.list_saved_users()
    saved_users = saved_users_result.get('users', []) if saved_users_result['success'] else []
    
    # Check Google OAuth configuration
    google_oauth_enabled = google_oauth_config.is_configured()
    oauth_setup_instructions = None if google_oauth_enabled else google_oauth_config.get_setup_instructions()
    
    return render_template('simple_login.html', 
                         saved_users=saved_users,
                         google_oauth_enabled=google_oauth_enabled,
                         oauth_setup_instructions=oauth_setup_instructions)


@app.route('/login', methods=['POST'])
def login():
    """Handle login form submission with credential saving"""
    # Check if this is a saved user login
    saved_user_id = request.form.get('saved_user_id', '').strip()
    
    if saved_user_id:
        # Handle saved user login
        return handle_saved_user_login(saved_user_id)
    
    # Handle regular login
    jira_url = request.form.get('jira_url', '').strip()
    email = request.form.get('email', '').strip()
    api_token = request.form.get('api_token', '').strip()
    save_credentials = request.form.get('save_credentials') == 'on'
    use_password = request.form.get('use_password') == 'on'
    password = request.form.get('password', '').strip() if use_password else None
    
    if not all([jira_url, email, api_token]):
        flash('Please fill in all fields', 'error')
        return redirect(url_for('index'))
    
    if use_password and not password:
        flash('Password is required when "Use password protection" is enabled', 'error')
        return redirect(url_for('index'))
    
    # Attempt authentication
    result = atlassian_client.test_connection(jira_url, email, api_token)
    
    if result['success']:
        # Store session data
        session['authenticated'] = True
        session['user'] = result['user']
        session['jira_url'] = jira_url
        session['credentials'] = {'email': email, 'api_token': api_token}
        
        # Save credentials if requested
        if save_credentials:
            user_id = email  # Use email as user identifier
            save_result = credential_manager.save_credentials(
                user_id=user_id,
                jira_url=jira_url,
                email=email,
                api_token=api_token,
                save_password=use_password,
                password=password
            )
            
            if save_result['success']:
                auto_login_msg = " (Auto-login enabled)" if save_result['auto_login_enabled'] else " (Password-protected)"
                flash(f"Credentials saved securely{auto_login_msg}", 'info')
            else:
                flash(f"Warning: Failed to save credentials - {save_result['error']}", 'warning')
        
        flash(f"Welcome, {result['user']['displayName']}!", 'success')
        return redirect(url_for('dashboard'))
    else:
        flash(f"Login failed: {result['error']}", 'error')
        return redirect(url_for('index'))


def handle_saved_user_login(user_id):
    """Handle login for saved user credentials"""
    # Try to load credentials without password first (auto-login)
    load_result = credential_manager.load_credentials(user_id)
    
    if not load_result['success']:
        error_msg = load_result.get('error', '')
        # Check if password is required
        if load_result.get('requires_password', False) or 'password required' in error_msg.lower():
            # Password required - redirect to password modal
            return render_template('credential_password.html', 
                                 user_id=user_id, 
                                 error_message=None)
        else:
            flash(f"Failed to load credentials: {error_msg}", 'error')
            return redirect(url_for('index'))
    
    credentials = load_result['credentials']
    
    # Test connection
    result = atlassian_client.test_connection(
        credentials['jira_url'], 
        credentials['email'], 
        credentials['api_token']
    )
    
    if result['success']:
        # Store session data
        session['authenticated'] = True
        session['user'] = result['user']
        session['jira_url'] = credentials['jira_url']
        session['credentials'] = {
            'email': credentials['email'], 
            'api_token': credentials['api_token']
        }
        
        flash(f"Welcome back, {result['user']['displayName']}!", 'success')
        return redirect(url_for('dashboard'))
    else:
        flash(f"Login failed: {result['error']}", 'error')
        return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    """Main dashboard after login"""
    if 'authenticated' not in session:
        return redirect(url_for('index'))
    
    try:
        # Get session credentials
        jira_url = session.get('jira_url')
        credentials = session.get('credentials')
        
        if not jira_url or not credentials:
            flash('Session expired. Please login again.', 'error')
            return redirect(url_for('index'))
        
        # Create a new client instance with proper credentials
        dashboard_client = EnhancedAtlassianClient()
        
        # Configure client with session credentials (no need to test again)
        try:
            dashboard_client.configure_credentials(
                jira_url, 
                credentials['email'], 
                credentials['api_token']
            )
        except ValueError as e:
            flash(f'Credential error: {str(e)}', 'error')
            return redirect(url_for('index'))
        
        # Get projects and users for the dropdowns
        projects = dashboard_client.get_projects()
        users = dashboard_client.get_users()
        
        return render_template('simple_dashboard.html', 
                             user=session.get('user'),
                             projects=projects,
                             users=users)
    
    except Exception as e:
        flash(f'Dashboard error: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/auto_login/<user_id>')
def auto_login(user_id):
    """Auto-login using saved credentials"""
    load_result = credential_manager.load_credentials(user_id)
    
    if not load_result['success']:
        if load_result.get('requires_password'):
            # Redirect to password entry page
            return render_template('credential_password.html', 
                                 user_id=user_id, 
                                 error=load_result.get('error'))
        else:
            flash(f"Auto-login failed: {load_result['error']}", 'error')
            return redirect(url_for('index'))
    
    credentials = load_result['credentials']
    
    # Test connection
    result = atlassian_client.test_connection(
        credentials['jira_url'], 
        credentials['email'], 
        credentials['api_token']
    )
    
    if result['success']:
        # Store session data
        session['authenticated'] = True
        session['user'] = result['user']
        session['jira_url'] = credentials['jira_url']
        session['credentials'] = {
            'email': credentials['email'], 
            'api_token': credentials['api_token']
        }
        
        flash(f"Welcome back, {result['user']['displayName']}!", 'success')
        return redirect(url_for('dashboard'))
    else:
        flash(f"Auto-login failed: {result['error']}", 'error')
        return redirect(url_for('index'))


@app.route('/credential_login', methods=['POST'])
def credential_login():
    """Login using saved credentials with password"""
    user_id = request.form.get('user_id', '').strip()
    password = request.form.get('password', '').strip()
    
    if not user_id or not password:
        flash('User ID and password are required', 'error')
        return redirect(url_for('index'))
    
    load_result = credential_manager.load_credentials(user_id, password)
    
    if not load_result['success']:
        flash(f"Login failed: {load_result['error']}", 'error')
        return redirect(url_for('index'))
    
    credentials = load_result['credentials']
    
    # Test connection
    result = atlassian_client.test_connection(
        credentials['jira_url'], 
        credentials['email'], 
        credentials['api_token']
    )
    
    if result['success']:
        # Store session data
        session['authenticated'] = True
        session['user'] = result['user']
        session['jira_url'] = credentials['jira_url']
        session['credentials'] = {
            'email': credentials['email'], 
            'api_token': credentials['api_token']
        }
        
        flash(f"Welcome back, {result['user']['displayName']}!", 'success')
        return redirect(url_for('dashboard'))
    else:
        flash(f"Login failed: {result['error']}", 'error')
        return redirect(url_for('index'))


@app.route('/api/delete_credentials', methods=['POST'])
def delete_credentials():
    """Delete saved credentials"""
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
    
    result = credential_manager.delete_credentials(user_id)
    return jsonify(result)


@app.route('/delete_credentials', methods=['POST'])
def delete_credentials_form():
    """Delete saved credentials via form submission"""
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'success': False, 'error': 'User ID is required'}), 400
    
    result = credential_manager.delete_credentials(user_id)
    return jsonify(result)


@app.route('/auth/google')
def google_auth():
    """Initiate Google OAuth flow"""
    if not google:
        flash('Google OAuth is not configured. Please set up OAuth credentials.', 'error')
        return redirect(url_for('index'))
    
    # Store the JIRA URL from the request if provided
    jira_url = request.args.get('jira_url', '').strip()
    if jira_url:
        session['pending_jira_url'] = jira_url
    
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)


@app.route('/auth/google/callback')
def google_callback():
    """Handle Google OAuth callback"""
    if not google:
        flash('Google OAuth is not configured.', 'error')
        return redirect(url_for('index'))
    
    try:
        token = google.authorize_access_token()
        user_info = token.get('userinfo')
        
        if user_info:
            # Check if we have a pending JIRA URL
            jira_url = session.pop('pending_jira_url', None)
            
            if not jira_url:
                # Show JIRA URL input form
                session['google_user'] = user_info  # Store Google user info for setup
                return render_template('google_jira_setup.html', 
                                     user_info=user_info,
                                     google_oauth_enabled=True)
            
            # Try to find existing credentials for this user + JIRA URL combination
            user_id = f"{user_info['email']}_{jira_url}"
            load_result = credential_manager.load_credentials(user_id)
            
            if load_result['success']:
                credentials = load_result['credentials']
                
                # Test JIRA connection
                result = atlassian_client.test_connection(
                    credentials['jira_url'], 
                    credentials['email'], 
                    credentials['api_token']
                )
                
                if result['success']:
                    # Store session data
                    session['authenticated'] = True
                    session['user'] = result['user']
                    session['jira_url'] = credentials['jira_url']
                    session['credentials'] = {
                        'email': credentials['email'], 
                        'api_token': credentials['api_token']
                    }
                    session['google_user'] = user_info
                    
                    flash(f"Welcome back, {user_info['name']}!", 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash(f"JIRA authentication failed: {result['error']}", 'error')
            
            # No existing credentials found, show setup form
            session['google_user'] = user_info  # Store Google user info for setup
            return render_template('google_jira_setup.html', 
                                 user_info=user_info,
                                 jira_url=jira_url,
                                 google_oauth_enabled=True)
        else:
            flash('Failed to get user information from Google', 'error')
            return redirect(url_for('index'))
            
    except Exception as e:
        flash(f'OAuth authentication failed: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/auth/google/setup', methods=['POST'])
def google_jira_setup():
    """Handle JIRA setup after Google OAuth"""
    jira_url = request.form.get('jira_url', '').strip()
    api_token = request.form.get('api_token', '').strip()
    save_credentials = request.form.get('save_credentials') == 'on'
    
    if not all([jira_url, api_token]):
        flash('JIRA URL and API token are required', 'error')
        return redirect(url_for('index'))
    
    # Get Google user info from session or cookie
    google_user = session.get('google_user')
    if not google_user:
        flash('Google authentication session expired. Please login again.', 'error')
        return redirect(url_for('index'))
    
    email = google_user['email']
    
    # Test JIRA connection
    result = atlassian_client.test_connection(jira_url, email, api_token)
    
    if result['success']:
        # Store session data
        session['authenticated'] = True
        session['user'] = result['user']
        session['jira_url'] = jira_url
        session['credentials'] = {'email': email, 'api_token': api_token}
        
        # Save credentials if requested
        if save_credentials:
            user_id = f"{email}_{jira_url}"
            save_result = credential_manager.save_credentials(
                user_id=user_id,
                jira_url=jira_url,
                email=email,
                api_token=api_token,
                save_password=False,  # Google OAuth users don't need password protection
                password=None
            )
            
            if save_result['success']:
                flash("Credentials saved for future Google logins", 'info')
            else:
                flash(f"Warning: Failed to save credentials - {save_result['error']}", 'warning')
        
        flash(f"Welcome, {google_user['name']}! JIRA connection successful.", 'success')
        return redirect(url_for('dashboard'))
    else:
        flash(f"JIRA authentication failed: {result['error']}", 'error')
        return render_template('google_jira_setup.html', 
                             user_info=google_user,
                             jira_url=jira_url,
                             google_oauth_enabled=True,
                             error=result['error'])


@app.route('/api/generate_report', methods=['POST'])
def generate_report():
    """Generate report based on form data"""
    if 'authenticated' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Get form data
        data = request.get_json()
        report_type = data.get('report_type', 'weekly')
        date_from = data.get('date_from')
        date_to = data.get('date_to')
        selected_users = data.get('selected_users', [])
        report_format = data.get('report_format', 'pptx')
        
        # Calculate date range
        if report_type == 'weekly':
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            date_to = end_date.strftime('%Y-%m-%d')
            date_from = start_date.strftime('%Y-%m-%d')
        elif report_type == 'custom' and date_from and date_to:
            # Use provided dates
            pass
        else:
            return jsonify({'error': 'Invalid date range'}), 400
        
        # Configure client with session credentials
        jira_url = session.get('jira_url')
        credentials = session.get('credentials')
        
        if not jira_url or not credentials:
            return jsonify({'error': 'Session expired. Please login again.'}), 401
        
        # Create a new client instance with proper credentials
        report_client = EnhancedAtlassianClient()
        
        # Configure client with session credentials (no need to test again)
        try:
            report_client.configure_credentials(
                jira_url, 
                credentials['email'], 
                credentials['api_token']
            )
        except ValueError as e:
            return jsonify({'error': f'Credential error: {str(e)}'}), 401
        
        # Fetch JIRA data
        result = report_client.get_user_activity(
            date_from=date_from,
            date_to=date_to,
            users=selected_users if selected_users else None
        )
        
        if not result['success']:
            return jsonify({'error': f"Failed to fetch data: {result['error']}"}), 500
        
        issues = result['issues']
        
        if not issues:
            return jsonify({'error': 'No tickets found for the specified criteria'}), 404
        
        print(f"DEBUG: Fetched {len(issues)} issues")
        print(f"DEBUG: Sample issue structure: {issues[0] if issues else 'None'}")
        
        # Process data for analytics with error handling
        try:
            analytics = TicketAnalytics()
            analytics.load_ticket_data(issues)
            
            # Generate team and user metrics
            team_summary = analytics.generate_team_summary()
            user_metrics = analytics.generate_user_performance_metrics()
            
        except Exception as analytics_error:
            print(f"Analytics error: {str(analytics_error)}")
            print(f"Analytics error type: {type(analytics_error)}")
            import traceback
            print(f"Analytics traceback: {traceback.format_exc()}")
            return jsonify({'error': f'Analytics processing failed: {str(analytics_error)}'}), 500
        
        # Filter user metrics if specific users selected
        if selected_users:
            user_metrics = {user: metrics for user, metrics in user_metrics.items() 
                          if user in selected_users}
        
        print(f"DEBUG: Team summary: {team_summary}")
        print(f"DEBUG: User metrics keys: {list(user_metrics.keys())}")
        if user_metrics:
            sample_user = list(user_metrics.keys())[0]
            print(f"DEBUG: Sample user metrics for {sample_user}: {user_metrics[sample_user]}")
        
        # Generate report with error handling
        try:
            report_generator = ReportGenerator()
            
            # Create proper date range object for report generator
            from datetime import datetime as dt
            date_start = dt.strptime(date_from, '%Y-%m-%d')
            date_end = dt.strptime(date_to, '%Y-%m-%d')
            date_range_obj = {
                'start': date_start,
                'end': date_end
            }
            
            print(f"DEBUG: Starting report generation, format: {report_format}")
            print(f"DEBUG: Date range object: {date_range_obj}")
            
            if report_format == 'pptx':
                report_path = report_generator.create_powerpoint_report(
                    team_summary, user_metrics, {}, date_range_obj, selected_users
                )
            else:  # pdf
                report_path = report_generator.create_pdf_report(
                    team_summary, user_metrics, {}, date_range_obj, selected_users
                )
            
            print(f"DEBUG: Report generated successfully: {report_path}")
            
        except Exception as report_error:
            print(f"Report generation error: {str(report_error)}")
            print(f"Report error type: {type(report_error)}")
            import traceback
            print(f"Report traceback: {traceback.format_exc()}")
            return jsonify({'error': f'Report generation failed: {str(report_error)}'}), 500
        
        return jsonify({
            'success': True,
            'report_path': report_path,
            'total_tickets': len(issues),
            'date_range': f"{date_from} to {date_to}"
        })
        
    except Exception as e:
        return jsonify({'error': f'Report generation failed: {str(e)}'}), 500


@app.route('/download/<path:filename>')
def download_report(filename):
    """Download generated report"""
    if 'authenticated' not in session:
        return redirect(url_for('index'))
    
    try:
        reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
        file_path = os.path.join(reports_dir, filename)
        
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            flash('Report file not found', 'error')
            return redirect(url_for('dashboard'))
            
    except Exception as e:
        flash(f'Download error: {str(e)}', 'error')
        return redirect(url_for('dashboard'))


@app.route('/api/test_connection', methods=['POST'])
def test_connection():
    """Test Atlassian connection"""
    data = request.get_json()
    jira_url = data.get('jira_url', '').strip()
    email = data.get('email', '').strip()
    api_token = data.get('api_token', '').strip()
    
    if not all([jira_url, email, api_token]):
        return jsonify({'success': False, 'error': 'Missing credentials'})
    
    # Test connection
    test_client = EnhancedAtlassianClient()
    result = test_client.test_connection(jira_url, email, api_token)
    
    return jsonify(result)


if __name__ == '__main__':
    # Create reports directory if it doesn't exist
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=True
    )
