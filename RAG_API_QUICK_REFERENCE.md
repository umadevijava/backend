# RAG Pipeline API Quick Reference

## Overview
The RAG (Retrieval-Augmented Generation) pipeline provides intelligent, context-aware responses for tourism queries. It combines document retrieval with LLM generation for accurate, grounded answers.

---

## Quick Start

### 1. Initialize Pipeline
```bash
curl -X POST http://localhost:8000/api/v1/rag/initialize
```

**Response:**
```json
{
  "status": "success",
  "document_count": 42,
  "chunk_count": 1250,
  "embedding_dimension": 384,
  "last_indexed": "2024-12-15T10:30:45.123456"
}
```

### 2. Check Status
```bash
curl http://localhost:8000/api/v1/rag/status
```

**Response:**
```json
{
  "is_indexed": true,
  "document_count": 42,
  "chunk_count": 1250,
  "last_indexed": "2024-12-15T10:30:45.123456"
}
```

### 3. Ask a Question
```bash
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the best restaurants in Paris?",
    "top_k": 5,
    "evaluate": false
  }'
```

**Response:**
```json
{
  "status": "success",
  "query": "What are the best restaurants in Paris?",
  "response": "Paris is renowned for its world-class dining establishments...",
  "response_length": 1245,
  "meets_minimum_length": true,
  "expanded_queries": [
    "What are the best restaurants in Paris?",
    "Fine dining in Paris",
    "Best dining Paris",
    "restaurants Paris"
  ],
  "retrieved_chunks_count": 5,
  "retrieved_chunks": [
    {
      "id": "chunk_124",
      "content": "Paris offers exceptional dining...",
      "relevance_score": 0.95,
      "source": "paris.txt"
    }
  ],
  "timestamp": "2024-12-15T10:35:22.456789"
}
```

---

## API Endpoints

### 1. **GET** `/api/v1/rag/status`
Get the current status of the RAG pipeline.

**Request:**
```bash
curl http://localhost:8000/api/v1/rag/status
```

**Response:**
```json
{
  "is_indexed": true,
  "document_count": 42,
  "chunk_count": 1250,
  "last_indexed": "2024-12-15T10:30:45.123456",
  "data_folder": "data",
  "groq_available": true
}
```

**Status Codes:**
- `200`: Success
- `500`: Server error

---

### 2. **POST** `/api/v1/rag/initialize`
Initialize or reinitialize the RAG pipeline.

**Request Parameters:**
```bash
curl -X POST "http://localhost:8000/api/v1/rag/initialize?force_reindex=false"
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `force_reindex` | bool | false | Force full reindex even if already indexed |

**Response:**
```json
{
  "status": "success|already_indexed|no_documents|error",
  "document_count": 42,
  "chunk_count": 1250,
  "last_indexed": "2024-12-15T10:30:45.123456"
}
```

**Status Codes:**
- `200`: Success
- `400`: Invalid parameters
- `500`: Server error

---

### 3. **POST** `/api/v1/rag/chat`
Process a user query through the RAG pipeline.

**Request Body:**
```json
{
  "query": "What are the best restaurants in Delhi?",
  "top_k": 5,
  "evaluate": false
}
```

**Request Parameters:**
| Field | Type | Default | Required | Description |
|-------|------|---------|----------|-------------|
| `query` | string | - | ✓ | User's question |
| `top_k` | integer | 5 | ✗ | Number of context chunks (max 20) |
| `evaluate` | boolean | false | ✗ | Enable response evaluation |

**Response:**
```json
{
  "status": "success|error",
  "query": "What are the best restaurants in Delhi?",
  "response": "Delhi has an incredible food scene with...",
  "response_length": 1523,
  "meets_minimum_length": true,
  "expanded_queries": [
    "What are the best restaurants in Delhi?",
    "Fine dining restaurants Delhi",
    "Best dining Delhi"
  ],
  "retrieved_chunks_count": 5,
  "retrieved_chunks": [
    {
      "id": "chunk_45",
      "content": "Delhi's restaurant scene...",
      "relevance_score": 0.96,
      "source": "delhi_restaurants.pdf",
      "page": 1,
      "query_used": "restaurants Delhi"
    }
  ],
  "evaluation": {
    "metrics": {
      "faithfulness": 0.95,
      "groundedness": 0.92,
      "context_relevancy": 0.88,
      "answer_relevancy": 0.96
    },
    "overall_score": 0.93,
    "meets_minimum_length": true
  },
  "timestamp": "2024-12-15T10:35:22.456789"
}
```

**Status Codes:**
- `200`: Success
- `400`: Invalid query or not initialized
- `500`: Server error

---

### 4. **POST** `/api/v1/rag/reindex`
Force reindex all documents.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/rag/reindex
```

**Response:**
```json
{
  "status": "success|error",
  "document_count": 42,
  "chunk_count": 1250,
  "last_indexed": "2024-12-15T10:40:15.789012"
}
```

**Status Codes:**
- `200`: Success
- `500`: Server error

---

## Advanced Usage

### Query with Evaluation
Enable RAGAS metrics for response quality assessment:

```bash
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Best attractions in Tokyo?",
    "top_k": 10,
    "evaluate": true
  }' | jq '.evaluation'
```

**Metrics Explanation:**
| Metric | Range | Meaning |
|--------|-------|---------|
| **faithfulness** | 0-1 | Response only uses provided context (no hallucinations) |
| **groundedness** | 0-1 | Each claim is backed by evidence from context |
| **context_relevancy** | 0-1 | Retrieved context is relevant to the query |
| **answer_relevancy** | 0-1 | Response directly addresses the question |
| **overall_score** | 0-1 | Weighted average of all metrics |

### Custom top_k Parameter
Retrieve more context chunks for complex queries:

```bash
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me about historical sites in India",
    "top_k": 15,
    "evaluate": false
  }'
```

---

## Response Details

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Operation status (success\|error) |
| `query` | string | User's original question |
| `response` | string | Generated response text |
| `response_length` | integer | Length of response in characters |
| `meets_minimum_length` | boolean | Whether response ≥ 1000 chars |
| `expanded_queries` | array | Query variations used for retrieval |
| `retrieved_chunks_count` | integer | Number of context chunks retrieved |
| `retrieved_chunks` | array | Retrieved context with relevance scores |
| `evaluation` | object | (Optional) RAGAS evaluation metrics |
| `timestamp` | string | ISO 8601 timestamp |

### Retrieved Chunk Structure

```json
{
  "id": "chunk_124",
  "content": "The actual text content of the chunk...",
  "relevance_score": 0.95,
  "source": "paris_guide.txt",
  "page": 3,
  "query_used": "best restaurants Paris"
}
```

---

## Error Handling

### Common Errors

**1. RAG Not Initialized**
```json
{
  "status": "error",
  "error": "RAG pipeline not initialized. Call /api/v1/rag/initialize first."
}
```
*Solution:* Call `/api/v1/rag/initialize` first

**2. Empty Query**
```json
{
  "status": "error",
  "error": "Query cannot be empty"
}
```
*Solution:* Provide a non-empty query string

**3. No Documents Found**
```json
{
  "status": "no_documents",
  "document_count": 0,
  "chunk_count": 0
}
```
*Solution:* Add documents to the `data/` folder and call initialize

**4. LLM API Error**
```json
{
  "status": "error",
  "error": "Error generating response: API key invalid"
}
```
*Solution:* Check GROQ_API_KEY environment variable

---

## Usage Examples

### JavaScript/Fetch
```javascript
// Initialize
await fetch('http://localhost:8000/api/v1/rag/initialize', {
  method: 'POST'
});

// Query
const response = await fetch('http://localhost:8000/api/v1/rag/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    query: 'Best hotels in Rome?',
    top_k: 5,
    evaluate: true
  })
});

const result = await response.json();
console.log(result.response);      // Generated response
console.log(result.evaluation);    // Quality metrics
```

### Python/Requests
```python
import requests

# Initialize
requests.post('http://localhost:8000/api/v1/rag/initialize')

# Query
response = requests.post(
  'http://localhost:8000/api/v1/rag/chat',
  json={
    'query': 'Top attractions in Bangkok?',
    'top_k': 5,
    'evaluate': True
  }
)

data = response.json()
print(data['response'])      # Generated response
print(data['evaluation'])    # Quality metrics
```

### Bash/cURL
```bash
#!/bin/bash

# Initialize
curl -X POST http://localhost:8000/api/v1/rag/initialize

# Query with evaluation
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Best beaches in Thailand?",
    "top_k": 5,
    "evaluate": true
  }' | jq '.'

# Check status
curl http://localhost:8000/api/v1/rag/status | jq '.'
```

---

## Performance Tips

1. **Batch Queries**: Process multiple queries sequentially rather than in parallel
2. **Optimal top_k**: Use 5 for most queries, increase to 10-15 for complex topics
3. **Disable Evaluation**: Set `evaluate: false` for faster responses unless metrics needed
4. **Reindex Frequency**: Reindex only after adding/modifying documents
5. **Cache Results**: Cache frequently asked questions at the frontend

---

## Configuration Options

Environment variables in `.env`:

```bash
# Data folder
RAG_DATA_FOLDER=data

# Chunking
RAG_CHUNK_SIZE=500
RAG_CHUNK_OVERLAP=100

# Retrieval
RAG_TOP_K_DEFAULT=5

# Response
RAG_MIN_RESPONSE_LENGTH=1000

# Evaluation
RAG_ENABLE_EVALUATION=false
```

---

## Troubleshooting

**Q: Query returns no results**
- A: Ensure documents are added to `data/` folder
- A: Check that documents are tourism-related
- A: Try increasing `top_k` parameter

**Q: Response is too short**
- A: Check `RAG_MIN_RESPONSE_LENGTH` configuration
- A: Try different query phrasing
- A: Ensure sufficient relevant context exists

**Q: Evaluation scores are low**
- A: Add more relevant training data
- A: Check document quality
- A: Review generated response for clarity

**Q: API returns 500 error**
- A: Check backend logs
- A: Verify GROQ_API_KEY is set
- A: Ensure vector database folder exists

---

## Architecture Overview

```
User Query
    ↓
Query Expansion (3-5 variations)
    ↓
Embedding Generation (384-dim vectors)
    ↓
Vector DB Search (Cosine Similarity)
    ↓
Context Ranking (by relevance)
    ↓
Grounded Prompt Formation
    ↓
Groq LLM Processing
    ↓
Response Validation (≥1000 chars)
    ↓
[Optional] RAGAS Evaluation
    ↓
Response to User
```

---

## Support & Documentation

- **Full Documentation**: See `RAG_PIPELINE_COMPLETE.md`
- **Architecture Details**: See `ARCHITECTURE.md`
- **API Documentation**: Visit `http://localhost:8000/docs` (Swagger)
- **Alternative Docs**: Visit `http://localhost:8000/redoc` (ReDoc)
