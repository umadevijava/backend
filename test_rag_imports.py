#!/usr/bin/env python
"""Test individual RAG module imports"""

import sys
sys.path.insert(0, '.')

modules = [
    ("data_ingestion", "from app.services.rag.data_ingestion import get_data_ingester"),
    ("chunking", "from app.services.rag.chunking import get_chunker"),
    ("embeddings", "from app.services.rag.embeddings import get_embeddings"),
    ("vector_database", "from app.services.rag.vector_database import get_vector_db"),
    ("query_expansion", "from app.services.rag.query_expansion import get_query_expansion"),
    ("prompt_template", "from app.services.rag.prompt_template import get_prompt_template"),
    ("evaluation", "from app.services.rag.evaluation import get_rag_evaluator"),
    ("orchestrator", "from app.services.rag.orchestrator import get_rag_orchestrator"),
]

print("\nTesting RAG module imports...")
print("=" * 50)

for name, import_stmt in modules:
    try:
        exec(import_stmt)
        print(f"✅ {name:20} imported successfully")
    except Exception as e:
        print(f"❌ {name:20} ERROR: {str(e)[:80]}")

print("=" * 50)
