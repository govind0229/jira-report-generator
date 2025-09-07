#!/bin/bash

# JIRA Report Generator Startup Script

echo "🚀 Starting JIRA Report Generator..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Check if credentials are configured
if [ ! -f "config/credentials.enc" ]; then
    echo "⚠️  JIRA credentials not configured."
    echo "📋 Please run: python setup_credentials.py"
    read -p "Press Enter to continue anyway or Ctrl+C to exit..."
fi

# Activate virtual environment and start the application
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

echo "🌐 Starting Flask application on http://localhost:5000"
echo "📄 Press Ctrl+C to stop the server"
echo ""

python simple_app.py
