# RAG Integration Guide - Tourism Guide Chatbot

## Overview

This guide shows how to integrate the completed RAG system into your FastAPI chatbot backend.

## Step 1: Verify RAG System is Built

Check that the vector database exists:
```bash
cd backend
ls -la vector_db/
# Should show: metadata.json, vocab.json
```

If not, build it:
```bash
python rag_minimal.py
```

## Step 2: Update Your FastAPI Main Application

### In `backend/main.py`

```python
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from rag_integration import RAGRetriever, ChatbotIntegration
from pathlib import Path

# Initialize FastAPI
app = FastAPI(title="Tourism Guide Chatbot")

# Initialize RAG system once at startup
backend_dir = Path(__file__).parent
rag_retriever = None
chatbot_integration = None

@app.on_event("startup")
async def startup_event():
    global rag_retriever, chatbot_integration
    try:
        vector_db_path = backend_dir / 'vector_db'
        rag_retriever = RAGRetriever(str(vector_db_path))
        chatbot_integration = ChatbotIntegration(str(vector_db_path))
        print("✓ RAG system loaded successfully")
    except Exception as e:
        print(f"✗ Failed to load RAG system: {e}")

@app.get("/health")
async def health():
    return {"status": "ok", "rag_loaded": rag_retriever is not None}
```

## Step 3: Create Chat Endpoint with RAG Context

```python
from pydantic import BaseModel
from typing import Optional, List

class QueryRequest(BaseModel):
    question: str
    chat_history: Optional[List[dict]] = None
    include_sources: bool = True

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[str]
    context_used: bool
    retrieved_at: str

@app.post("/api/chat")
async def chat_with_rag(request: QueryRequest):
    """
    Chat endpoint with RAG context retrieval
    """
    if not rag_retriever:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        # Get context from RAG
        rag_context = chatbot_integration.answer_question(request.question)
        
        # Prepare context for your LLM
        system_prompt = """You are a helpful tourism guide assistant. 
        Use the provided context to answer questions about tourist destinations."""
        
        enhanced_prompt = f"""{system_prompt}

TOURIST GUIDE KNOWLEDGE BASE:
{rag_context['context']}

QUESTION: {request.question}

Please provide a helpful, accurate answer based on the knowledge base provided."""
        
        # Call your LLM (e.g., Groq API)
        # answer = await call_llm(enhanced_prompt)
        # For demo:
        answer = f"Based on the tourism guides: {rag_context['context'][:200]}..."
        
        return QueryResponse(
            question=request.question,
            answer=answer,
            sources=rag_context['sources'] if request.include_sources else [],
            context_used=rag_context['has_context'],
            retrieved_at=str(Path(__file__).stem)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")
```

## Step 4: Add RAG Status Endpoint

```python
@app.get("/api/rag/status")
async def rag_status():
    """Get RAG system status"""
    if not rag_retriever:
        return {"status": "not_loaded"}
    
    stats = {
        "status": "loaded",
        "total_chunks": len(rag_retriever.metadata),
        "vocabulary_size": len(rag_retriever.vocab),
        "documents": list(set(c.get('source', 'unknown') for c in rag_retriever.metadata))
    }
    return stats
```

## Step 5: Query Debugging Endpoint

```python
@app.get("/api/rag/query/{query}")
async def debug_rag_query(query: str, top_k: int = 3):
    """Debug RAG queries - see what chunks are retrieved"""
    if not rag_retriever:
        raise HTTPException(status_code=503, detail="RAG not loaded")
    
    results = rag_retriever.retrieve(query, top_k=top_k)
    
    return {
        "query": query,
        "results_count": len(results),
        "results": [
            {
                "similarity": r['similarity'],
                "source": r['source'],
                "text": r['text'][:150] + "...",
                "id": r['id']
            }
            for r in results
        ]
    }
```

## Step 6: Complete Integration Example

```python
# Full endpoint combining RAG with chatbot logic
@app.post("/api/ask")
async def ask_tourism_guide(request: QueryRequest):
    """Complete tourism question answering with RAG"""
    
    if not rag_retriever or not chatbot_integration:
        raise HTTPException(status_code=503, detail="System not ready")
    
    # Retrieve context
    rag_response = chatbot_integration.answer_question(request.question)
    
    # Early exit if no context found
    if not rag_response['has_context']:
        return {
            "question": request.question,
            "answer": "I don't have information about that in my tourism database.",
            "sources": [],
            "confidence": 0,
            "suggestions": "Try asking about: Paris, Rome, Tokyo, New York, or Egypt"
        }
    
    # Prepare context for LLM
    context_text = rag_response['context']
    sources = rag_response['sources']
    score = rag_response['retrieval_score']
    
    # Use your LLM here (Groq, OpenAI, etc.)
    # For this example, we'll create a simple response
    llm_prompt = f"""You are a tourism expert. Answer this question using the provided tourism guides:

{context_text}

Question: {request.question}

Provide a helpful, accurate answer."""
    
    # Call LLM (pseudo-code)
    # llm_response = await call_groq_api(llm_prompt)
    llm_response = "Based on the tourism guides provided..."
    
    return {
        "question": request.question,
        "answer": llm_response,
        "sources": sources,
        "confidence": score,
        "context_length": len(context_text),
        "chunks_used": 3
    }
```

## Step 7: Error Handling

```python
from typing import Dict

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle errors gracefully"""
    return JSONResponse(
        status_code=500,
        content={
            "error": str(exc),
            "message": "An error occurred processing your query",
            "rag_status": "loaded" if rag_retriever else "not_loaded"
        }
    )
```

## Testing the Integration

### 1. Start the server
```bash
cd backend
python main.py
```

### 2. Test RAG status
```bash
curl http://localhost:8000/api/rag/status
```

Expected response:
```json
{
  "status": "loaded",
  "total_chunks": 49,
  "vocabulary_size": 699,
  "documents": ["paris.txt", "rome.txt", ...]
}
```

### 3. Test a query
```bash
curl "http://localhost:8000/api/rag/query/Paris%20attractions"
```

### 4. Test full chat
```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the best attractions in Paris?"}'
```

## Frontend Integration

### Example React/Vue component

```javascript
// Fetch with RAG context
async function askTourismGuide(question) {
  const response = await fetch('/api/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ 
      question,
      include_sources: true 
    })
  });
  
  const data = await response.json();
  
  return {
    answer: data.answer,
    sources: data.sources,
    confidence: data.confidence
  };
}

// Display sources
function displaySources(sources) {
  return sources.map(source => 
    `📚 Source: ${source}`
  ).join('\n');
}
```

## Performance Optimization Tips

### 1. Cache Frequent Queries
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_retrieve(query: str, top_k: int = 3):
    return rag_retriever.retrieve(query, top_k)
```

### 2. Batch Queries
```python
def answer_multiple_questions(questions: List[str]):
    results = []
    for q in questions:
        result = chatbot_integration.answer_question(q)
        results.append(result)
    return results
```

### 3. Async Processing
```python
import asyncio

async def process_queries_async(questions: List[str]):
    tasks = [
        asyncio.create_task(
            asyncio.to_thread(
                chatbot_integration.answer_question, q
            )
        )
        for q in questions
    ]
    return await asyncio.gather(*tasks)
```

## Monitoring & Logging

```python
import logging

logger = logging.getLogger(__name__)

@app.post("/api/chat")
async def chat(request: QueryRequest):
    logger.info(f"Query: {request.question}")
    
    try:
        response = chatbot_integration.answer_question(request.question)
        logger.info(f"Sources found: {response['sources']}")
        return response
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise
```

## Production Checklist

- [ ] RAG system built and tested
- [ ] Integration endpoints created
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Performance profiled
- [ ] Frontend updated
- [ ] Documentation added
- [ ] Rate limiting configured
- [ ] Caching strategy implemented
- [ ] Monitoring alerts set up

## Troubleshooting

### RAG system not loading
```python
# Debug in Python shell
from rag_integration import RAGRetriever
try:
    r = RAGRetriever('./vector_db')
except Exception as e:
    print(f"Error: {e}")
    # Rebuild: python rag_minimal.py
```

### No relevant results
- Check document content includes query terms
- Increase `top_k` parameter
- Review vocabulary in `vector_db/vocab.json`

### Slow queries
- First query is slower (initial load)
- Implement caching for frequent queries
- Profile with `import timeit`

## Next Steps

1. ✓ RAG system complete
2. → Integrate with FastAPI
3. → Connect to LLM (Groq/OpenAI)
4. → Add to frontend
5. → Deploy and monitor

---

**Version**: 1.0  
**Status**: Ready for Integration  
**Last Updated**: March 8, 2026
