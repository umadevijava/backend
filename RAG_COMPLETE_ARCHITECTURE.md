# Complete RAG (Retrieval-Augmented Generation) Architecture Guide

## Overview

This document explains the complete Retrieval-Augmented Generation (RAG) system built for the Tourism Guide Chatbot. RAG is a technique that combines document retrieval with language generation to provide accurate, context-aware answers.

## What is RAG?

RAG is a process that:
1. **Retrieves** relevant documents/information from a knowledge base
2. **Augments** the user query with retrieved context
3. **Generates** natural language responses based on the retrieved context

This approach ensures answers are grounded in actual data rather than relying solely on the LLM's training data.

## Architecture Components

### 1. Data Preparation Pipeline

```
Raw Documents (TXT, PDF, JSON)
        ↓
Document Loader (document_loader.py)
        ↓
Document Processor (document_processor.py)
        ├─ Document Cleaner
        │  └─ Removes noise, normalizes whitespace
        └─ Document Chunker
           ├─ Chunks by sections
           ├─ Chunks by size (512 chars)
           └─ Chunks by sentences
        ↓
Cleaned & Chunked Documents
```

### 2. Vector Database Pipeline

```
Chunks with Metadata
        ↓
Embedding Model (sentence-transformers)
        ├─ Model: all-mpnet-base-v2
        └─ Creates 768-dimensional vectors
        ↓
Vector Database (ChromaDB)
        ├─ Persistent storage
        ├─ Cosine similarity search
        └─ Metadata indexing
        ↓
Searchable Knowledge Base
```

### 3. Query Pipeline

```
User Query
        ↓
Embed Query (same embedding model)
        ↓
Vector Similarity Search
        ├─ Find nearest neighbors in vector space
        └─ Rank by cosine similarity
        ↓
Retrieved Context Chunks
        ↓
Format & Return Results
```

## System Components

### Core Services

#### 1. DocumentLoader (`app/services/document_loader.py`)
**Purpose**: Load documents from various file formats

**Methods**:
- `load_txt_file(path)` - Load text files
- `load_pdf_file(path)` - Extract text from PDFs
- `load_json_file(path)` - Parse JSON documents
- `load_all_documents()` - Load all supported files from a folder
- `get_document_stats()` - Get loading statistics

**Example**:
```python
loader = DocumentLoader("backend/data")
documents = loader.load_all_documents()
for doc in documents:
    print(f"Loaded: {doc['name']} ({doc['type']})")
    print(f"Size: {doc['size']} characters")
```

#### 2. DocumentProcessor (`app/services/document_processor.py`)
**Purpose**: Clean and chunk documents

**Components**:
- **DocumentCleaner**: Removes noise and normalizes text
- **DocumentChunker**: Splits text into manageable pieces
- **DocumentProcessor**: Orchestrates cleaning and chunking

**Chunking Strategies**:
- **By Section**: Groups by detected headers
- **By Size**: Fixed-size chunks with overlap (512 chars, 100 char overlap)
- **By Sentence**: Groups by sentence boundaries

**Example**:
```python
processor = DocumentProcessor(chunk_size=512, overlap=100)
chunks = processor.process_document(text, "document_name")
for chunk in chunks:
    print(f"Section: {chunk['section']}")
    print(f"Content: {chunk['content'][:100]}...")
```

#### 3. VectorDatabaseService (`app/services/vector_database_service.py`)
**Purpose**: Manage embeddings and vector search

**Features**:
- **Embedding Model**: Uses `sentence-transformers` (all-mpnet-base-v2)
- **Vector Storage**: ChromaDB with persistent storage
- **Fallback**: In-memory storage if ChromaDB unavailable
- **Search**: Cosine similarity-based retrieval

**Methods**:
- `add_documents()` - Add chunks with embeddings
- `search(query, top_k)` - Semantic search
- `get_statistics()` - Get database stats

**Example**:
```python
vector_db = VectorDatabaseService()
results = vector_db.search("Tell me about pyramids", top_k=5)
for result in results:
    print(f"Score: {result['similarity']:.3f}")
    print(f"Content: {result['content']}")
```

#### 4. RAGPipeline (`build_rag_system.py`)
**Purpose**: Orchestrate the complete RAG build process

**Steps**:
1. **Load Documents** - Load all documents from data folder
2. **Clean & Chunk** - Process documents into chunks
3. **Embed & Store** - Create embeddings and store in vector DB
4. **Test Retrieval** - Verify system with sample queries

**Example**:
```python
pipeline = RAGPipeline("backend/data")
pipeline.run_complete_pipeline()
```

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    TOURISM DOCUMENTS (data/)                    │
│  giza.txt | tokyo.txt | paris.txt | rome.txt | new_york.txt    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
            Step 1: DOCUMENT LOADING (DocumentLoader)
                       Load all documents
                    Extract metadata & content
                              ↓
        ┌─────────────────────────────────────────┐
        │  RAW DOCUMENTS WITH METADATA            │
        │  - file name, type, size, content      │
        └─────────────────────────────────────────┘
                              ↓
         Step 2: CLEANING & CHUNKING (DocumentProcessor)
            ├─ Remove duplicates & noise
            ├─ Normalize whitespace
            └─ Split into chunks (512 chars, 100 overlap)
                              ↓
        ┌─────────────────────────────────────────┐
        │  PROCESSED CHUNKS (with metadata)       │
        │  - document name                        │
        │  - section                              │
        │  - chunk ID                             │
        │  - content                              │
        └─────────────────────────────────────────┘
                              ↓
       Step 3: EMBEDDING & INDEXING (VectorDatabaseService)
         ├─ Create embedding vectors (768 dims)
         ├─ Store in ChromaDB
         └─ Index with metadata
                              ↓
        ┌─────────────────────────────────────────┐
        │  VECTOR DATABASE (Persistent)           │
        │  - Chunks with embeddings               │
        │  - Metadata                             │
        │  - Similarity search capability         │
        └─────────────────────────────────────────┘
                              ↓
        READY FOR QUERYING (RAGQueryEngine)
             User Query → Embed → Search → Results
```

## Key Concepts

### 1. Embeddings
**What**: Vectors that represent the semantic meaning of text
- Each word/sentence is converted to a 768-dimensional vector
- Similar content has similar vectors (cosine similarity)
- Created by `sentence-transformers` model

**Why**: Enables semantic search (finding content by meaning, not just keywords)

### 2. Chunks
**What**: Smaller pieces of documents
- Size: ~512 characters
- Overlap: 100 characters between chunks (preserves context)
- Metadata: document name, section, chunk ID

**Why**: Makes search faster and prevents context loss in LLM

### 3. Vector Database (ChromaDB)
**What**: Specialized database for storing and searching embeddings
- Stores chunk embeddings
- Enables fast similarity search
- Persistent storage in `backend/data/chroma/`

**Why**: Much faster than linear search across all documents

### 4. Similarity Search
**What**: Finding chunks most relevant to a query
- Convert query to embedding (same model)
- Calculate cosine similarity with all chunks
- Return top-k most similar chunks

**Why**: Ensures retrieved context is truly relevant

## Complete Workflow

### Building the RAG System (One-time)

```bash
# 1. Prepare your documents in backend/data/
#    (giza.txt, tokyo.txt, paris.txt, etc.)

# 2. Run the complete pipeline
python build_rag_system.py

# This will:
# - Load all documents
# - Clean and chunk them
# - Create embeddings
# - Store in vector database
# - Test retrieval
```

### Querying the RAG System (Runtime)

```bash
# Option 1: Demo queries
python query_vector_db.py

# Option 2: Interactive mode
python query_vector_db.py --interactive

# Option 3: Single query
python query_vector_db.py --query "Tell me about Tokyo"

# Option 4: API endpoints
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1","message":"Tell me about pyramids"}'
```

## Configuration Parameters

### Chunking Settings
Located in `build_rag_system.py`:

```python
# Adjust chunk sizes and overlap
processor = DocumentProcessor(
    chunk_size=512,    # Characters per chunk
    overlap=100        # Overlap between chunks
)
```

**Tuning Guide**:
- **Larger chunks** (768+): Better context, more memory, slower search
- **Smaller chunks** (256-): Faster search, less context
- **Larger overlap**: Better context flow, more redundancy
- **Smaller overlap**: Less redundancy, faster processing

### Embedding Model
Located in `app/services/vector_database_service.py`:

```python
# Current model (high quality)
self.embedding_model = SentenceTransformer('all-mpnet-base-v2')

# Faster alternatives
# SentenceTransformer('all-MiniLM-L6-v2')  # 384 dims, faster
# SentenceTransformer('paraphrase-MiniLM-L6-v2')  # 384 dims
```

**Trade-offs**:
- `all-mpnet-base-v2` (768d): Best quality, slower
- `all-MiniLM-L6-v2` (384d): Better speed, good quality

## Performance Metrics

### What was built
- **Documents**: 5 text files + optional PDFs
- **Total Content**: ~15,000-20,000 characters
- **Chunks Created**: ~40-60 chunks (depending on document size)
- **Embedding Model**: 768-dimensional vectors
- **Storage**: Persistent ChromaDB ~1-2 MB

### Expected Performance
- **Embedding Time**: ~1-2 sec for all documents
- **Query Latency**: ~100-500ms for semantic search
- **Memory Usage**: ~200-300 MB for model + database
- **Accuracy**: ~80-95% relevant retrieval (depends on query specificity)

## Testing & Validation

### Unit Tests
```python
# Test document loading
from app.services.document_loader import DocumentLoader
loader = DocumentLoader()
docs = loader.load_all_documents()
assert len(docs) > 0

# Test document processing
from app.services.document_processor import DocumentProcessor
processor = DocumentProcessor()
chunks = processor.process_document("Sample text with multiple sentences.", "test")
assert len(chunks) > 0

# Test vector search
from app.services.vector_database_service import VectorDatabaseService
vector_db = VectorDatabaseService()
results = vector_db.search("test query", top_k=5)
assert isinstance(results, list)
```

### Integration Tests
```bash
# Build system
python build_rag_system.py

# Query system
python query_vector_db.py

# Check API
curl http://localhost:8000/api/v1/chat/message
```

## Troubleshooting

### Issue: "No documents found"
**Solution**:
1. Check that documents are in `backend/data/`
2. Verify file extensions are `.txt`, `.pdf`, or `.json`
3. Ensure files are not empty

### Issue: "Embedding model not available"
**Solution**:
```bash
pip install sentence-transformers
# (requires ~200MB memory for model)
```

### Issue: "ChromaDB not available"
**Solution**:
```bash
pip install chromadb
# Falls back to in-memory storage (not persistent)
```

### Issue: "Query returns no results"
**Possible causes**:
- Vector DB is empty (run `build_rag_system.py` first)
- Query is too specific or uses different vocabulary
- Embedding model has issues

**Solution**:
1. Run `python build_rag_system.py` to rebuild
2. Check demo queries are retrieving data
3. Try more general queries

## Advanced Usage

### Custom Document Processing
```python
from app.services.document_processor import DocumentCleaner, DocumentChunker

# Custom cleaning
cleaner = DocumentCleaner()
cleaned = cleaner.clean_text(raw_text)

# Custom chunking strategies
chunker = DocumentChunker(chunk_size=1024, overlap=200)
chunks = chunker.chunk_by_sentence(cleaned)
```

### Batch Processing
```python
from app.services.vector_database_service import VectorDatabaseService

vector_db = VectorDatabaseService()
# Add documents in batches
vector_db.add_documents(chunks, batch_size=100)
```

### Metadata Filtering
```python
# Modify VectorDatabaseService.search() to filter by metadata
results = vector_db.search(
    query="search term",
    top_k=5,
    where={"document": "tokyo.txt"}  # Filter by document
)
```

## Next Steps

1. **Deployment**: Deploy vector database to production
2. **Scaling**: Use larger models for better accuracy
3. **Fine-tuning**: Fine-tune embedding model on tourism data
4. **Caching**: Cache frequent queries for faster response
5. **Monitoring**: Track query performance and accuracy metrics
6. **Updates**: Set up pipeline for periodic document updates

## File Structure

```
backend/
├── build_rag_system.py              # Main RAG initialization
├── query_vector_db.py               # Query engine & demo
├── data/
│   ├── giza.txt                     # Sample documents
│   ├── tokyo.txt
│   ├── paris.txt
│   ├── rome.txt
│   ├── new_york.txt
│   └── chroma/                      # Vector database (created)
└── app/services/
    ├── document_loader.py           # Load documents
    ├── document_processor.py         # Clean & chunk
    ├── vector_database_service.py    # Embedding & search
    └── rag_manager.py               # Singleton RAG service
```

## References

- **Sentence Transformers**: https://www.sbert.net/
- **ChromaDB**: https://www.trychroma.com/
- **RAG Papers**: https://arxiv.org/abs/2005.11401
- **Vector Search**: https://en.wikipedia.org/wiki/Cosine_similarity

## Summary

The RAG system provides:
✅ **Document Loading** - Load from multiple formats
✅ **Intelligent Chunking** - Smart text splitting with overlap
✅ **Semantic Search** - Find relevant content by meaning
✅ **Persistent Storage** - ChromaDB vector database
✅ **Easy Querying** - Simple Python and API interfaces
✅ **Scalability** - Handle document updates efficiently

The tourism guide chatbot now has a powerful knowledge retrieval system that can provide accurate, context-aware answers to user queries!
