# Vector Database - Quick Start Guide

## 🚀 Quick Start (3 Minutes)

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Initialize Vector Database
```bash
python initialize_vector_db.py
```

This will:
- Load all documents from `data/` folder (paris.txt, tokyo.txt, rome.txt, etc.)
- Clean and chunk them intelligently
- Generate semantic embeddings
- Store in ChromaDB vector database
- Run tests to verify everything works

**Expected Output:**
```
================================================================================
✅ VECTOR DATABASE INITIALIZATION COMPLETE!
================================================================================
📍 Database Location: backend/data/vector_db
📦 Total Chunks: 127
💾 Database Status: Ready for queries
```

### 3. Search the Database

#### Option A: Interactive Demo (Easiest)
```bash
python query_vector_db_demo.py
```

Then choose:
1. Full demo with sample queries
2. Interactive search (type your own queries)
3. Comparison search (see related queries)

#### Option B: Start Backend Server
```bash
python -m uvicorn main:app --reload
```

Visit: http://localhost:8000/docs

Then try:
```
POST /api/v1/vector-db/search
{
  "query": "Eiffel Tower",
  "top_k": 5
}
```

#### Option C: Python Script
```python
from app.services.vector_database_service import VectorDatabaseService

vector_db = VectorDatabaseService()
results = vector_db.search_similar("Paris attractions", top_k=5)

for result in results:
    print(f"[{result['similarity_score']:.0%}] {result['document']}: {result['content'][:80]}...")
```

---

## System Components

### 📄 Document Processor
- **What it does**: Cleans raw documents and breaks them into intelligent chunks
- **File**: `document_processor.py`
- **Key features**:
  - Text cleaning (removes noise)
  - Smart chunking (512-char chunks with overlap)
  - Section detection (keeps headers with content)
  - Duplicate removal

### 🔢 Vector Database Service
- **What it does**: Stores document chunks as embeddings and searches them
- **File**: `vector_database_service.py`
- **Key features**:
  - Uses sentence-transformers for embeddings
  - ChromaDB for vector storage
  - Fast semantic similarity search
  - In-memory fallback if needed

### 📂 Data Folder
Located at `backend/data/`

**Current documents:**
```
paris.txt              → Paris attractions, history, culture
tokyo.txt             → Tokyo attractions, culture, cuisine
rome.txt              → Rome history, attractions, culture
giza.txt              → Giza monument information
new_york.txt          → New York guide information
chroma/               → Auto-created vector database storage
```

---

## Common Tasks

### Search Documents
```python
vector_db = VectorDatabaseService()
results = vector_db.search_similar("What are famous temples?", top_k=5)

# Results include:
# - similarity_score: How well it matches (0.0-1.0)
# - document: Which file it came from
# - section: What part of the document
# - content: The actual text
```

### Find Very Similar Documents (High Threshold)
```python
results = vector_db.search_similar(
    query="Eiffel Tower",
    top_k=10,
    similarity_threshold=0.6  # Only very similar items
)
```

### Find Loosely Similar Documents (Low Threshold)
```python
results = vector_db.search_similar(
    query="tourist attractions",
    similarity_threshold=0.2  # More permissive
)
```

### Get Database Statistics
```python
stats = vector_db.get_statistics()
print(f"Documents stored: {stats['documents_stored']}")
print(f"Embedding model ready: {stats['embedding_model_available']}")
print(f"Database location: {stats['database_path']}")
```

---

## Understanding Similarity Scores

The similarity score shows how well a document matches your query:

```
0.90-1.00  ⭐⭐⭐ Perfect match
0.70-0.90  ⭐⭐  Very good match
0.50-0.70  ⭐   Good match
0.30-0.50      Fair match
< 0.30         Weak/no match
```

**Example:**
```
Query: "temples in Japan"

Results:
1. [0.92] tokyo > "Senso-ji Temple is Tokyo's oldest temple"
2. [0.87] tokyo > "Meiji Jingu Shrine is a sacred temple"
3. [0.65] rome > "Vatican is a religious site"
```

---

## Document Chunking Explained

Documents are split into overlapping chunks for better search:

**Original text:**
```
The Eiffel Tower is 330 meters tall. It was built for the 1889 
World's Fair. It attracts millions of visitors annually. It is 
a symbol of Paris and France.
```

**Chunks created:**
```
Chunk 1: "The Eiffel Tower is 330 meters tall. It was built for 
the 1889 World's Fair. It attracts millions of..."

Chunk 2: "...attracts millions of visitors annually. It is a symbol 
of Paris and France. [Next section...]"
```

**Benefits:**
- Keeps related information together
- Overlap ensures no context loss
- Better search matching
- Faster processing

---

## API Endpoints

### Search Documents
```http
POST /api/v1/vector-db/search?query=Eiffel Tower&top_k=5
```

### Get Statistics
```http
GET /api/v1/vector-db/statistics
```

### Health Check
```http
GET /api/v1/vector-db/health
```

### Batch Search (Multiple Queries)
```http
POST /api/v1/vector-db/search/batch?queries=Paris&queries=Tokyo&queries=Rome
```

### Clear Database (⚠️ Caution!)
```http
POST /api/v1/vector-db/clear
```

---

## Troubleshooting

### Q: Database seems empty
```bash
# Check if it was initialized
python initialize_vector_db.py
```

### Q: Search returns no results
```python
# Try with lower threshold
results = vector_db.search_similar(query, similarity_threshold=0.1)
```

### Q: Slow search performance
- Use GPU if available: slower on CPU
- Reduce top_k parameter
- Check database size with statistics

### Q: Missing documents
```python
# Check what's loaded
stats = vector_db.get_statistics()
print(f"Documents indexed: {stats['documents_stored']}")
```

---

## Files Created/Modified

### New Files:
- `document_processor.py` - Document cleaning and chunking
- `vector_database_service.py` - Vector database with embeddings
- `vector_db_routes.py` - REST API endpoints
- `initialize_vector_db.py` - Setup and initialization script
- `query_vector_db_demo.py` - Interactive demo and testing
- `VECTOR_DATABASE_GUIDE.md` - Complete documentation

### Modified Files:
- `main.py` - Added vector_db route integration
- `routes/__init__.py` - Exported vector_db_routes

---

## Next Steps

1. ✅ Run initialization: `python initialize_vector_db.py`
2. ✅ Try demo: `python query_vector_db_demo.py`
3. ✅ Check API: Start server and visit /docs
4. ✅ Read guide: `VECTOR_DATABASE_GUIDE.md` for details
5. ✅ Integrate: Add vector search to your application

---

## Summary

Your vector database system is now ready to:

✅ Store 100+ documents with semantic embeddings
✅ Search documents by meaning (not just keywords)
✅ Find the most similar documents to any query
✅ Return results ranked by relevance
✅ Work through REST API or Python code

**Start now with:** `python initialize_vector_db.py`

🎉 You have a production-ready semantic search system!
