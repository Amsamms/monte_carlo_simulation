#!/bin/bash

# Monte Carlo Simulator Startup Script

echo "🎲 Starting Universal Monte Carlo Simulator..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d "monte_carlo_env" ]; then
    echo "Creating virtual environment..."
    python3 -m venv monte_carlo_env
fi

# Activate virtual environment
echo "Activating virtual environment..."
source monte_carlo_env/bin/activate

# Install requirements if needed
echo "Checking dependencies..."
pip install -q -r requirements.txt

# Start the application
echo "Starting Streamlit application..."
echo "🌐 Application will open in your web browser at: http://localhost:8501"
echo "🛑 Press Ctrl+C to stop the application"
echo "=================================="

streamlit run monte_carlo_app.py