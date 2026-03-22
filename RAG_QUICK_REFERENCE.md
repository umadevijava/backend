# RAG System - Quick Reference Guide

## Quick Start

### 1. Build the System (One-time)
```bash
cd backend
python rag_minimal.py
```

### 2. Use in Python
```python
from rag_integration import RAGRetriever

# Load
retriever = RAGRetriever('./vector_db')

# Query
results = retriever.retrieve("What about Paris?", top_k=3)

# Use results
for result in results:
    print(f"{result['similarity']:.1%} - {result['source']}")
    print(result['text'])
```

### 3. Chatbot Integration
```python
from rag_integration import ChatbotIntegration

chatbot = ChatbotIntegration('./vector_db')
context = chatbot.answer_question("Attractions in Rome?")

# Pass to LLM with context
```

## Key Files

| File | Purpose | Usage |
|------|---------|-------|
| `rag_minimal.py` | Build RAG system | `python rag_minimal.py` |
| `rag_integration.py` | Query & integrate | `from rag_integration import *` |
| `vector_db/` | Stored vectors | Auto-created after build |

## API Cheat Sheet

### Retrieve Similar Chunks
```python
retriever = RAGRetriever('./vector_db')
results = retriever.retrieve(query, top_k=3)
```

**Returns:**
```python
[
    {
        'similarity': 0.216,      # Relevance (0-1)
        'text': '...',            # Chunk content
        'source': 'paris.txt',    # Document
        'id': 'chunk_5'           # Chunk ID
    },
    ...
]
```

### Get Formatted Context
```python
context = retriever.get_context(query, top_k=3)
# Returns: "**Relevant Context:**\n\n1. **Source:** paris.txt..."
```

### Get Sources Only
```python
sources = retriever.get_sources(query, top_k=3)
# Returns: ['paris.txt', 'rome.txt']
```

### Chatbot Integration
```python
response = chatbot.answer_question(question)
# response has:
#   - question
#   - context (formatted for LLM)
#   - sources (list of documents)
#   - retrieval_score (quality 0-1)
#   - has_context (boolean)
```

## System Statistics

- **Documents**: 5 (paris, rome, tokyo, new_york, giza)
- **Chunks**: 49 total
- **Vocabulary**: 699 unique terms
- **Retrieval Speed**: < 100ms per query

## Example Queries & Results

### Paris
```
Query: "Paris attractions"
Results:
  1. [21.6%] paris.txt - Eiffel Tower, Louvre...
  2. [20.4%] paris.txt - Seine River cruise...
```

### Rome
```
Query: "Best things to do in Rome"
Results:
  1. [30.0%] rome.txt - Fashion, luxury brands...
  2. [29.5%] rome.txt - Pantheon, temples...
```

### Tokyo
```
Query: "Tokyo tourist sites"
Results:
  1. [20.4%] tokyo.txt - Senso-ji Temple...
  2. [18.7%] tokyo.txt - Shinjuku area...
```

## Configuration

### Change Top-K Results
```python
# Get top 5 instead of 3
results = retriever.retrieve(query, top_k=5)
```

### Adjust Relevance Threshold
In `rag_integration.py`, modify the similarity check:
```python
if sim > 0.1:  # Only include if 10%+ similar
    results.append(...)
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "RAG system not found" | Run `python rag_minimal.py` in backend/ |
| No results | Check query has key terms from documents |
| Wrong results | Increase `top_k` or check document content |
| Slow query | Normal - first query loads system (~100ms) |

## Performance

- Build time: < 1 second
- Query latency: < 100ms  
- Memory: ~50MB
- Storage: < 1MB

## Next Steps

1. **Use in Chatbot**: Import `RAGRetriever` in main chatbot code
2. **Add to Backend**: Modify FastAPI endpoints to use RAG
3. **Add Frontend**: Show sources alongside answers
4. **Monitor**: Track query patterns and relevance scores

## Advanced Usage

### Process Multiple Queries
```python
queries = [
    "Paris attractions",
    "Rome landmarks",
    "Tokyo tourist sites"
]

for query in queries:
    results = retriever.retrieve(query)
    # Process results
```

### Filter by Source
```python
results = retriever.retrieve(query)
paris_results = [r for r in results if 'paris' in r['source']]
```

### Get Combined Context
```python
questions = ["Paris?", "Rome?", "Tokyo?"]
combined_context = ""

for q in questions:
    context = retriever.get_context(q)
    combined_context += context
```

## Files Generated

After building:
- `vector_db/metadata.json` - 49 chunks (text + source)
- `vector_db/vocab.json` - 699 terms mapping

Total size: < 1MB (very efficient!)

---

**Version**: 1.0  
**Status**: ✓ Ready to Use  
**Last Updated**: March 8, 2026
