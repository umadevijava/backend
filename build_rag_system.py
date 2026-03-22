#!/usr/bin/env python3
"""
Complete RAG System Initialization
Loads documents -> Cleans -> Chunks -> Creates Embeddings -> Stores in Vector Database
"""

import logging
import sys
from pathlib import Path
from typing import List, Dict, Any
import json

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.document_loader import DocumentLoader
from app.services.document_processor import DocumentProcessor
from app.services.vector_database_service import VectorDatabaseService

# Configure logging with more detail
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RAGPipeline:
    """Complete RAG pipeline: Load -> Clean -> Chunk -> Embed -> Store"""
    
    def __init__(self, data_path: str = None):
        """
        Initialize RAG pipeline.
        
        Args:
            data_path: Path to data folder
        """
        self.data_path = Path(data_path) if data_path else Path(__file__).parent / "data"
        self.document_loader = DocumentLoader(str(self.data_path))
        self.document_processor = DocumentProcessor(chunk_size=512, overlap=100)
        self.vector_db = VectorDatabaseService()
        self.stats = {
            'documents_loaded': 0,
            'documents_loaded_details': [],
            'total_chunks': 0,
            'chunks_added_to_db': 0,
            'processing_time': 0
        }
    
    def load_documents(self) -> List[Dict[str, Any]]:
        """
        Step 1: Load all documents from data folder.
        
        Returns:
            List of loaded documents
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 1: LOADING DOCUMENTS")
        logger.info("=" * 80)
        
        documents = self.document_loader.load_all_documents()
        
        if not documents:
            logger.warning("⚠️ No documents found!")
            return []
        
        # Store stats
        doc_stats = self.document_loader.get_document_stats(documents)
        self.stats['documents_loaded'] = doc_stats['total_documents']
        self.stats['documents_loaded_details'] = doc_stats['documents']
        
        logger.info(f"\n📊 Document Loading Statistics:")
        logger.info(f"  • Total Documents: {doc_stats['total_documents']}")
        logger.info(f"  • Total Characters: {doc_stats['total_characters']:,}")
        logger.info(f"  • Document Types: {doc_stats['document_types']}")
        
        for doc_info in doc_stats['documents']:
            logger.info(f"    - {doc_info['file_name']}: {doc_info['size']:,} chars ({doc_info['type']})")
        
        return documents
    
    def clean_and_chunk_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Step 2: Clean and chunk documents.
        
        Args:
            documents: Raw documents
            
        Returns:
            List of processed chunks
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 2: DATA CLEANING & CHUNKING")
        logger.info("=" * 80)
        
        all_chunks = []
        
        for doc in documents:
            logger.info(f"\n🔄 Processing: {doc.get('file_name')} ({doc.get('type').upper()})")
            doc_name = doc.get('name', 'unknown')
            content = doc.get('content', '')
            
            chunks = self.document_processor.process_document(content, doc_name)
            all_chunks.extend(chunks)
            
            logger.info(f"   ✅ Created {len(chunks)} chunks from {doc_name}")
        
        self.stats['total_chunks'] = len(all_chunks)
        
        logger.info(f"\n📦 Chunking Summary:")
        logger.info(f"  • Total Chunks: {len(all_chunks)}")
        logger.info(f"  • Average Chunk Size: {sum(c.get('length', 0) for c in all_chunks) // len(all_chunks) if all_chunks else 0} chars")
        
        # Show sample chunks
        logger.info(f"\n📋 Sample Chunks (First 3):")
        for idx, chunk in enumerate(all_chunks[:3]):
            content_preview = chunk['content'][:100].replace('\n', ' ')
            logger.info(f"  [{idx + 1}] {chunk['document']} > {chunk['section']}")
            logger.info(f"      Preview: {content_preview}...")
        
        return all_chunks
    
    def create_embeddings_and_store(self, chunks: List[Dict[str, Any]]) -> int:
        """
        Step 3: Create embeddings and store in vector database.
        
        Args:
            chunks: Processed chunks
            
        Returns:
            Number of chunks stored
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 3: CREATING EMBEDDINGS & STORING IN VECTOR DATABASE")
        logger.info("=" * 80)
        
        if not chunks:
            logger.error("❌ No chunks to store!")
            return 0
        
        # Add chunks to vector database
        added_count = self.vector_db.add_documents(chunks, batch_size=50)
        self.stats['chunks_added_to_db'] = added_count
        
        logger.info(f"\n✅ Vector Database Storage:")
        logger.info(f"  • Chunks Added to DB: {added_count}/{len(chunks)}")
        
        if self.vector_db.embedding_model:
            logger.info(f"  • Embedding Model: sentence-transformers (all-mpnet-base-v2)")
        else:
            logger.warning(f"  • ⚠️ Embedding model not available (in-memory storage only)")
        
        if self.vector_db.collection:
            logger.info(f"  • Storage Backend: ChromaDB (persistent)")
        else:
            logger.warning(f"  • Storage Backend: In-memory (will not persist)")
        
        return added_count
    
    def test_retrieval(self, test_queries: List[str] = None) -> None:
        """
        Step 4: Test the RAG system with sample queries.
        
        Args:
            test_queries: List of test queries
        """
        if test_queries is None:
            test_queries = [
                "Tell me about pyramids and ancient monuments",
                "What are popular tourist destinations in Asia?",
                "Information about Tokyo attractions",
                "Cultural highlights and famous sites"
            ]
        
        logger.info("\n" + "=" * 80)
        logger.info("STEP 4: TESTING RETRIEVAL")
        logger.info("=" * 80)
        
        for query_idx, query in enumerate(test_queries, 1):
            logger.info(f"\n🔍 Query {query_idx}: '{query}'")
            
            try:
                results = self.vector_db.search(query, top_k=3)
                
                if results:
                    logger.info(f"   ✅ Found {len(results)} relevant chunks:")
                    for res_idx, result in enumerate(results, 1):
                        content = result.get('content', '')[:100].replace('\n', ' ')
                        logger.info(f"      [{res_idx}] Score: {result.get('similarity', 0):.3f} | Doc: {result.get('document')} | {content}...")
                else:
                    logger.warning(f"   ⚠️ No results found")
            except Exception as e:
                logger.error(f"   ❌ Error during retrieval: {str(e)}")
    
    def run_complete_pipeline(self):
        """Run the complete RAG pipeline"""
        logger.info("\n" + "█" * 80)
        logger.info("█" + " " * 78 + "█")
        logger.info("█" + "  TOURISM GUIDE CHATBOT - RAG SYSTEM INITIALIZATION".center(78) + "█")
        logger.info("█" + " " * 78 + "█")
        logger.info("█" * 80)
        
        # Step 1: Load
        documents = self.load_documents()
        if not documents:
            logger.error("❌ Pipeline failed: No documents loaded")
            return False
        
        # Step 2: Clean and chunk
        chunks = self.clean_and_chunk_documents(documents)
        if not chunks:
            logger.error("❌ Pipeline failed: No chunks created")
            return False
        
        # Step 3: Embed and store
        added_count = self.create_embeddings_and_store(chunks)
        if added_count == 0:
            logger.warning("⚠️ Warning: No chunks were added to vector database")
        
        # Step 4: Test if embeddings are available
        if self.vector_db.embedding_model:
            self.test_retrieval()
        else:
            logger.warning("⚠️ Skipping retrieval test (embedding model not available)")
        
        # Summary
        self.print_summary()
        
        return True
    
    def print_summary(self):
        """Print pipeline summary"""
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info("=" * 80)
        
        logger.info("\n📊 Statistics:")
        logger.info(f"  • Documents Loaded: {self.stats['documents_loaded']}")
        logger.info(f"  • Total Chunks Created: {self.stats['total_chunks']}")
        logger.info(f"  • Chunks in Vector DB: {self.stats['chunks_added_to_db']}")
        
        logger.info("\n✅ RAG System is ready for querying!")
        logger.info("\nYou can now:")
        logger.info("  1. Use the /api/v1/chat/message endpoint to query the chatbot")
        logger.info("  2. Run: python query_vector_db_demo.py")
        logger.info("  3. Integrate with your frontend application")
        
        logger.info("\n" + "=" * 80)


def main():
    """Main entry point"""
    # Get data path
    data_path = Path(__file__).parent / "data"
    
    # Create and run pipeline
    pipeline = RAGPipeline(str(data_path))
    success = pipeline.run_complete_pipeline()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
