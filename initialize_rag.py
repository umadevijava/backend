#!/usr/bin/env python3
"""
Initialize RAG System with Andhra Pradesh Tourist Places PDF

This script loads the PDF, extracts tourist place information,
and builds the vector database for semantic search.

Usage:
    python initialize_rag.py
"""

import logging
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.rag_manager import get_rag_service, reset_rag_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def initialize_rag_system():
    """Initialize the RAG system with the PDF"""
    
    logger.info("=" * 70)
    logger.info("🎯 Initializing RAG System for Tourism Guide Chatbot")
    logger.info("=" * 70)
    
    # Reset any existing instance (for fresh start)
    reset_rag_service()
    
    # Get RAG service (this will auto-load the PDF if found)
    rag = get_rag_service()
    
    # Check statistics
    stats = rag.get_statistics()
    
    logger.info("\n" + "=" * 70)
    logger.info("📊 RAG System Initialization Results:")
    logger.info("=" * 70)
    logger.info(f"✓ Total Places Loaded: {stats['total_places']}")
    logger.info(f"✓ Vector Database Available: {stats['vector_db_available']}")
    logger.info(f"✓ Embedding Model Available: {stats['embedding_model_available']}")
    logger.info(f"✓ Places Indexed in Vector DB: {stats['places_indexed']}")
    
    if stats['total_places'] > 0:
        logger.info("\n" + "=" * 70)
        logger.info("✅ RAG System Successfully Initialized!")
        logger.info("=" * 70)
        logger.info("\nYou can now query the chatbot and it will use RAG to provide")
        logger.info("accurate information about tourist places in Andhra Pradesh.")
        
        # Print sample places
        if hasattr(rag, 'places_data') and len(rag.places_data) > 0:
            logger.info("\n📍 Sample Places Loaded:")
            for place in rag.places_data[:3]:
                logger.info(f"   • {place.get('name')} ({place.get('type')})")
        
        return True
    else:
        logger.warning("\n" + "=" * 70)
        logger.warning("⚠️  No places were loaded from the PDF")
        logger.warning("=" * 70)
        logger.warning("This might be due to:")
        logger.warning("  • PDF file not found at the expected location")
        logger.warning("  • PDF content couldn't be extracted")
        logger.warning("  • Dependencies (pdfplumber) not installed")
        logger.warning("\nTry running: pip install pdfplumber")
        
        return False


def test_rag_search(query: str = "Tirupati"):
    """Test the RAG system with a sample query"""
    
    logger.info("\n" + "=" * 70)
    logger.info("🧪 Testing RAG Search")
    logger.info("=" * 70)
    
    rag = get_rag_service()
    
    logger.info(f"\n🔍 Searching for: '{query}'")
    results = rag.search_places(query, top_k=3)
    
    if results:
        logger.info(f"\n✅ Found {len(results)} matching places:\n")
        for i, place in enumerate(results, 1):
            logger.info(f"[{i}] {place.get('name', 'Unknown')}")
            logger.info(f"    Type: {place.get('type', 'N/A')}")
            logger.info(f"    Location: {place.get('location', 'N/A')}")
            logger.info(f"    Relevance: {place.get('relevance_score', 0):.2%}")
            description = place.get('description', 'N/A')
            if len(description) > 100:
                description = description[:100] + "..."
            logger.info(f"    Description: {description}")
            logger.info("")
    else:
        logger.warning(f"❌ No results found for: {query}")


if __name__ == "__main__":
    try:
        # Initialize RAG system
        success = initialize_rag_system()
        
        if success:
            # Test with sample queries
            test_rag_search("Tirupati temple")
            test_rag_search("Visakhapatnam beach")
            test_rag_search("historical monuments")
        
        logger.info("\n💡 Next Steps:")
        logger.info("   1. Start the backend with: python -m uvicorn app.main:app --reload")
        logger.info("   2. Send chat messages with /api/v1/chat/message endpoint")
        logger.info("   3. The chatbot will automatically use RAG for relevant queries")
        logger.info("\n")
        
    except Exception as e:
        logger.error(f"❌ Error initializing RAG system: {str(e)}", exc_info=True)
        sys.exit(1)
