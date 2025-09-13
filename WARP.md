# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is an AI-powered misinformation detector built with Python, FastAPI, and Google Cloud services. The application analyzes text, images, and other content to detect potential misinformation and educates users on identifying credible sources.

## Common Commands

### Setup and Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Install with development dependencies
pip install -e ".[dev]"

# Install with ML capabilities
pip install -e ".[ml,analysis]"
```

### Development
```bash
# Run the application
python src/main.py

# Run with uvicorn directly
uvicorn src.main:create_app --factory --reload --host 0.0.0.0 --port 8000

# Run a specific module
python -m src.main
```

### Testing
```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_detector.py

# Run tests with verbose output
pytest -v

# Run tests in parallel
pytest -n auto
```

### Code Quality
```bash
# Format code with Black
black src/ tests/

# Sort imports
isort src/ tests/

# Lint with flake8
flake8 src/ tests/

# Type checking
mypy src/

# Run all quality checks
black src/ tests/ && isort src/ tests/ && flake8 src/ tests/ && mypy src/
```

### Version Control
```bash
# Initialize repository (if not already done)
git init

# Check repository status
git status

# Add files to staging
git add .
git add src/

# Commit changes
git commit -m "feat: add misinformation detection core functionality"

# View commit history
git log --oneline

# Create and switch to new branch
git checkout -b feature/new-analyzer

# Push to remote repository
git push origin main

# Pull latest changes
git pull origin main
```

## Architecture Overview

The codebase follows a modular architecture with clear separation of concerns:

### Core Components

- **`src/main.py`**: FastAPI application factory and main entry point
- **`src/detector/core.py`**: Core misinformation detection logic using AI models
- **`src/api/routes.py`**: REST API endpoints for detection, feedback, and educational content
- **`config/settings.py`**: Centralized configuration using Pydantic BaseSettings

### Module Structure

- **`detector/`**: Main detection algorithms and AI model integration
- **`analyzer/`**: Content and source analysis components (content_analyzer, source_analyzer)
- **`educator/`**: User education and explanation generation
- **`api/`**: API layer with routes and middleware

### Key Architectural Patterns

1. **Dependency Injection**: Uses FastAPI's dependency system for detector instances and settings
2. **Async Processing**: Parallel execution of content analysis and source verification
3. **Background Tasks**: Non-blocking storage of results and feedback
4. **Configuration Management**: Environment-based settings with `.env` file support

### Data Flow

1. Content submission via API (`/api/v1/detect`)
2. Parallel analysis of content and sources
3. Risk assessment and credibility scoring
4. AI-generated explanations and recommendations
5. Response with detection results and educational insights

## Google Cloud Integration

The application heavily relies on Google Cloud services:

- **Vertex AI**: Core AI/ML platform for content analysis
- **Cloud Storage**: File and media storage
- **Firestore**: Document database for results and analytics
- **AI Platform**: Machine learning model deployment

### Environment Setup

Required environment variables for Google Cloud:
- `GOOGLE_CLOUD_PROJECT`: GCP project ID
- `GOOGLE_APPLICATION_CREDENTIALS`: Path to service account JSON
- `VERTEX_AI_LOCATION`: Vertex AI region (default: us-central1)

## API Endpoints

### Primary Detection
- `POST /api/v1/detect`: Single content analysis
- `POST /api/v1/batch-detect`: Batch processing (max 10 items)

### Analytics and Feedback
- `GET /api/v1/detection/{id}`: Retrieve previous results
- `POST /api/v1/feedback`: Submit user feedback
- `GET /api/v1/stats`: System metrics

### Educational Content
- `GET /api/v1/educational-content`: Media literacy resources

## Development Notes

### Testing Strategy
- Unit tests for core detection algorithms
- Integration tests for API endpoints
- Mock Google Cloud services in test environment
- Use `pytest-asyncio` for async test functions

### Performance Considerations
- Parallel execution of content and source analysis
- Background task processing for non-critical operations
- Redis caching for repeated queries (configured but not implemented)
- Rate limiting to prevent API abuse

### Error Handling
- Structured logging with `structlog`
- Graceful fallbacks when AI services are unavailable
- Detailed error responses for API debugging

### Security
- Environment-based configuration for sensitive data
- CORS middleware configured (adjust for production)
- Input validation with Pydantic models
- Feature flags for enabling/disabling functionality

## Configuration

The application uses a tiered configuration system:
1. Default values in `Settings` class
2. Environment variables (from `.env` file)
3. Runtime overrides

Key configuration categories:
- Application settings (host, port, debug mode)
- Google Cloud credentials and regions
- API keys for external services
- Feature flags for experimental functionality
- Rate limiting and caching parameters

## Git Setup and Workflow

### Initial Setup
After installing Git, you may need to restart your terminal or add Git to your PATH.

```bash
# Configure Git (first time setup)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Initialize repository if not already done
git init

# Add remote repository
git remote add origin https://github.com/yourusername/misinformation-detector.git
```

### Recommended Workflow
1. Create feature branches for new functionality
2. Use conventional commit messages (feat:, fix:, docs:, etc.)
3. Run code quality checks before committing
4. Consider setting up pre-commit hooks for automated checks

### Commit Message Format
```
type(scope): description

Examples:
feat(detector): add image analysis capability
fix(api): resolve async handling in batch detection
docs: update API documentation
test(analyzer): add unit tests for content analysis
```

## Future Development Areas

Several components are marked as TODO and ready for implementation:
- Result storage and retrieval system
- Comprehensive metrics and analytics
- Educational content management system
- User feedback analysis pipeline
- Advanced caching strategies
- GitHub Actions CI/CD pipeline
- Pre-commit hooks for code quality
