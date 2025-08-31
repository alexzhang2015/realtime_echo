#!/bin/bash

# Echo Translation Service Setup Script

echo "🚀 Echo Translation Service Setup"
echo "=================================="

# Check if .env exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists. Would you like to:"
    echo "1) Keep existing .env"
    echo "2) Backup existing and create new .env"
    read -p "Choose (1/2): " choice
    
    if [ "$choice" = "2" ]; then
        cp .env .env.backup
        echo "📋 Backed up existing .env to .env.backup"
        cp .env.example .env
        echo "📝 Created new .env from template"
    else
        echo "✅ Keeping existing .env file"
    fi
else
    cp .env.example .env
    echo "📝 Created .env from template"
fi

echo ""
echo "🔧 Configuration:"
echo "1. Edit .env file to add your OpenAI API key"
echo "2. Set TRANSLATION_PROVIDER=openai to use OpenAI Realtime API"
echo "3. Set TRANSLATION_PROVIDER=mock for development without API key"
echo ""

# Check if UV is installed
if ! command -v uv &> /dev/null; then
    echo "❌ UV is not installed. Please install it first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

echo "📦 Installing dependencies..."
uv sync --dev

echo ""
echo "✨ Setup complete!"
echo ""
echo "🚀 To start the server:"
echo "   uv run python main.py dev"
echo ""
echo "🧪 To run tests:"
echo "   uv run python main.py test"
echo ""
echo "📖 To view API docs:"
echo "   http://localhost:8000/docs"
echo ""

# Check for OpenAI API key
if [ -f ".env" ]; then
    if grep -q "OPENAI_API_KEY=your-openai-api-key-here" .env || grep -q "OPENAI_API_KEY=$" .env; then
        echo "⚠️  Remember to set your actual OpenAI API key in .env file"
    else
        echo "✅ OpenAI API key appears to be configured"
    fi
fi