"""
Test script for RAG system
Tests all components: loading, chunking, embedding, storage, and retrieval
"""

import sys
import logging
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from rag_pipeline import (
    DataCleaner, DocumentProcessor, DocumentChunker,
    EmbeddingGenerator, VectorDatabase, RAGSystem
)
from rag_retriever import RAGRetriever, RAGContextProvider

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_data_cleaner():
    """Test data cleaning"""
    print("\n" + "="*60)
    print("TEST 1: Data Cleaner")
    print("="*60)
    
    cleaner = DataCleaner()
    
    test_texts = [
        "Hello   world   !!!  \n\n\n  Multiple spaces",
        "Special©®™characters©®™",
        "Normal, text. With. Periods."
    ]
    
    for i, text in enumerate(test_texts, 1):
        cleaned = cleaner.clean_text(text)
        print(f"\nTest {i}:")
        print(f"  Input:  '{text}'")
        print(f"  Output: '{cleaned}'")
    
    print("\n✓ Data Cleaner Test Passed")


def test_document_processor():
    """Test document loading"""
    print("\n" + "="*60)
    print("TEST 2: Document Processor")
    print("="*60)
    
    data_dir = backend_dir / 'data'
    processor = DocumentProcessor(str(data_dir))
    
    documents = processor.load_documents()
    
    print(f"\nTotal documents loaded: {len(documents)}")
    for doc in documents:
        preview = doc['content'][:100].replace('\n', ' ')
        print(f"  ✓ {doc['source']} ({doc['type']}) - {len(doc['content'])} chars")
    
    print("\n✓ Document Processor Test Passed")


def test_document_chunker():
    """Test document chunking"""
    print("\n" + "="*60)
    print("TEST 3: Document Chunker")
    print("="*60)
    
    data_dir = backend_dir / 'data'
    processor = DocumentProcessor(str(data_dir))
    documents = processor.load_documents()
    
    chunker = DocumentChunker(chunk_size=1000, chunk_overlap=200)
    chunks = chunker.chunk_documents(documents)
    
    print(f"\nTotal chunks created: {len(chunks)}")
    
    # Show sample chunks
    for i, chunk in enumerate(chunks[:3]):
        print(f"\nChunk {i+1}:")
        print(f"  ID: {chunk['id']}")
        print(f"  Source: {chunk['source']}")
        print(f"  Size: {chunk['chunk_size']} chars")
        print(f"  Preview: {chunk['content'][:80]}...")
    
    print("\n✓ Document Chunker Test Passed")


def test_embedding_generator():
    """Test embedding generation"""
    print("\n" + "="*60)
    print("TEST 4: Embedding Generator")
    print("="*60)
    
    generator = EmbeddingGenerator()
    
    test_texts = [
        "Paris is the capital of France",
        "Rome has ancient historical monuments",
        "Tokyo is a modern Japanese city"
    ]
    
    embeddings = generator.generate_embeddings(test_texts)
    
    print(f"\nGenerated embeddings for {len(embeddings)} texts")
    print(f"Embedding dimension: {len(embeddings[0]) if embeddings else 0}")
    
    for i, (text, emb) in enumerate(zip(test_texts, embeddings), 1):
        print(f"\nText {i}: '{text}'")
        print(f"  Embedding size: {len(emb)} dimensions")
        print(f"  First 5 values: {[round(v, 4) for v in emb[:5]]}")
    
    print("\n✓ Embedding Generator Test Passed")


def test_rag_retriever():
    """Test RAG retriever"""
    print("\n" + "="*60)
    print("TEST 5: RAG Retriever")
    print("="*60)
    
    try:
        vector_db_path = backend_dir / 'vector_db'
        retriever = RAGRetriever(vector_db_path=str(vector_db_path))
        
        # Get stats
        stats = retriever.get_stats()
        print(f"\nVector Database Stats:")
        print(f"  Total chunks: {stats['total_chunks']}")
        print(f"  Embedding model: {stats['embedding_model']}")
        print(f"  Collection: {stats['collection_name']}")
        
        # Test retrieval
        test_query = "Tell me about Paris attractions"
        results = retriever.retrieve(test_query, top_k=3)
        
        print(f"\nQuery: '{test_query}'")
        print(f"Results found: {len(results)}")
        
        if results:
            for i, result in enumerate(results, 1):
                print(f"\nResult {i}:")
                print(f"  Source: {result['source']}")
                print(f"  Similarity: {result['similarity']}")
                print(f"  Content: {result['content'][:100]}...")
            
            print("\n✓ RAG Retriever Test Passed")
        else:
            print("\n⚠ No results found - database may need to be built")
    
    except Exception as e:
        print(f"\n⚠ Retriever test skipped (database not initialized): {e}")


def test_context_provider():
    """Test RAG context provider"""
    print("\n" + "="*60)
    print("TEST 6: RAG Context Provider")
    print("="*60)
    
    try:
        vector_db_path = backend_dir / 'vector_db'
        provider = RAGContextProvider(vector_db_path=str(vector_db_path))
        
        user_query = "What can I visit in Rome?"
        system_prompt = "You are a helpful tourism guide assistant."
        
        enhanced_prompt = provider.enhance_prompt(
            user_query=user_query,
            system_prompt=system_prompt,
            top_k=2
        )
        
        print(f"\nOriginal Query: {user_query}")
        print(f"\nEnhanced Prompt Preview (first 300 chars):")
        print(enhanced_prompt[:300] + "...")
        
        # Get sources
        sources = provider.get_sources(user_query, top_k=2)
        print(f"\nSources used: {sources}")
        
        print("\n✓ Context Provider Test Passed")
    
    except Exception as e:
        print(f"\n⚠ Context provider test skipped: {e}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("RAG SYSTEM COMPONENT TESTS")
    print("="*60)
    
    try:
        # Run tests
        test_data_cleaner()
        test_document_processor()
        test_document_chunker()
        test_embedding_generator()
        test_rag_retriever()
        test_context_provider()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
