#!/bin/bash

# Echo Backend Test Script

set -e

echo "🧪 Running Echo Translation API tests..."

# Ensure we're in the backend directory  
cd "$(dirname "$0")/.."

# Install test dependencies
echo "📦 Installing test dependencies with uv..."
uv sync --dev

# Run tests with coverage
echo "🔬 Running test suite..."
uv run pytest -v --cov=app --cov-report=html --cov-report=term-missing

echo "✅ All tests completed!"
echo "📊 Coverage report generated in htmlcov/"