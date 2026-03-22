# RAG (Retrieval-Augmented Generation) Implementation Guide

## Overview

This tourism guide chatbot now uses RAG to provide accurate, context-aware responses about tourist places in Andhra Pradesh. The system retrieves relevant information from the PDF and formats it using Groq's LLaMA 3 model.

## Quick Start

### 1. Prerequisites

Ensure all dependencies are installed:
```bash
cd backend
pip install -r requirements.txt
```

The PDF file should be in the root directory:
- `d:\TOURISM_GUIDE_CHATBOT\tourist-places-in-andhra-pradesh_compress.pdf`

### 2. Initialize RAG System

```bash
cd backend
python initialize_rag.py
```

Expected output:
```
🎯 Initializing RAG System for Tourism Guide Chatbot
📊 RAG System Initialization Results:
   ✓ Total Places Loaded: XXX
   ✓ Vector Database Available: Yes
   ✓ Embedding Model Available: Yes
   ✓ Places Indexed in Vector DB: XXX
✅ RAG System Successfully Initialized!
```

### 3. Start the Backend Server

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### 4. Test with Sample Queries

Use the `/api/v1/chat/message` endpoint:

```bash
curl -X POST "http://localhost:8000/api/v1/chat/message" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Tell me about Tirupati temple",
    "session_id": "test-session"
  }'
```

## How RAG Works

### System Flow

```
User Query
    ↓
Detect Intent (Is it about places in Andhra Pradesh?)
    ↓
RAG Search (Find relevant places using vector similarity)
    ↓
Format Response (Use Groq LLaMA 3 to create natural language)
    ↓
Return Response to User
```

### Key Components

#### 1. **PDF Extractor** (`pdf_extractor.py`)
- Reads the PDF file using `pdfplumber`
- Extracts text content from each page
- Parses tourist places into structured data
- Classifies places by type: Religious, Beach, Historical, Natural, Museum, Nature, etc.
- Extracts location information and maps to districts

**Output Data Structure:**
```python
{
    "name": "Tirupati Temple",
    "description": "One of the most visited temples in India...",
    "location": "Tirupati",
    "district": "Chittoor",
    "state": "Andhra Pradesh",
    "type": "Religious",
    "relevance_score": 0.95
}
```

#### 2. **RAG Service** (`rag_service.py`)
- **Initialization:**
  - Loads sentence-transformers embedding model (all-MiniLM-L6-v2)
  - Initializes ChromaDB for vector storage
  - Creates persistent collection for tourist places

- **Indexing:**
  - Converts each place's text to embeddings
  - Stores embeddings in ChromaDB with metadata
  - Creates searchable vectors

- **Search:**
  - **Vector Search:** Uses semantic similarity to find relevant places
    - Generates embedding for user query
    - Searches ChromaDB for similar vectors
    - Returns results ranked by relevance score
  
  - **Keyword Search:** Fallback method if vector search fails
    - Searches place names, descriptions, and locations
    - Calculates relevance based on match type
    - Returns top matches

#### 3. **ChatBot Integration** (`chatbot.py`)
When processing a user message:

1. **RAG Database Search** (Priority)
   ```python
   # First, check if query is about Andhra Pradesh places
   rag_context = self._search_rag_database(user_input)
   if rag_context:
       return await self._format_rag_response(user_input, rag_context)
   ```

2. **Intent Detection** (Secondary)
   - If not an AP place query, detect intent
   - Route to appropriate data source

3. **Response Formatting**
   - Use Groq LLaMA 3 to format RAG results naturally
   - If Groq unavailable, provide formatted fallback

#### 4. **Response Formatter** (`response_formatter.py`)
Creates natural language responses using Groq LLaMA 3:

```python
# System prompt tailors response based on intent
system_prompt = "You are a knowledgeable tourism guide..."

# Context includes RAG results
user_message = f"""
User asked: {query}
Available tourist place data:
{rag_results}

Please provide a helpful, engaging response...
"""

# Groq generates natural response
response = groq_client.chat.completions.create(messages=[...])
```

## Configuration

### Environment Variables (`.env`)

```bash
# Groq API
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=llama-3-70b-versatile

# Database paths
SUPABASE_URL=your-supabase-url
SUPABASE_KEY=your-supabase-key

# Weather API (optional)
OPENWEATHER_API_KEY=your-openweather-api-key
```

### Storage Locations

- **Vector Database:** `backend/data/chroma/`
- **Session Data:** In-memory (can be persisted to Supabase)
- **Logs:** Console output with INFO level

## Example Queries

### Query Type 1: Specific Place
```
User: "Tell me about Tirupati temple"
RAG Search: Finds "Tirupati Temple" with high relevance
Response: "Tirupati Temple is one of the most visited temples in India, 
          located in Chittoor district. It's known for its architecture 
          and spiritual significance..."
```

### Query Type 2: Place Category
```
User: "What are the beaches in Andhra Pradesh?"
RAG Search: Filters by type "Beach" and location-based
Response: "Andhra Pradesh has several beautiful beaches including 
          Visakhapatnam Beach, Rushikonda, and Vijayawada Beach..."
```

### Query Type 3: Exploration
```
User: "Tell me about historical monuments"
RAG Search: Filters by type "Historical"
Response: "Andhra Pradesh is rich in historical monuments like 
          Kondapalli Fort, Warangal Fort, and ancient temples..."
```

### Query Type 4: District-Based
```
User: "Tourist attractions in Visakhapatnam"
RAG Search: Filters by location "Visakhapatnam"
Response: "Visakhapatnam offers diverse attractions including beaches, 
          temples, and natural wonders..."
```

## Monitoring & Debugging

### Check RAG Statistics

```python
from app.services.rag_manager import get_rag_service

rag = get_rag_service()
stats = rag.get_statistics()
print(f"Total Places: {stats['total_places']}")
print(f"Vector DB Available: {stats['vector_db_available']}")
print(f"Embeddings Ready: {stats['embedding_model_available']}")
print(f"Indexed Items: {stats['places_indexed']}")
```

### Test Search Function

```python
results = rag.search_places("Tirupati temple", top_k=3)
for place in results:
    print(f"{place['name']} - {place['relevance_score']:.2%}")
```

### Common Issues

| Issue | Solution |
|-------|----------|
| PDF not found | Check file path in root directory |
| No places extracted | Verify pdfplumber installation: `pip install pdfplumber` |
| Embedding model error | Update: `pip install --upgrade sentence-transformers` |
| ChromaDB connection error | Delete `backend/data/chroma/` and reinitialize |
| Empty RAG results | PDF may not contain expected data; check PDF content |

## Performance Optimization

### Vector Database Caching
- ChromaDB stores vectors persistently
- Subsequent searches don't require re-embedding
- Typical search latency: 50-200ms

### Embedding Generation
- Sentence Transformers embedding takes ~100-300ms per query
- Model is loaded once and reused
- Uses CPU (GPU available with CUDA support)

### Response Formatting
- Groq API call takes ~1-3 seconds
- Async/await prevents blocking
- Fallback to keyword search if API fails

## Advanced Configuration

### Custom Embedding Model

```python
# In rag_service.py, change:
self.embedding_model = SentenceTransformer('model-name')

# Options:
# - 'all-MiniLM-L6-v2'      # Fast, 384 dimensions (default)
# - 'all-mpnet-base-v2'      # Better quality, 768 dimensions
# - 'paraphrase-MiniLM-L6-v2' # For paraphrase detection
```

### ChromaDB Storage

```python
# Use in-memory database (for testing):
self.chroma_client = chromadb.EphemeralClient()

# Use persistent storage (for production):
self.chroma_client = chromadb.PersistentClient(path="./data/chroma")
```

### LLM Settings

```python
# Adjust response generation
response = groq_client.chat.completions.create(
    messages=[...],
    model="llama-3-70b-versatile",
    temperature=0.7,      # 0-1, higher = more creative
    max_tokens=500,       # Response length
    top_p=0.9,           # Nucleus sampling
)
```

## API Endpoints

### Chat Message
```
POST /api/v1/chat/message
Content-Type: application/json

Request:
{
    "text": "Your question about Andhra Pradesh",
    "session_id": "optional-session-id"
}

Response:
{
    "response": "The chatbot's response using RAG...",
    "status": "success",
    "session_id": "session-id",
    "intent": "destination",
    "confidence": 0.95,
    "message_count": 1
}
```

### Detect Intent
```
POST /api/v1/chat/detect-intent
Content-Type: application/json

Request:
{
    "text": "Tell me about temples in Andhra Pradesh"
}

Response:
{
    "intent": "destination",
    "confidence": 0.90,
    "entity": "temples",
    "raw_query": "Tell me about temples..."
}
```

### Get History
```
GET /api/v1/chat/session/{session_id}/history

Response:
{
    "session_id": "session-id",
    "message_count": 5,
    "history": [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
    ],
    "status": "success"
}
```

## Next Steps

1. ✅ Initialize RAG system: `python initialize_rag.py`
2. ✅ Start backend server: `python -m uvicorn app.main:app --reload`
3. ✅ Test with sample queries using the API
4. ✅ Integrate frontend with `/api/v1/chat/message` endpoint
5. ✅ Monitor RAG performance and adjust as needed

## Support & Troubleshooting

For issues with:
- **PDF Extraction:** Check `backend/GROQ_FILE_MANIFEST.md`
- **RAG System:** Run `initialize_rag.py` with debug logging
- **API Issues:** Check logs at startup: `python -m uvicorn app.main:app --reload`
- **Groq Integration:** Verify `GROQ_API_KEY` in `.env`

## References

- [Sentence Transformers](https://www.sbert.net/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Groq API](https://console.groq.com/)
- [pdfplumber](https://github.com/jsvine/pdfplumber)
