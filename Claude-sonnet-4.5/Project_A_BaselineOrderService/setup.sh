#!/bin/bash
# Setup script for Project A - Baseline Order Service

echo "========================================="
echo "Setting up Project A - Baseline Order Service"
echo "========================================="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p results
mkdir -p logs
mkdir -p tests/__pycache__

echo "========================================="
echo "Setup complete!"
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo "========================================="
