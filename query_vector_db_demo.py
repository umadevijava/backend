"""
Vector Database Query Demo
Demonstrates searching and retrieving similar documents from the vector database
"""

import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent))

from app.services.vector_database_service import VectorDatabaseService


class VectorDatabaseQueryDemo:
    """Interactive demo for vector database queries"""
    
    def __init__(self):
        """Initialize demo with vector database"""
        self.vector_db = VectorDatabaseService()
        
        # Check if database has data
        stats = self.vector_db.get_statistics()
        if stats['documents_stored'] == 0:
            print("⚠️ Warning: Vector database is empty!")
            print("Please run: python initialize_vector_db.py")
    
    def display_header(self):
        """Display welcome header"""
        print("\n" + "="*80)
        print("🔍 VECTOR DATABASE QUERY DEMO")
        print("="*80)
        print("\nThis demo shows how to:")
        print("  1. Index documents with embeddings")
        print("  2. Search for similar documents using query embeddings")
        print("  3. Retrieve documents based on semantic similarity")
        print("="*80 + "\n")
    
    def show_statistics(self):
        """Display database statistics"""
        print("\n📊 DATABASE STATISTICS")
        print("-" * 80)
        
        stats = self.vector_db.get_statistics()
        
        print(f"Documents in database: {stats['documents_stored']}")
        print(f"Embeddings cached: {stats['in_memory_embeddings']}")
        print(f"Embedding model available: {'Yes' if stats['embedding_model_available'] else 'No'}")
        print(f"ChromaDB available: {'Yes' if stats['chromadb_available'] else 'No'}")
        print(f"Database path: {stats['database_path']}")
        
        if 'chromadb_count' in stats:
            print(f"ChromaDB collection count: {stats['chromadb_count']}")
        
        print()
    
    def interactive_search(self):
        """Interactive search mode"""
        print("\n🔍 INTERACTIVE SEARCH MODE")
        print("-" * 80)
        print("Type your search queries (type 'quit' to exit)\n")
        
        while True:
            try:
                query = input("Enter search query: ").strip()
                
                if query.lower() == 'quit':
                    break
                
                if not query:
                    continue
                
                self.search_and_display(query)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
    
    def search_and_display(self, query: str, top_k: int = 5):
        """
        Search and display results.
        
        Args:
            query: Search query
            top_k: Number of results to show
        """
        print(f"\n🔎 Searching for: '{query}'")
        print("-" * 80)
        
        results = self.vector_db.search_similar(query, top_k=top_k, similarity_threshold=0.2)
        
        if not results:
            print("❌ No documents found matching your query")
            return
        
        print(f"✅ Found {len(results)} matching documents:\n")
        
        for idx, result in enumerate(results, 1):
            similarity_pct = result['similarity_score'] * 100
            
            # Determine quality indicator
            if result['similarity_score'] >= 0.7:
                quality = "⭐⭐⭐ Excellent match"
            elif result['similarity_score'] >= 0.5:
                quality = "⭐⭐ Good match"
            else:
                quality = "⭐ Fair match"
            
            print(f"{idx}. {quality} ({similarity_pct:.1f}%)")
            print(f"   📄 Document: {result['document']}")
            print(f"   📍 Section: {result['section']}")
            print(f"   📝 Content: {result['content'][:150]}...")
            print(f"   🏷️  ID: {result['chunk_id']}")
            print()
    
    def comparison_search(self):
        """Compare multiple queries"""
        print("\n📊 COMPARISON SEARCH")
        print("-" * 80)
        print("Searching with multiple related queries to show similarity results\n")
        
        query_sets = [
            {
                'category': 'Paris',
                'queries': [
                    'Eiffel Tower',
                    'Paris attractions',
                    'French architecture',
                    'Louvre Museum'
                ]
            },
            {
                'category': 'Tokyo',
                'queries': [
                    'Tokyo temples',
                    'Japan culture',
                    'Tokyo Skytree',
                    'Traditional shrines'
                ]
            },
            {
                'category': 'Rome',
                'queries': [
                    'ancient Roman history',
                    'Vatican City',
                    'Colosseum',
                    'Italian culture'
                ]
            }
        ]
        
        for query_set in query_sets:
            print(f"\n🏷️  {query_set['category'].upper()}")
            print("=" * 80)
            
            for query in query_set['queries']:
                results = self.vector_db.search_similar(query, top_k=2)
                
                if results:
                    top_result = results[0]
                    similarity_pct = top_result['similarity_score'] * 100
                    print(f"\n  Query: '{query}'")
                    print(f"  → Top match ({similarity_pct:.1f}%): {top_result['document']} > {top_result['section']}")
                    print(f"     {top_result['content'][:100]}...")
            
            print()
    
    def detailed_result_display(self, query: str):
        """Display detailed results for a query"""
        print(f"\n📖 DETAILED RESULTS FOR: '{query}'")
        print("=" * 80)
        
        results = self.vector_db.search_similar(query, top_k=5)
        
        if not results:
            print("No results found")
            return
        
        for idx, result in enumerate(results, 1):
            print(f"\n▶ RESULT {idx}")
            print("-" * 80)
            print(f"Similarity Score: {result['similarity_score']:.1%}")
            print(f"Document: {result['document']}")
            print(f"Section: {result['section']}")
            print(f"Chunk ID: {result['chunk_id']}")
            print(f"\nContent:")
            print("-" * 80)
            print(result['content'])
            print()


def run_full_demo():
    """Run complete demo"""
    demo = VectorDatabaseQueryDemo()
    
    # Display header
    demo.display_header()
    
    # Show statistics
    demo.show_statistics()
    
    # Run comparison search
    demo.comparison_search()
    
    # Show detailed results for sample queries
    print("\n" + "="*80)
    print("📖 DETAILED EXAMPLES")
    print("="*80)
    
    detailed_queries = [
        'What are the top attractions in Paris?',
        'Tell me about your favorite food in Tokyo',
        'Historical monuments in Rome'
    ]
    
    for query in detailed_queries:
        demo.detailed_result_display(query)
        input("Press Enter to continue...")


def main():
    """Main entry point"""
    demo = VectorDatabaseQueryDemo()
    
    demo.display_header()
    demo.show_statistics()
    
    print("\nChoose an option:")
    print("  1. Run full demo with sample queries")
    print("  2. Interactive search mode")
    print("  3. Comparison search")
    print("  4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        run_full_demo()
    elif choice == '2':
        demo.interactive_search()
    elif choice == '3':
        demo.comparison_search()
    else:
        print("Exiting...")
    
    print("\n✅ Demo completed!")


if __name__ == "__main__":
    main()
