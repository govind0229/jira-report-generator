# JIRA Report Generator with Encrypted Credential Storage Authentication

A comprehensive Python-based JIRA reporting tool that generates PowerPoint and PDF reports for teams with encrypted credential storage.

## Features

- 🔑 **Encrypted Credential Storage** - Save JIRA credentials securely for future use
- 📊 **Performance Analytics** - User ticket analysis and team performance metrics
- 📅 **Flexible Date Ranges** - Weekly reports or custom date selection
- 👥 **User Filtering** - Generate reports for specific users or teams
- 🎯 **Multiple Export Formats** - PowerPoint presentations and PDF reports
- 🌐 **Modern Web Interface** - Professional browser-based report generation
- ⚡ **Multiple Login Options** - Google OAuth, saved credentials, or direct JIRA login

## Prerequisites

- Python 3.8 or higher
- Google Cloud Console account (for OAuth setup)
- JIRA instance accessible via REST API
- JIRA API tokens for authentication

## Installation

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd jira-report-generator
   ```
2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

### Step 2: JIRA API Token Setup

1. **Get your JIRA API Token:**
   - Go to [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
   - Click **Create API token**
   - Give it a label (e.g., "JIRA Report Generator")
   - Copy the generated token

### Step 3: Application Configuration

After completing Okta setup, the application will:

- Store encrypted OAuth configuration
- Validate connection settings
- Prepare for secure authentication

## Running the Application

1. **Start the web server:**

   ```bash
   python simple_app.py
   ```
2. **Access the application:**

   - Open browser to `http://localhost:5002`
   - Click "Add jira account" to authenticate
   - Follow OAuth flow to complete authentication
3. **Generate reports:**

   - Select date range (weekly or custom)
   - Choose users/teams for analysis
   - Select export format (PPT/PDF)
   - Download generated reports

## Project Structure

```
jira-report-generator/
├── app.py                     # Main Flask application with OAuth routes
├── setup_oauth.py             # OAuth configuration wizard
├── demo_oauth.py              # OAuth functionality demonstration
├── requirements.txt           # Python dependencies
├── src/
│   ├── oauth_auth.py         # OAuth authentication manager
│   ├── jira_oauth_client.py  # OAuth-enabled JIRA API client
│   ├── security.py           # Encryption and secure storage
│   ├── jira_client.py        # Legacy JIRA client (API token)
│   ├── report_generator.py   # PowerPoint/PDF report creation
│   └── analytics.py          # Performance metrics calculation
├── templates/
│   ├── base.html             # Base template with OAuth navigation
│   ├── index.html            # Main dashboard
│   ├── reports.html          # Report generation interface
│   ├── login.html            # OAuth login page
│   ├── login_error.html      # OAuth error handling
│   └── oauth_setup_required.html # OAuth setup guidance
└── static/
    └── style.css             # Application styling
```

## OAuth Security Features

- **State Parameter Protection** - Prevents CSRF attacks during OAuth flow
- **Encrypted Token Storage** - Access and refresh tokens encrypted with Fernet
- **Automatic Token Refresh** - Seamless re-authentication when tokens expire
- **Session Management** - Secure user sessions with automatic expiry
- **HTTPS Enforcement** - Production deployment requires HTTPS
- **Audit Trail** - OAuth activities logged for security monitoring

## Configuration Options

The application supports various configuration options through environment variables:

```bash
# Flask Configuration
FLASK_ENV=development          # or production
FLASK_SECRET_KEY=your-secret   # Required for session security

# OAuth Configuration (set via setup_oauth.py)
OAUTH_CLIENT_ID=your-client-id
OAUTH_CLIENT_SECRET=your-secret
OAUTH_DOMAIN=your-okta-domain

# JIRA Configuration
JIRA_BASE_URL=your-jira-instance
```

## Report Types

### 1. Weekly Performance Report

- User ticket creation/completion rates
- Average resolution time
- Status distribution charts
- Team performance comparisons

### 2. Custom Date Range Analysis

- Flexible date selection
- Trend analysis over time
- Sprint-based reporting
- Project milestone tracking

### 3. User-Specific Reports

- Individual performance metrics
- Workload distribution
- Ticket type analysis
- Time tracking summaries

## Troubleshooting

### OAuth Issues

1. **"OAuth not configured" error:**

   - Run `python setup_oauth.py` to configure OAuth
   - Verify Okta application settings
   - Check redirect URI configuration
2. **Authentication failures:**

   - Verify Okta domain and credentials
   - Check user permissions in Okta
   - Ensure JIRA integration is active
3. **Token refresh errors:**

   - Clear application data and re-authenticate
   - Verify OAuth application is still active
   - Check network connectivity to Okta

### JIRA API Issues

1. **"Forbidden" errors:**

   - Verify JIRA permissions for authenticated user
   - Check project access permissions
   - Ensure REST API is enabled
2. **Rate limiting:**

   - Application includes automatic retry logic
   - Consider reducing concurrent requests
   - Monitor JIRA API usage quotas

### Application Issues

1. **Import errors:**

   - Verify all dependencies are installed
   - Check Python version compatibility
   - Ensure src/ directory is in Python path
2. **Template errors:**

   - Verify templates/ directory exists
   - Check file permissions
   - Ensure all template files are present

## Development

### Adding New Features

1. **OAuth-protected routes:**

   ```python
   from src.oauth_auth import require_auth

   @app.route('/new-feature')
   @require_auth
   def new_feature():
       # Your feature code here
       pass
   ```
2. **JIRA API integration:**

   ```python
   from src.jira_oauth_client import JiraOAuthClient

   def get_custom_data():
       client = JiraOAuthClient()
       return client.make_request('GET', '/rest/api/3/custom-endpoint')
   ```

### Testing

Run the demo script to verify OAuth functionality:

```bash
python demo_oauth.py
```

## Security Best Practices

1. **Production Deployment:**

   - Use HTTPS for all OAuth redirects
   - Set secure session cookie flags
   - Configure proper CORS policies
   - Enable OAuth PKCE if supported
2. **Token Management:**

   - Regularly rotate OAuth secrets
   - Monitor token usage patterns
   - Implement token revocation procedures
   - Use short-lived access tokens
3. **Application Security:**

   - Regular dependency updates
   - Input validation and sanitization
   - Secure error handling
   - Comprehensive logging

## Support

For issues and questions:

1. Check the troubleshooting section above
2. Review Okta OAuth documentation
3. Verify JIRA API permissions
4. Check application logs for detailed error messages

## License

This project is for internal DevOps team use. Ensure compliance with your organization's security and licensing requirements.
