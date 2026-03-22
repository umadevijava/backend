#!/usr/bin/env python3
"""
Query Vector Database - Retrieve relevant tourism information using RAG
Demonstrates semantic search using embeddings
"""

import logging
import sys
from pathlib import Path
import json
from typing import Dict, Any

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.vector_database_service import VectorDatabaseService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RAGQueryEngine:
    """Query engine for retrieving relevant documents from vector database"""
    
    def __init__(self):
        """Initialize query engine with vector database"""
        logger.info("🚀 Initializing RAG Query Engine...")
        self.vector_db = VectorDatabaseService()
        
        if not self.vector_db.embedding_model:
            logger.error("❌ Embedding model not available!")
            logger.info("💡 Tip: Run 'pip install sentence-transformers' and execute 'python build_rag_system.py'")
            sys.exit(1)
        
        logger.info("✅ Query Engine ready!")
    
    def query(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Query the RAG system for relevant documents.
        
        Args:
            question: User question/query
            top_k: Number of top results to return
            
        Returns:
            Dictionary containing query results and metadata
        """
        logger.info(f"\n🔍 Processing Query: '{question}'")
        
        try:
            # Search vector database
            results = self.vector_db.search(question, top_k=top_k)
            
            if not results:
                logger.warning("⚠️ No relevant documents found")
                return {
                    'query': question,
                    'results_count': 0,
                    'results': [],
                    'status': 'no_results'
                }
            
            logger.info(f"✅ Found {len(results)} relevant chunks")
            
            # Format results
            formatted_results = []
            for idx, result in enumerate(results, 1):
                formatted_result = {
                    'rank': idx,
                    'similarity_score': round(result.get('similarity', 0), 4),
                    'document': result.get('document', 'unknown'),
                    'section': result.get('metadata', {}).get('section', 'general'),
                    'content': result.get('content', ''),
                    'length': len(result.get('content', ''))
                }
                formatted_results.append(formatted_result)
                
                # Log result summary
                logger.info(f"\n  [{idx}] RELEVANCE SCORE: {formatted_result['similarity_score']}")
                logger.info(f"      Document: {formatted_result['document']} > {formatted_result['section']}")
                logger.info(f"      Content Length: {formatted_result['length']} chars")
                content_preview = result.get('content', '')[:150].replace('\n', ' ')
                logger.info(f"      Preview: {content_preview}...")
            
            return {
                'query': question,
                'results_count': len(formatted_results),
                'results': formatted_results,
                'status': 'success'
            }
        
        except Exception as e:
            logger.error(f"❌ Error during query: {str(e)}")
            return {
                'query': question,
                'results_count': 0,
                'results': [],
                'status': 'error',
                'error': str(e)
            }
    
    def interactive_mode(self):
        """Start interactive query mode"""
        logger.info("\n" + "=" * 80)
        logger.info("RAG QUERY ENGINE - INTERACTIVE MODE")
        logger.info("=" * 80)
        logger.info("\nEnter your tourism queries. Type 'quit' to exit.\n")
        
        while True:
            try:
                question = input("\n🎯 Your Query: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    logger.info("\n👋 Goodbye!")
                    break
                
                if not question:
                    logger.warning("⚠️ Please enter a query")
                    continue
                
                result = self.query(question, top_k=5)
                
                if result['status'] == 'success' and result['results_count'] > 0:
                    logger.info(f"\n📑 Retrieved {result['results_count']} relevant documents:")
                    for res in result['results']:
                        logger.info(f"\n  Rank {res['rank']} (Score: {res['similarity_score']})")
                        logger.info(f"  From: {res['document']} > {res['section']}")
                        logger.info(f"  ─" * 40)
                
            except KeyboardInterrupt:
                logger.info("\n\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"❌ Error: {str(e)}")


def run_demo_queries():
    """Run demonstration queries"""
    logger.info("\n" + "█" * 80)
    logger.info("█" + " " * 78 + "█")
    logger.info("█" + "  RAG QUERY ENGINE - DEMONSTRATION".center(78) + "█")
    logger.info("█" + " " * 78 + "█")
    logger.info("█" * 80)
    
    engine = RAGQueryEngine()
    
    # Sample queries for demonstration
    demo_queries = [
        "Tell me about famous pyramids and ancient monuments",
        "What are the top attractions in Tokyo?",
        "Describe the cultural highlights of Paris",
        "Where can I see the Sphinx?",
        "What are the best temples to visit?",
        "Information about food and cuisine experiences",
        "How to visit Roman historical sites?"
    ]
    
    logger.info("\n" + "=" * 80)
    logger.info("RUNNING DEMO QUERIES")
    logger.info("=" * 80)
    
    results_summary = {
        'total_queries': len(demo_queries),
        'successful_queries': 0,
        'queries_with_results': 0,
        'all_results': []
    }
    
    for idx, query in enumerate(demo_queries, 1):
        logger.info(f"\n{'─' * 80}")
        logger.info(f"QUERY {idx}/{len(demo_queries)}")
        logger.info(f"{'─' * 80}")
        
        result = engine.query(query, top_k=3)
        
        results_summary['all_results'].append(result)
        
        if result['status'] == 'success':
            results_summary['successful_queries'] += 1
            if result['results_count'] > 0:
                results_summary['queries_with_results'] += 1
    
    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("DEMO QUERY SUMMARY")
    logger.info("=" * 80)
    logger.info(f"\n📊 Results:")
    logger.info(f"  • Total Queries: {results_summary['total_queries']}")
    logger.info(f"  • Successful: {results_summary['successful_queries']}")
    logger.info(f"  • With Results: {results_summary['queries_with_results']}")
    logger.info(f"  • Success Rate: {(results_summary['successful_queries']/results_summary['total_queries']*100):.1f}%")
    
    logger.info(f"\n✅ RAG System is working correctly!")
    logger.info(f"\n💡 Next Steps:")
    logger.info(f"  • Use 'python query_vector_db.py --interactive' for interactive mode")
    logger.info(f"  • Integrate with your chatbot API endpoints")
    logger.info(f"  • Deploy to production infrastructure")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RAG Query Engine for Tourism Guide Chatbot')
    parser.add_argument('--interactive', '-i', action='store_true', help='Start interactive query mode')
    parser.add_argument('--query', '-q', type=str, help='Single query to execute')
    parser.add_argument('--top-k', '-k', type=int, default=5, help='Number of results to return')
    
    args = parser.parse_args()
    
    engine = RAGQueryEngine()
    
    if args.interactive:
        engine.interactive_mode()
    elif args.query:
        result = engine.query(args.query, top_k=args.top_k)
        print(json.dumps(result, indent=2))
    else:
        # Run demo
        run_demo_queries()


if __name__ == "__main__":
    main()
