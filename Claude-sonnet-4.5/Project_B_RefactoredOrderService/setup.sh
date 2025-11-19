#!/bin/bash
# Setup script for Project B - Refactored Order Service

echo "========================================="
echo "Setting up Project B - Refactored Order Service"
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
mkdir -p domain/__pycache__
mkdir -p services/__pycache__
mkdir -p repository/__pycache__
mkdir -p infrastructure/__pycache__
mkdir -p application/__pycache__

# Create __init__.py files for packages
touch domain/__init__.py
touch services/__init__.py
touch repository/__init__.py
touch infrastructure/__init__.py
touch application/__init__.py
touch tests/__init__.py

echo "========================================="
echo "Setup complete!"
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo "========================================="
