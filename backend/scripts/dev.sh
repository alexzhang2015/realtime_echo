#!/bin/bash

# Echo Backend Development Script

set -e

echo "🚀 Starting Echo Translation API in development mode..."

# Ensure we're in the backend directory
cd "$(dirname "$0")/.."

# Install dependencies using uv
echo "📦 Installing dependencies with uv..."
uv sync --dev

# Start the development server
echo "🌟 Starting development server..."
uv run python main.py dev --reload --log-level debug