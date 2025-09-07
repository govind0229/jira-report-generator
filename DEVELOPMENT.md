# JIRA Report Generator - Development Guide

## Quick Start

### 1. Setup Credentials

```bash
python setup_credentials.py
```

### 2. Start the Application

```bash
./start.sh
# OR
python simple_app.py
```

### 3. Access the Web Interface

Open your browser and go to: http://localhost:5002

## Project Architecture

### Backend Components

#### `src/security.py`

- Handles credential encryption/decryption
- Uses Fernet encryption for secure storage
- Password-based key derivation

#### `src/jira_client.py`

- JIRA API integration using atlassian-python-api
- Ticket retrieval and filtering
- User and project management

#### `src/data_processor.py`

- Data analysis and metrics calculation
- Performance analytics
- Trend analysis

#### `src/report_generator.py`

- PowerPoint and PDF report generation
- Chart creation with matplotlib
- Professional report formatting

### Frontend Components

#### `templates/`

- Bootstrap-based responsive web interface
- Form handling for report configuration
- Real-time data preview

#### `static/`

- CSS and JavaScript assets
- Chart rendering scripts
- UI components

## Configuration

### Environment Variables

Create a `.env` file with:

```
FLASK_ENV=development
SECRET_KEY=your-secret-key
DEBUG=True
```

### JIRA Configuration

The `setup_credentials.py` script will guide you through:

1. JIRA server URL
2. Username/email
3. API token (recommended over password)

### Report Settings

Modify `config/config.json` for:

- Default report formats
- Chart preferences
- Output settings

## Security Features

### Credential Protection

- Fernet encryption for JIRA credentials
- Master password protection
- Secure file permissions (600)

### API Security

- Uses JIRA API tokens instead of passwords
- Encrypted storage of sensitive data
- No credentials in source code

## Development Workflow

### Adding New Features

1. **New Report Types**

   - Add new methods to `ReportGenerator`
   - Update frontend form options
   - Add data processing logic
2. **New Data Sources**

   - Extend `JiraClient` with new API calls
   - Add data processing methods
   - Update UI for new filters
3. **UI Improvements**

   - Modify templates in `templates/`
   - Add CSS/JS to `static/`
   - Test responsive design

### Testing

Run the setup verification:

```bash
python test_setup.py
```

### Debugging

1. **Connection Issues**

   - Verify JIRA URL format
   - Check API token validity
   - Test network connectivity
2. **Permission Errors**

   - Ensure JIRA account has project access
   - Verify API token permissions
   - Check user assignability
3. **Report Generation Issues**

   - Check data availability
   - Verify date ranges
   - Review error logs

## Common Customizations

### Custom Fields

Add support for custom JIRA fields in `jira_client.py`:

```python
'custom_field': fields.get('customfield_12345'),
```

### Report Templates

Modify PowerPoint templates in `report_generator.py`:

```python
def _add_custom_slide(self, prs, data):
    # Your custom slide logic
```

### Data Filters

Add new filtering options in `data_processor.py`:

```python
def filter_by_custom_criteria(self, criteria):
    # Your filtering logic
```

## Deployment

### Local Development

- Use `python app.py` for development
- Set `FLASK_ENV=development`
- Enable debug mode

### Production Considerations

- Use a proper WSGI server (gunicorn, uwsgi)
- Set strong secret keys
- Configure proper logging
- Use HTTPS for sensitive data

### Docker Deployment

Create a Dockerfile for containerized deployment:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## Troubleshooting

### Common Issues

1. **Import Errors**

   - Ensure virtual environment is activated
   - Check Python version compatibility
   - Verify all dependencies are installed
2. **JIRA Connection Failures**

   - Validate server URL (include https://)
   - Check API token expiration
   - Verify network connectivity
3. **Report Generation Errors**

   - Check available disk space
   - Verify write permissions to reports/
   - Review data completeness

### Performance Optimization

1. **Large Datasets**

   - Implement pagination for large result sets
   - Cache frequently accessed data
   - Optimize JQL queries
2. **Report Generation**

   - Use background tasks for large reports
   - Implement progress indicators
   - Optimize chart generation

## Security Best Practices

1. **Credential Management**

   - Rotate API tokens regularly
   - Use environment-specific credentials
   - Monitor credential usage
2. **Data Protection**

   - Encrypt sensitive data at rest
   - Use HTTPS in production
   - Implement access controls
3. **Code Security**

   - Regular dependency updates
   - Input validation
   - Error handling without information disclosure

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Submit a pull request

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review error logs
3. Validate configuration
4. Test with minimal data sets
