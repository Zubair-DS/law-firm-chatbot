# API Documentation

## Overview

The Law Firm Chatbot API provides endpoints for document management and search functionality. This is Phase 1 of the system focusing on data ingestion and processing.

## Base URL

- Development: `http://localhost:8000`
- Production: `https://your-domain.com`

## Authentication

All API endpoints (except health checks) require authentication using an API key.

### API Key Authentication

Include the API key in the request header:

```http
X-API-Key: your_api_key_here
```

Or as a Bearer token:

```http
Authorization: Bearer your_api_key_here
```

## Endpoints

### Health Check

#### GET `/api/v1/health`

Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "environment": "development"
}
```

#### GET `/api/v1/health/detailed`

Detailed health check including Azure services status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "environment": "development",
  "services": {
    "blob_storage": {
      "status": "healthy",
      "container": "documents"
    },
    "azure_openai": {
      "status": "healthy",
      "model": "text-embedding-ada-002",
      "embedding_dimensions": 1536
    },
    "cognitive_search": {
      "status": "healthy",
      "index_name": "documents-index",
      "total_documents": 150
    }
  }
}
```

### Document Management

#### POST `/api/v1/documents/upload`

Upload and process a document.

**Request:**
- Content-Type: `multipart/form-data`
- Headers: `X-API-Key: your_api_key`

**Parameters:**
- `file` (required): Document file (PDF, DOC, DOCX)
- `metadata` (optional): JSON string with additional metadata

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "X-API-Key: your_api_key" \
  -F "file=@contract.pdf" \
  -F 'metadata={"category":"contract","department":"legal"}'
```

**Response:**
```json
{
  "id": "doc_123456",
  "filename": "contract.pdf",
  "file_type": "pdf",
  "status": "completed",
  "upload_date": "2024-01-01T00:00:00Z",
  "processed_date": "2024-01-01T00:01:00Z",
  "chunk_count": 25,
  "total_tokens": 8500,
  "metadata": {
    "category": "contract",
    "department": "legal"
  }
}
```

#### POST `/api/v1/documents/process-url`

Process a website URL.

**Request:**
```json
{
  "url": "https://example.com/legal-document.html",
  "metadata": {
    "category": "policy",
    "source": "company_website"
  }
}
```

**Response:**
```json
{
  "id": "doc_789012",
  "filename": "url_doc_789012.html",
  "file_type": "url",
  "status": "completed",
  "upload_date": "2024-01-01T00:00:00Z",
  "processed_date": "2024-01-01T00:02:00Z",
  "chunk_count": 15,
  "total_tokens": 4200,
  "metadata": {
    "category": "policy",
    "source": "company_website"
  }
}
```

#### GET `/api/v1/documents`

List all documents with pagination.

**Parameters:**
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 10, max: 100)
- `file_type` (optional): Filter by file type

**Response:**
```json
{
  "documents": [
    {
      "id": "doc_123456",
      "filename": "contract.pdf",
      "file_type": "pdf",
      "status": "completed",
      "upload_date": "2024-01-01T00:00:00Z",
      "chunk_count": 25,
      "total_tokens": 8500
    }
  ],
  "total": 50,
  "page": 1,
  "page_size": 10,
  "total_pages": 5
}
```

#### GET `/api/v1/documents/{document_id}`

Get details of a specific document.

**Response:**
```json
{
  "id": "doc_123456",
  "filename": "contract.pdf",
  "file_type": "pdf",
  "status": "completed",
  "upload_date": "2024-01-01T00:00:00Z",
  "processed_date": "2024-01-01T00:01:00Z",
  "chunk_count": 25,
  "total_tokens": 8500,
  "metadata": {
    "category": "contract",
    "department": "legal"
  }
}
```

#### DELETE `/api/v1/documents/{document_id}`

Delete a document and all its associated data.

**Response:**
```json
{
  "id": "doc_123456",
  "message": "Document successfully deleted",
  "deleted_at": "2024-01-01T00:05:00Z"
}
```

#### GET `/api/v1/documents/{document_id}/chunks`

Get all chunks for a specific document.

**Response:**
```json
{
  "chunks": [
    {
      "id": "doc_123456_chunk_0",
      "document_id": "doc_123456",
      "chunk_index": 0,
      "text": "This is the first chunk of text...",
      "token_count": 150,
      "metadata": {
        "filename": "contract.pdf",
        "page": 1
      }
    }
  ],
  "total": 25,
  "document_id": "doc_123456"
}
```

### Search

#### POST `/api/v1/search`

Search documents using text and/or vector search.

**Request:**
```json
{
  "query": "contract termination clauses",
  "filters": {
    "file_type": ["pdf", "docx"],
    "category": "contract"
  },
  "top_k": 10,
  "search_type": "hybrid"
}
```

**Parameters:**
- `query` (required): Search query text
- `filters` (optional): Filters to apply
- `top_k` (optional): Number of results (default: 10, max: 100)
- `search_type` (optional): "vector", "keyword", or "hybrid" (default: "hybrid")

**Response:**
```json
{
  "query": "contract termination clauses",
  "results": [
    {
      "document_id": "doc_123456",
      "chunk_id": "doc_123456_chunk_5",
      "chunk_index": 5,
      "text": "This contract may be terminated by either party...",
      "score": 0.89,
      "metadata": {
        "page": 3
      },
      "document_metadata": {
        "filename": "contract.pdf",
        "file_type": "pdf"
      },
      "highlights": ["terminated", "contract"]
    }
  ],
  "total_results": 15,
  "search_time_ms": 125.5,
  "search_type": "hybrid",
  "filters_applied": {
    "file_type": ["pdf", "docx"],
    "category": "contract"
  }
}
```

#### GET `/api/v1/search/quick`

Quick search endpoint for simple queries.

**Parameters:**
- `q` (required): Search query
- `limit` (optional): Number of results (default: 5, max: 20)
- `search_type` (optional): Search type (default: "hybrid")

**Example:**
```bash
curl "http://localhost:8000/api/v1/search/quick?q=termination&limit=5" \
  -H "X-API-Key: your_api_key"
```

## Error Handling

The API uses standard HTTP status codes and returns detailed error information.

### Error Response Format

```json
{
  "error": "Error message",
  "details": {
    "field": "Additional error details"
  },
  "request_id": "req_123456"
}
```

### Common Error Codes

- `400 Bad Request`: Invalid input data
- `401 Unauthorized`: Missing or invalid API key
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

## Rate Limiting

- Default: 100 requests per minute per IP
- Rate limit headers included in responses:
  - `X-RateLimit-Limit`: Request limit
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Reset time

## File Upload Limits

- Maximum file size: 50MB (configurable)
- Supported formats: PDF, DOC, DOCX
- Maximum URL content size: 10MB

## Response Headers

All responses include:
- `X-Request-ID`: Unique request identifier
- `X-Process-Time`: Processing time in seconds

## SDKs and Examples

### Python Example

```python
import requests

# Upload document
files = {'file': open('contract.pdf', 'rb')}
headers = {'X-API-Key': 'your_api_key'}
response = requests.post(
    'http://localhost:8000/api/v1/documents/upload',
    files=files,
    headers=headers
)

# Search documents
search_data = {
    'query': 'contract terms',
    'top_k': 5
}
response = requests.post(
    'http://localhost:8000/api/v1/search',
    json=search_data,
    headers=headers
)
```

### JavaScript Example

```javascript
// Upload document
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('/api/v1/documents/upload', {
  method: 'POST',
  headers: {
    'X-API-Key': 'your_api_key'
  },
  body: formData
});

// Search documents
fetch('/api/v1/search', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': 'your_api_key'
  },
  body: JSON.stringify({
    query: 'contract terms',
    top_k: 5
  })
});
```
