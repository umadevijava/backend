#!/usr/bin/env python3
"""
Simple RAG System Test - Component-by-component verification
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

print("\n" + "="*70)
print("RAG SYSTEM - COMPONENT TEST")
print("="*70)

# Test 1: Document Loader
print("\n[1] Testing Document Loader...")
try:
    from app.services.document_loader import DocumentLoader
    loader = DocumentLoader()
    documents = loader.load_all_documents()
    print(f"✅ Document Loader Works!")
    print(f"   Loaded {len(documents)} documents")
    for doc in documents:
        print(f"   - {doc['file_name']}: {doc['size']} chars")
except Exception as e:
    print(f"❌ Document Loader Error: {e}")
    sys.exit(1)

# Test 2: Document Processor
print("\n[2] Testing Document Processor...")
try:
    from app.services.document_processor import DocumentProcessor
    processor = DocumentProcessor(chunk_size=512, overlap=100)
    
    # Test with first document
    test_doc = documents[0]['content']
    chunks = processor.process_document(test_doc, documents[0]['name'])
    print(f"✅ Document Processor Works!")
    print(f"   Created {len(chunks)} chunks from {documents[0]['name']}")
    if chunks:
        print(f"   Sample chunk length: {len(chunks[0]['content'])} chars")
except Exception as e:
    print(f"❌ Document Processor Error: {e}")
    sys.exit(1)

# Test 3: Vector Database
print("\n[3] Testing Vector Database Service...")
try:
    from app.services.vector_database_service import VectorDatabaseService
    vector_db = VectorDatabaseService()
    
    if vector_db.embedding_model:
        print(f"✅ Embedding Model Loaded!")
        print(f"   Model: sentence-transformers")
    else:
        print(f"⚠️  Embedding model not available (this is optional)")
    
    if vector_db.collection:
        print(f"✅ ChromaDB Collection Available!")
    else:
        print(f"⚠️  ChromaDB not available (using in-memory storage)")
        
except Exception as e:
    print(f"❌ Vector Database Error: {e}")
    sys.exit(1)

# Test 4: End-to-End RAG Pipeline
print("\n[4] Testing Complete RAG Pipeline...")
try:
    from build_rag_system import RAGPipeline
    pipeline = RAGPipeline()
    
    # Step 1: Load
    docs = pipeline.load_documents()
    print(f"✅ Step 1 (Load): {len(docs)} documents loaded")
    
    # Step 2: Clean & Chunk
    chunks = pipeline.clean_and_chunk_documents(docs)
    print(f"✅ Step 2 (Clean & Chunk): {len(chunks)} chunks created")
    
    # Step 3: Embed & Store
    added = pipeline.create_embeddings_and_store(chunks)
    print(f"✅ Step 3 (Embed & Store): {added} chunks added to database")
    
    print(f"\n✅ COMPLETE RAG PIPELINE WORKS!")
    
except Exception as e:
    print(f"❌ RAG Pipeline Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("✅ ALL COMPONENT TESTS PASSED!")
print("="*70)
print("\nNext steps:")
print("1. Run: python query_vector_db.py")
print("2. Or: python query_vector_db.py --interactive")
print("3. Or: curl http://localhost:8000/api/v1/chat/message")
print("="*70 + "\n")
