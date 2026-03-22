#!/usr/bin/env python3
"""Test script for RAG system with Andhra Pradesh tourist places"""

import asyncio
import logging
from pathlib import Path
from app.services.rag_manager import get_rag_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_rag_system():
    """Test the RAG system with sample queries"""
    
    logger.info("=" * 60)
    logger.info("🧪 Testing RAG System for Andhra Pradesh Tourist Places")
    logger.info("=" * 60)
    
    # Get RAG service
    rag = get_rag_service()
    
    # Print statistics
    stats = rag.get_statistics()
    logger.info(f"\n📊 RAG Database Statistics:")
    logger.info(f"   Total Places: {stats['total_places']}")
    logger.info(f"   Vector DB Available: {stats['vector_db_available']}")
    logger.info(f"   Embedding Model Available: {stats['embedding_model_available']}")
    logger.info(f"   Places Indexed: {stats['places_indexed']}")
    
    # Test queries
    test_queries = [
        "Tell me about Tirupati temple",
        "What are the beaches in Andhra Pradesh?",
        "Describe Visakhapatnam attractions",
        "Where can I find historical forts in AP?",
        "What are the religious places?",
        "Tourist attractions in Hyderabad",
    ]
    
    logger.info(f"\n🔍 Testing {len(test_queries)} sample queries:")
    logger.info("-" * 60)
    
    for i, query in enumerate(test_queries, 1):
        logger.info(f"\n[Query {i}] {query}")
        logger.info("-" * 60)
        
        results = rag.search_places(query, top_k=2)
        
        if results:
            for j, result in enumerate(results, 1):
                logger.info(f"   Result {j}: {result.get('name', 'Unknown')}")
                logger.info(f"   Type: {result.get('type', 'N/A')}")
                logger.info(f"   Location: {result.get('location', 'N/A')}")
                logger.info(f"   Relevance: {result.get('relevance_score', 0):.2%}")
                logger.info(f"   Description: {result.get('description', 'N/A')[:100]}...")
        else:
            logger.info("   ❌ No results found")
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ RAG System Test Complete")
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_rag_system())
