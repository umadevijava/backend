# RAG Pipeline Implementation Complete

## Overview

A production-ready **Retrieval-Augmented Generation (RAG)** pipeline has been successfully implemented for the Tourism Guide Chatbot. The pipeline processes user queries through multiple stages of AI processing to generate accurate, context-grounded responses.

## Architecture Components

### 1. **Data Ingestion Module** (`data_ingestion.py`)
- **Purpose**: Reads and ingests all documents from the data folder
- **Supported Formats**: PDF, TXT, Markdown
- **Features**:
  - Automatic document discovery
  - Metadata extraction (source filename, page number, document type)
  - Graceful error handling with fallbacks
  - Extracts text from PDFs using pdfplumber
- **Output**: List of documents with content and metadata

### 2. **Chunking Module** (`chunking.py`)
- **Purpose**: Splits documents into overlapping chunks for better retrieval
- **Configuration**:
  - Default chunk size: 500 characters
  - Default overlap: 100 characters
- **Algorithm**: Sentence-aware splitting to preserve semantic meaning
- **Features**:
  - Maintains context at chunk boundaries via overlap
  - Tracks chunk_id and original document metadata
  - Prevents orphaned text snippets
- **Output**: List of chunks with chunk_id, content, and metadata

### 3. **Embedding Service** (`embeddings.py`)
- **Purpose**: Converts text into 384-dimensional semantic vectors
- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Dimensions**: 384-dimensional vectors
- **Features**:
  - Batch embedding processing for efficiency
  - Cosine similarity calculation for relevance scoring
  - Fallback zero-vector mode if model unavailable
  - Same model for chunks and queries (critical for consistency)
- **Output**: Numpy arrays of dimension 384

### 4. **Vector Database** (`vector_database.py`)
- **Purpose**: Stores and retrieves embeddings using semantic similarity
- **Backend Options**:
  - **Primary**: ChromaDB (persistent storage at `data/vector_db/`)
  - **Fallback**: In-memory dictionary (for testing/development)
- **Features**:
  - Cosine similarity search for top-k retrieval
  - Metadata filtering support
  - Automatic fallback if ChromaDB unavailable
  - Database statistics (size, embedding count, backend info)
- **Retrieval**: Returns top-k most similar chunks with relevance scores

### 5. **Query Expansion Module** (`query_expansion.py`)
- **Purpose**: Creates multiple query variations to improve retrieval coverage
- **Strategies**:
  1. **Synonym Expansion**: hotel→accommodation, restaurant→dining, etc.
  2. **Sub-query Extraction**: Splits compound queries by AND/OR
  3. **Keyword Extraction**: Extracts key concepts (filters 50+ stop words)
- **Output**: List of 3-5 expanded query variations
- **Benefit**: Handles diverse phrasings of the same query

### 6. **Prompt Template Module** (`prompt_template.py`)
- **Purpose**: Creates grounded prompts and evaluation criteria
- **Core Features**:
  - **SYSTEM_PROMPT**: Tourism guide context with instructions
  - **RAG Prompt Creation**: Formats context chunks with relevance scores
  - **Response Requirements**: Minimum 1000 characters, multiple sections
  - **Evaluation Prompts**: 6 RAGAS metrics for response validation
    1. **Faithfulness** (0-1): Response only uses provided context
    2. **Groundedness** (0-1): Claims backed by evidence
    3. **Context Relevancy** (0-1): Retrieved context answers query
    4. **Answer Relevancy** (0-1): Response addresses user's question
    5. **Coherence** (0-1): Organization and clarity
    6. **Completeness** (0-1): Coverage of query aspects
- **Output**: Formatted prompt string + evaluation metrics

### 7. **Evaluation Module** (`evaluation.py`)
- **Purpose**: Validates RAG responses across 6 RAGAS metrics
- **Metrics**:
  - Faithfulness (via Groq LLM scoring)
  - Groundedness (context validation)
  - Context Relevancy (embedding similarity)
  - Answer Relevancy (query-response alignment)
  - Coherence (structural evaluation)
  - Completeness (coverage assessment)
- **Features**:
  - Groq LLM-based scoring (0-1 scale)
  - Heuristic fallbacks when LLM unavailable
  - Weighted metric calculation for overall score
  - Minimum response length validation (1000 chars)
- **Output**: Evaluation report with 6 scores + overall score

### 8. **RAG Orchestrator** (`orchestrator.py`)
- **Purpose**: Orchestrates complete RAG pipeline from query to evaluation
- **Flow**:
  1. **Initialize**: Ingest → Chunk → Embed → Store (one-time)
  2. **Query Processing**:
     - Expand query with multiple variations
     - Embed all expanded queries
     - Search vector DB with each expansion
     - Deduplicate and rank by relevance
     - Create grounded prompt
     - Call Groq LLM for generation
     - (Optional) Evaluate response across 6 metrics
- **Features**:
  - Singleton pattern for service instance
  - Comprehensive logging at each stage
  - State tracking (indexed, count, timestamps)
  - Graceful error handling with detailed messages
  - Optional response evaluation
- **Output**: Complete response with metadata, context, and evaluation

### 9. **API Routes** (`routes/rag.py`)
- **Purpose**: FastAPI endpoints exposing RAG functionality
- **Endpoints**:
  - **GET `/api/v1/rag/status`**: Get pipeline status
  - **POST `/api/v1/rag/initialize`**: Initialize/reindex pipeline
  - **POST `/api/v1/rag/chat`**: Process user query
  - **POST `/api/v1/rag/reindex`**: Force full reindex
  - **GET `/api/v1/rag/evaluate/{response_id}`**: Get evaluation (future)
- **Features**:
  - Request validation (Pydantic models)
  - Error handling with proper HTTP codes
  - Automatic startup initialization
  - Top-k configurable per query (default 5, max 20)
  - Optional evaluation per query

## Data Flow Diagram

```
┌─────────────────────────────────────┐
│   USER QUERY                        │
│   "Best restaurants in Delhi?"      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   QUERY EXPANSION                   │
│  - Synonyms: restaurant→dining      │
│  - Sub-queries: Delhi restaurants   │
│  - Keywords: best, restaurants      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   EMBEDDING (same model as chunks)  │
│   [384-dimensional vectors × 3-5]   │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   VECTOR DB SEARCH                  │
│   Cosine similarity → top-5 chunks   │
│   with relevance scores              │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   CONTEXT FORMATTING                │
│   Format chunks with scores:        │
│   Chunk 1 (0.92): "Taj Mahal..."    │
│   Chunk 2 (0.88): "Restaurant..."   │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   GROUNDED PROMPT                   │
│   System: "You are tourism guide"   │
│   Context: [formatted chunks]       │
│   User Query: [original query]      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   GROQ LLM GENERATION               │
│   Model: gemma-7b-it                │
│   Temperature: 0.7                  │
│   Max tokens: 2000                  │
│   Min response: 1000 characters     │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   RESPONSE EVALUATION (optional)    │
│   - Faithfulness: 0.95              │
│   - Groundedness: 0.92              │
│   - Context Relevancy: 0.88         │
│   - Answer Relevancy: 0.96          │
│   - Coherence: 0.90                 │
│   - Completeness: 0.89              │
│   Overall Score: 0.92               │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   RESPONSE RETURNED                 │
│  with context, metadata,            │
│  evaluation scores, timestamps      │
└─────────────────────────────────────┘
```

## Configuration

The RAG pipeline is configured through environment variables (see `config/rag_config.py`):

```bash
# Data
RAG_DATA_FOLDER=data

# Chunking
RAG_CHUNK_SIZE=500
RAG_CHUNK_OVERLAP=100

# Embeddings
RAG_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Vector Database
RAG_VECTOR_DB_PATH=data/vector_db
RAG_VECTOR_DB_BACKEND=chromadb

# Retrieval
RAG_TOP_K_DEFAULT=5
RAG_TOP_K_MAX=20

# LLM
RAG_LLM_MODEL=gemma-7b-it
RAG_LLM_TEMPERATURE=0.7
RAG_LLM_MAX_TOKENS=2000

# Response
RAG_MIN_RESPONSE_LENGTH=1000

# Evaluation
RAG_ENABLE_EVALUATION=false
RAG_EVALUATION_MODEL=gemma-7b-it
```

## Usage Examples

### 1. Initialize RAG Pipeline
```bash
curl -X POST http://localhost:8000/api/v1/rag/initialize
```

### 2. Query RAG Pipeline
```bash
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the best restaurants in Delhi?",
    "top_k": 5,
    "evaluate": true
  }'
```

### 3. Get Status
```bash
curl http://localhost:8000/api/v1/rag/status
```

### 4. Force Reindex
```bash
curl -X POST http://localhost:8000/api/v1/rag/reindex
```

## Key Features

### ✅ Real-time Data Processing
- Automatic document discovery from `data` folder
- Supports PDF, TXT, and Markdown formats
- Graceful fallback mechanisms

### ✅ Semantic Search
- 384-dimensional embeddings via SentenceTransformers
- Same embedding model for queries and chunks (critical!)
- Cosine similarity-based retrieval
- Relevance scoring for each retrieved chunk

### ✅ Context-Aware Generation
- Grounded prompts with retrieved context
- 1000+ character minimum responses
- Tourism guide system prompt for domain expertise

### ✅ Query Optimization
- Query expansion with 3 strategies
- Synonym-based alternatives
- Sub-query extraction for complex questions

### ✅ Response Validation
- 6 RAGAS metrics for quality assessment
- Faithfulness (no hallucinations)
- Groundedness (evidence-backed claims)
- Context relevancy assessment
- Answer relevancy scoring
- Coherence and completeness checks

### ✅ Production Ready
- Comprehensive error handling
- Logging at all stages
- Fallback mechanisms for missing dependencies
- Async/await support for scalability
- Singleton pattern for resource efficiency

## Initialization Flow

On backend startup:

1. **Startup Event**: FastAPI triggers RAG initialization
2. **Document Ingestion**: Read all files from `data/` folder
3. **Chunking**: Split into 500-character chunks with 100-char overlap
4. **Embedding Generation**: Convert chunks to 384-dim vectors
5. **Vector Storage**: Store in ChromaDB or in-memory DB
6. **Pipeline Ready**: Accept user queries

## Query Processing Flow

For each user query:

1. **Query Expansion**: Create 3-5 query variations
2. **Query Embedding**: Convert expanded queries to vectors
3. **Vector Search**: Find top-5 similar chunks from database
4. **Deduplication**: Remove duplicate chunks
5. **Ranking**: Sort by relevance score
6. **Prompt Creation**: Format context with retrieval scores
7. **LLM Call**: Generate response via Groq API
8. **Validation**: Check 1000+ character requirement
9. **Evaluation** (optional): Score across 6 RAGAS metrics
10. **Response Return**: Send to frontend with metadata

## Files Created

```
backend/
  app/
    services/
      rag/
        __init__.py                 (module package)
        data_ingestion.py           (document reading)
        chunking.py                 (text splitting)
        embeddings.py               (vectorization)
        vector_database.py          (storage & retrieval)
        query_expansion.py          (query optimization)
        prompt_template.py          (prompt engineering)
        evaluation.py               (RAGAS metrics)
        orchestrator.py             (pipeline orchestration)
    config/
      rag_config.py                 (configuration)
    routes/
      rag.py                        (API endpoints)
```

## Dependencies

```
pdfplumber              # PDF text extraction
sentence-transformers   # Embeddings (384-dim)
chromadb                # Vector database
groq                    # LLM API
numpy                   # Vector operations
fastapi                 # API framework
pydantic                # Request validation
```

## Testing the Pipeline

### 1. Start Backend
```bash
cd backend
python main.py
```

### 2. Initialize Pipeline
```bash
curl -X POST http://localhost:8000/api/v1/rag/initialize
```

### 3. Check Status
```bash
curl http://localhost:8000/api/v1/rag/status
```

### 4. Send Query with Evaluation
```bash
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me about Taj Mahal",
    "top_k": 5,
    "evaluate": true
  }' | jq '.'
```

## Performance Considerations

- **Indexing Time**: ~1-5 seconds for small datasets (depends on file count)
- **Query Time**: ~2-5 seconds (embedding + search + LLM generation)
- **Memory Usage**: ~500MB for 1000 chunks with 384-dim embeddings
- **DB Size**: ~1-2MB per 1000 chunks

## Future Enhancements

1. **Real-time Update Mechanism**: Auto-reindex when files change
2. **Response History**: Track queries and evaluations
3. **Fine-tuning**: Learn from evaluation scores
4. **Caching**: Cache frequently asked questions
5. **Multi-language**: Support for multiple languages
6. **Streaming**: Stream responses as they're generated
7. **Analytics**: Track query patterns and performance

## Troubleshooting

### RAG pipeline not initialized
- Call `POST /api/v1/rag/initialize` before queries

### Low relevance scores
- Check document quality in `data` folder
- Ensure documents are related to tourism

### Response too short
- Adjust `RAG_MIN_RESPONSE_LENGTH` environment variable
- Check Groq model configuration

### Vector database issues
- Check `data/vector_db/` folder exists and is writable
- Fallback to in-memory database automatically

## Summary

The RAG pipeline provides a **production-ready system** for generating accurate, context-grounded responses using retrieval-augmented generation. With comprehensive evaluation metrics and robust error handling, it ensures response quality while maintaining flexibility for customization and extension.
