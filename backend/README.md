# Echo Translation Backend

A modern FastAPI-based backend for real-time translation services powered by OpenAI Realtime API, built with UV package management.

## ✨ Features

- **🎯 OpenAI Realtime API Integration**: Ultra-low latency real-time translation using GPT-4o
- **🔊 Audio Streaming**: WebSocket-based PCM16 audio processing
- **🌍 Multi-language Support**: Chinese, English, Japanese, Korean, Spanish, French
- **📞 Meeting Optimized**: Professional translation prompts for business scenarios
- **⚡ Modern Stack**: FastAPI + UV + Pydantic v2 + WebSockets
- **🧪 Comprehensive Testing**: Full test coverage with mock and integration tests

## 🚀 Quick Start

### Option 1: Automated Setup
```bash
./setup.sh
```

### Option 2: Manual Setup
```bash
# 1. Install dependencies
uv sync --dev

# 2. Configure environment
cp .env.example .env
# Edit .env file with your OpenAI API key

# 3. Start server
uv run python main.py dev
```

### Prerequisites

- Python 3.11+
- [UV](https://github.com/astral-sh/uv) package manager
- OpenAI API key (for real-time translation)

## 📋 API Endpoints

### REST API
- `POST /api/v1/translate` - Text translation
- `GET /api/v1/languages` - Supported languages
- `POST /api/v1/sessions` - Session management
- `GET /api/v1/realtime/connections` - Active connections

### WebSocket API
- `WS /api/v1/realtime/translate` - Real-time translation

## 🔧 Environment Configuration

The service uses `.env` file for configuration:

```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-your-openai-api-key-here
TRANSLATION_PROVIDER=openai  # or 'mock' for development

# Server Configuration
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=development
LOG_LEVEL=debug

# Optional: Database & Redis
DATABASE_URL=sqlite+aiosqlite:///./echo.db
REDIS_URL=redis://localhost:6379/0
```

## 🧪 Testing

```bash
# Run all tests
uv run python main.py test

# Run with coverage
uv run python main.py test --coverage

# Run example usage
uv run python example_usage.py
```

## 🎯 WebSocket Protocol

### Client → Server
```json
{
  "type": "session.create",
  "source_lang": "zh",
  "target_lang": "en",
  "session_id": "optional-session-id"
}
```

### Server → Client
```json
{
  "type": "translation.result",
  "translated_text": "Hello world",
  "confidence": 0.95,
  "created_at": "2024-01-15T10:30:00Z"
}
```

## 🛠 Development Commands

```bash
# Development server
uv run python main.py dev

# Production server
uv run python main.py prod --workers 4

# Run tests
uv run python main.py test --verbose

# Database migrations
uv run python main.py migrate
```

## Development

### Project Structure

```
backend/
├── app/
│   ├── api/v1/          # API endpoints
│   ├── core/            # Core configuration
│   ├── schemas/         # Pydantic models
│   └── services/        # Business logic
├── tests/               # Test suite
├── scripts/             # Utility scripts
└── main.py              # Application entry point
```

### Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app

# Run specific test file
uv run pytest tests/test_translation_api.py

# Run with verbose output
uv run pytest -v
```

### Code Quality

```bash
# Lint with Ruff
uv run ruff check

# Format with Black
uv run black .

# Type checking with MyPy
uv run mypy app
```

## Deployment

### Docker

```bash
# Build image
docker build -t echo-backend .

# Run container
docker run -p 8000:8000 echo-backend
```

### Production Settings

- Set `ENVIRONMENT=production`
- Configure proper `SECRET_KEY`
- Specify allowed CORS origins
- Use production database/Redis
- Configure translation API keys

## API Documentation

When running in development mode, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

MIT License