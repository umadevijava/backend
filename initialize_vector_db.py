"""
Initialize Vector Database with Document Processing Pipeline
Loads documents, cleans, chunks, embeds, and stores in vector database
"""

import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent))

from app.services.document_processor import DocumentProcessor
from app.services.vector_database_service import VectorDatabaseService


def main():
    """Main initialization function"""
    
    print("\n" + "="*80)
    print("[*] VECTOR DATABASE INITIALIZATION")
    print("="*80 + "\n")
    
    # Step 1: Initialize services
    print("[*] Step 1: Initializing services...")
    print("-" * 80)
    
    try:
        doc_processor = DocumentProcessor(chunk_size=512, overlap=100)
        vector_db = VectorDatabaseService(use_chromadb=False)  # Use in-memory fallback for now
        print("[+] Services initialized\n")
    except Exception as e:
        print(f"[-] Error initializing services: {str(e)}")
        print("Please install all dependencies: pip install -r requirements.txt")
        return
    
    # Step 2: Load documents from data folder
    print("[*] Step 2: Loading documents...")
    print("-" * 80)
    
    data_folder = Path(__file__).parent / "data"
    
    if not data_folder.exists():
        print(f"[-] Data folder not found: {data_folder}")
        return
    
    documents = doc_processor.load_documents_from_folder(str(data_folder))
    
    if not documents:
        print("[-] No documents loaded")
        return
    
    print(f"[+] Loaded {len(documents)} documents\n")
    
    # Step 3: Process documents (clean, chunk)
    print("[*] Step 3: Processing documents (cleaning & chunking)...")
    print("-" * 80)
    
    chunks = doc_processor.process_documents(documents)
    
    print(f"[+] Created {len(chunks)} chunks\n")
    
    # Show chunk statistics
    print("[*] Chunk Statistics:")
    print(f"   - Total chunks: {len(chunks)}")
    
    if chunks:
        chunk_sizes = [chunk['length'] for chunk in chunks]
        print(f"   - Avg chunk size: {sum(chunk_sizes) / len(chunk_sizes):.0f} chars")
        print(f"   - Min chunk size: {min(chunk_sizes)} chars")
        print(f"   - Max chunk size: {max(chunk_sizes)} chars")
        
        document_breakdown = {}
        for chunk in chunks:
            doc = chunk.get('document', 'unknown')
            document_breakdown[doc] = document_breakdown.get(doc, 0) + 1
        
        print("\n   - Chunks per document:")
        for doc, count in sorted(document_breakdown.items()):
            print(f"     • {doc}: {count} chunks")
    
    print()
    
    # Step 4: Add to vector database
    print("[*] Step 4: Storing chunks in vector database...")
    print("-" * 80)
    
    added_count = vector_db.add_documents(chunks)
    
    print(f"[+] Added {added_count} chunks to vector database\n")
    
    # Step 5: Show database statistics
    print("[*] Step 5: Database Statistics")
    print("-" * 80)
    
    stats = vector_db.get_statistics()
    
    for key, value in stats.items():
        print(f"   • {key}: {value}")
    
    print()
    
    # Step 6: Test search functionality
    print("[*] Step 6: Testing similarity search...")
    print("-" * 80)
    
    test_queries = [
        "Tell me about attractions in Paris",
        "What are famous temples in Tokyo",
        "Historical sites in Rome",
        "Best places to visit",
        "Eiffel Tower information"
    ]
    
    print(f"\nTesting with {len(test_queries)} sample queries:\n")
    
    for query in test_queries:
        print(f"Query: '{query}'")
        results = vector_db.search_similar(query, top_k=3)
        
        if results:
            for result in results:
                print(f"  [+] [{result['similarity_score']:.1%}] {result['document']} > {result['section']}")
                print(f"    {result['content'][:100]}...")
        else:
            print("  [-] No results found")
        
        print()
    
    # Step 7: Export metadata
    print("[*] Step 7: Exporting metadata...")
    print("-" * 80)
    
    export_path = Path(__file__).parent / "data" / "vector_db_metadata.json"
    vector_db.export_metadata(str(export_path))
    
    print(f"[+] Metadata exported to: {export_path}\n")
    
    # Final summary
    print("="*80)
    print("[+] VECTOR DATABASE INITIALIZATION COMPLETE!")
    print("="*80)
    print(f"\n[*] Database Location: {vector_db.db_path}")
    print(f"[*] Total Chunks: {len(chunks)}")
    print(f"[*] Database Status: {'Ready for queries' if vector_db.embedding_model else 'Degraded (no embeddings)'}")
    print("\n[+] You can now search the database using the vector_database_service!")
    print("\n")


if __name__ == "__main__":
    main()
