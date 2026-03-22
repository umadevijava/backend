"""
RAG Retrieval Module - Easy integration with chatbot
Handles retrieval of context from vector database
"""

import logging
from pathlib import Path
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class RAGRetriever:
    """
    Retriever for RAG system - retrieves relevant chunks for queries
    """
    
    def __init__(self, vector_db_path: str = './vector_db', 
                 embedding_model: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the retriever
        
        Args:
            vector_db_path: Path to vector database
            embedding_model: Name of the embedding model to use
        """
        self.vector_db_path = vector_db_path
        self.embedding_model_name = embedding_model
        
        # Initialize components
        self._init_embeddings()
        self._init_vector_db()
        
    def _init_embeddings(self):
        """Initialize embedding model"""
        try:
            logger.info(f"Loading embedding model: {self.embedding_model_name}")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            logger.info("✓ Embedding model loaded")
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise
    
    def _init_vector_db(self):
        """Initialize vector database connection"""
        try:
            settings = Settings(
                chroma_db_impl="duckdb",
                persist_directory=self.vector_db_path,
                anonymized_telemetry=False
            )
            
            self.client = chromadb.Client(settings)
            self.collection = self.client.get_collection(
                name="tourism_docs"
            )
            
            # Get collection stats
            collection_count = self.collection.count()
            logger.info(f"✓ Vector database connected ({collection_count} chunks)")
            
        except Exception as e:
            logger.error(f"Error initializing vector database: {e}")
            raise
    
    def retrieve(self, query: str, top_k: int = 5, 
                 similarity_threshold: float = 0.0) -> List[Dict]:
        """
        Retrieve relevant chunks for a query
        
        Args:
            query: User query
            top_k: Number of chunks to retrieve
            similarity_threshold: Minimum similarity score (0-1)
            
        Returns:
            List of relevant chunks with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search vector database
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            # Format results
            retrieved_items = []
            
            if results['ids'] and len(results['ids']) > 0:
                for i, chunk_id in enumerate(results['ids'][0]):
                    # Calculate similarity (1 - distance for cosine distance)
                    distance = results['distances'][0][i]
                    similarity = 1 - distance
                    
                    # Filter by threshold
                    if similarity >= similarity_threshold:
                        retrieved_items.append({
                            'id': chunk_id,
                            'content': results['documents'][0][i],
                            'source': results['metadatas'][0][i]['source'],
                            'type': results['metadatas'][0][i]['type'],
                            'similarity': round(similarity, 4),
                            'distance': round(distance, 4)
                        })
            
            logger.info(f"Retrieved {len(retrieved_items)} chunks for query: {query[:50]}...")
            return retrieved_items
            
        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            raise
    
    def get_context(self, query: str, top_k: int = 3) -> str:
        """
        Get formatted context string for LLM
        
        Args:
            query: User query
            top_k: Number of chunks to retrieve
            
        Returns:
            Formatted context string
        """
        chunks = self.retrieve(query, top_k=top_k)
        
        if not chunks:
            return "No relevant information found."
        
        context = "Relevant Context:\n\n"
        
        for i, chunk in enumerate(chunks, 1):
            context += f"[Source: {chunk['source']} | Similarity: {chunk['similarity']}]\n"
            context += f"{chunk['content']}\n\n"
        
        return context
    
    def get_stats(self) -> Dict:
        """Get vector database statistics"""
        try:
            stats = {
                'total_chunks': self.collection.count(),
                'database_path': str(self.vector_db_path),
                'embedding_model': self.embedding_model_name,
                'collection_name': 'tourism_docs'
            }
            return stats
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}


class RAGContextProvider:
    """
    High-level interface for integrating RAG with chatbot
    """
    
    def __init__(self, vector_db_path: str = './vector_db'):
        """Initialize context provider"""
        self.retriever = RAGRetriever(vector_db_path=vector_db_path)
    
    def enhance_prompt(self, user_query: str, system_prompt: str = "", 
                       top_k: int = 3) -> str:
        """
        Enhance a prompt with relevant context
        
        Args:
            user_query: The user's question
            system_prompt: Optional system prompt
            top_k: Number of chunks to retrieve
            
        Returns:
            Enhanced prompt with context
        """
        context = self.retriever.get_context(user_query, top_k=top_k)
        
        enhanced_prompt = f"""{system_prompt}

{context}

User Query: {user_query}

Please answer the user's query based on the provided context. If the context doesn't contain relevant information, you can provide general knowledge but mention that it's not from the tourism guide database."""
        
        return enhanced_prompt
    
    def get_sources(self, query: str, top_k: int = 3) -> List[str]:
        """Get source documents for a query"""
        chunks = self.retriever.retrieve(query, top_k=top_k)
        sources = set()
        for chunk in chunks:
            sources.add(chunk['source'])
        return list(sources)


# Example usage
if __name__ == '__main__':
    import logging
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Initialize retriever
    backend_dir = Path(__file__).parent
    vector_db_path = backend_dir / 'vector_db'
    
    retriever = RAGRetriever(vector_db_path=str(vector_db_path))
    
    # Test queries
    test_queries = [
        "Tourist attractions in Paris",
        "Ancient temples in Egypt",
        "Best food in Rome"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print('='*60)
        
        results = retriever.retrieve(query, top_k=3)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Source: {result['source']} (Similarity: {result['similarity']})")
            print(f"   {result['content'][:150]}...")
