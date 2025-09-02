# Law Firm Chatbot - Phase 1: Data Ingestion Pipeline

A scalable FastAPI-based document processing pipeline for law firm chatbot with Azure integration.

## 🏗️ Architecture Overview

This Phase 1 implementation provides:
- Document upload and processing (PDF, DOC, DOCX, URLs)
- Text extraction and chunking
- Azure OpenAI embeddings generation
- Azure Cognitive Search vector storage
- RESTful APIs for document management

## 📁 Project Structure

```
law-firm-chatbot/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/          # API endpoint handlers
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── core/
│   │   ├── config.py              # Configuration management
│   │   ├── exceptions.py          # Custom exceptions
│   │   ├── logging.py             # Logging configuration
│   │   ├── middleware.py          # Custom middleware
│   │   └── __init__.py
│   ├── models/
│   │   ├── document.py            # Pydantic models
│   │   ├── search.py              # Search models
│   │   └── __init__.py
│   ├── services/
│   │   ├── azure_blob.py          # Azure Blob Storage service
│   │   ├── azure_openai.py        # Azure OpenAI service
│   │   ├── azure_search.py        # Azure Cognitive Search service
│   │   ├── document_processor.py  # Document processing logic
│   │   └── __init__.py
│   ├── utils/
│   │   ├── text_extraction.py     # Text extraction utilities
│   │   ├── chunking.py            # Text chunking utilities
│   │   └── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   └── __init__.py
├── tests/
│   ├── unit/                      # Unit tests
│   ├── integration/               # Integration tests
│   ├── conftest.py               # Pytest configuration
│   └── __init__.py
├── scripts/
│   ├── setup_azure.py            # Azure resource setup
│   └── dev_setup.py              # Development environment setup
├── docs/
│   ├── api.md                     # API documentation
│   ├── deployment.md              # Deployment guide
│   └── azure_setup.md            # Azure setup instructions
├── requirements.txt               # Python dependencies
├── requirements-dev.txt           # Development dependencies
├── Dockerfile                     # Docker configuration
├── docker-compose.yml            # Docker Compose for development
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- Azure subscription
- Docker (optional)

### 2. Environment Setup

```bash
# Clone and navigate to project
cd law-firm-chatbot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copy environment template
copy .env.example .env
```

### 3. Azure Resources Setup

Set up required Azure resources:
- Azure Blob Storage
- Azure OpenAI Service
- Azure Cognitive Search

See `docs/azure_setup.md` for detailed instructions.

### 4. Configuration

Update `.env` file with your Azure credentials:

```env
# Azure Configuration
AZURE_STORAGE_ACCOUNT_NAME=your_storage_account
AZURE_STORAGE_ACCOUNT_KEY=your_storage_key
AZURE_BLOB_CONTAINER_NAME=documents

AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com/
AZURE_OPENAI_API_KEY=your_openai_key
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_EMBEDDING_MODEL=text-embedding-ada-002

AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_ADMIN_KEY=your_search_key
AZURE_SEARCH_INDEX_NAME=documents-index

# API Configuration
API_KEY=your_api_key_here
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=50
```

### 5. Run the Application

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Docker
docker-compose up --build
```

### 6. API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/upload` | Upload documents |
| POST | `/api/v1/documents/process-url` | Process website URL |
| GET | `/api/v1/documents` | List all documents |
| GET | `/api/v1/documents/{doc_id}` | Get document details |
| DELETE | `/api/v1/documents/{doc_id}` | Delete document |
| GET | `/api/v1/documents/{doc_id}/chunks` | Get document chunks |
| POST | `/api/v1/search` | Search documents |
| GET | `/api/v1/health` | Health check |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
```

## 🔧 Development

### Code Quality
```bash
# Format code
black app/
isort app/

# Lint code
flake8 app/
mypy app/
```

### Pre-commit Hooks
```bash
pre-commit install
pre-commit run --all-files
```

## 🚀 Deployment

See `docs/deployment.md` for production deployment instructions.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions, please create an issue in the repository.

---

**Next Phases:**
- Phase 2: Voice integration with Azure Speech Services
- Phase 3: React.js frontend (admin dashboard and user chat interface)
