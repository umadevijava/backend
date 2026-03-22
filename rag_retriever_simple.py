"""
Simplified RAG Retriever - Easy integration without langchain
"""

import logging
from pathlib import Path
from typing import List, Dict
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class RAGRetriever:
    """Retriever for RAG system"""
    
    def __init__(self, vector_db_path: str = './vector_db'):
        """Initialize retriever"""
        self.vector_db_path = vector_db_path
        self.embedding_model_name = 'all-MiniLM-L6-v2'
        
        self._init_embeddings()
        self._init_vector_db()
        
    def _init_embeddings(self):
        """Initialize embedding model"""
        try:
            logger.info(f"Loading embedding model...")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            logger.info("✓ Embedding model loaded")
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise
    
    def _init_vector_db(self):
        """Initialize vector database"""
        try:
            settings = Settings(
                chroma_db_impl="duckdb",
                persist_directory=self.vector_db_path,
                anonymized_telemetry=False
            )
            
            self.client = chromadb.Client(settings)
            self.collection = self.client.get_collection(name="tourism_docs")
            
            count = self.collection.count()
            logger.info(f"✓ Vector database connected ({count} chunks)")
            
        except Exception as e:
            logger.error(f"Error initializing vector database: {e}")
            raise
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """Retrieve relevant chunks"""
        try:
            query_embedding = self.embedding_model.encode(query).tolist()
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            retrieved = []
            if results['ids'] and len(results['ids']) > 0:
                for i, chunk_id in enumerate(results['ids'][0]):
                    distance = results['distances'][0][i]
                    similarity = 1 - distance
                    
                    retrieved.append({
                        'id': chunk_id,
                        'content': results['documents'][0][i],
                        'source': results['metadatas'][0][i]['source'],
                        'type': results['metadatas'][0][i]['type'],
                        'similarity': round(similarity, 4)
                    })
            
            return retrieved
            
        except Exception as e:
            logger.error(f"Error retrieving: {e}")
            raise
    
    def get_context(self, query: str, top_k: int = 3) -> str:
        """Get formatted context for LLM"""
        chunks = self.retrieve(query, top_k=top_k)
        
        if not chunks:
            return "No relevant information found."
        
        context = "Relevant Context:\n\n"
        for i, chunk in enumerate(chunks, 1):
            context += f"[{i}. Source: {chunk['source']} | Similarity: {chunk['similarity']}]\n"
            context += f"{chunk['content']}\n\n"
        
        return context
    
    def get_stats(self) -> Dict:
        """Get database stats"""
        try:
            return {
                'total_chunks': self.collection.count(),
                'database_path': str(self.vector_db_path),
                'embedding_model': self.embedding_model_name,
                'collection_name': 'tourism_docs'
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}


class RAGContextProvider:
    """High-level interface for RAG integration"""
    
    def __init__(self, vector_db_path: str = './vector_db'):
        """Initialize context provider"""
        self.retriever = RAGRetriever(vector_db_path=vector_db_path)
    
    def enhance_prompt(self, user_query: str, system_prompt: str = "", 
                       top_k: int = 3) -> str:
        """Enhance prompt with context"""
        context = self.retriever.get_context(user_query, top_k=top_k)
        
        enhanced_prompt = f"""{system_prompt}

{context}

User Query: {user_query}

Please answer based on the provided context. If not in context, mention it's not in the tourism guide database."""
        
        return enhanced_prompt
    
    def get_sources(self, query: str, top_k: int = 3) -> List[str]:
        """Get source documents"""
        chunks = self.retriever.retrieve(query, top_k=top_k)
        sources = set()
        for chunk in chunks:
            sources.add(chunk['source'])
        return list(sources)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    backend_dir = Path(__file__).parent
    vector_db_path = backend_dir / 'vector_db'
    
    try:
        retriever = RAGRetriever(vector_db_path=str(vector_db_path))
        
        stats = retriever.get_stats()
        print(f"\nVector Database Stats:")
        print(f"  Chunks: {stats['total_chunks']}")
        print(f"  Model: {stats['embedding_model']}")
        
        test_queries = [
            "Paris tourist attractions",
            "Egyptian temples",
            "Rome landmarks"
        ]
        
        for query in test_queries:
            print(f"\n{'='*60}")
            print(f"Query: {query}")
            results = retriever.retrieve(query, top_k=2)
            
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['source']} (Similarity: {result['similarity']})")
                print(f"   {result['content'][:100]}...")
    
    except Exception as e:
        print(f"Error: {e}")
