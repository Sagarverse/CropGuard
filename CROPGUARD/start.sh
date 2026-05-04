#!/bin/bash

# CropGuard Start Script
# Unisys Innovation Program 17

echo "🚀 Starting CropGuard Setup..."

# Navigate to the project directory
cd "$(dirname "$0")"

# Check if project folder exists
if [ ! -d "cropguard" ]; then
    echo "❌ Error: cropguard directory not found!"
    exit 1
fi

cd cropguard

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 is not installed!"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing/Updating dependencies..."
pip install -r requirements.txt

# Run the application
echo "✨ Launching CropGuard..."
streamlit run app.py
