"""Vector Database Module - Stores and retrieves embeddings"""

import logging
import json
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

# Try to import ChromaDB
try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("ChromaDB not available, using in-memory storage")


class VectorDatabase:
    """Vector database for storing and retrieving embeddings"""
    
    def __init__(self, db_path: str = "data/vector_db", use_chroma: bool = True):
        """
        Initialize vector database
        
        Args:
            db_path: Path to store vector database
            use_chroma: Whether to use ChromaDB
        """
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.use_chroma = use_chroma and CHROMADB_AVAILABLE
        self.client = None
        self.collection = None
        self.in_memory_store = {}  # Fallback in-memory storage
        
        if self.use_chroma:
            self._initialize_chroma()
        else:
            logger.info("Using in-memory vector storage")
        
        logger.info(f"VectorDatabase initialized at {self.db_path}")
    
    def _initialize_chroma(self):
        """Initialize ChromaDB client"""
        try:
            self.client = chromadb.PersistentClient(path=str(self.db_path))
            self.collection = self.client.get_or_create_collection(
                name="tourism_rag",
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("✅ ChromaDB initialized successfully")
        except Exception as e:
            logger.error(f"❌ Error initializing ChromaDB: {str(e)}")
            self.use_chroma = False
    
    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        """
        Add chunks with embeddings to database
        
        Args:
            chunks: List of chunks with embeddings
            
        Returns:
            Number of chunks added
        """
        added_count = 0
        
        for i, chunk in enumerate(chunks):
            try:
                chunk_id = f"chunk_{i}"
                
                if self.use_chroma and self.collection:
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[chunk_id],
                        embeddings=[chunk['embedding']],
                        metadatas=[chunk['metadata']],
                        documents=[chunk['content']]
                    )
                else:
                    # Store in memory
                    self.in_memory_store[chunk_id] = {
                        'content': chunk['content'],
                        'embedding': np.array(chunk['embedding']),
                        'metadata': chunk['metadata']
                    }
                
                added_count += 1
            
            except Exception as e:
                logger.error(f"Error adding chunk {i}: {str(e)}")
                continue
        
        logger.info(f"✅ Added {added_count} chunks to vector database")
        return added_count
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar chunks
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            
        Returns:
            List of similar chunks with relevance scores
        """
        results = []
        
        if self.use_chroma and self.collection:
            try:
                # Search in ChromaDB
                search_results = self.collection.query(
                    query_embeddings=[query_embedding.tolist()],
                    n_results=top_k,
                    include=["embeddings", "metadatas", "documents", "distances"]
                )
                
                if search_results['documents'] and len(search_results['documents']) > 0:
                    for i, doc in enumerate(search_results['documents'][0]):
                        # ChromaDB returns distances, convert to similarity (1 - distance for cosine)
                        distance = search_results['distances'][0][i] if i < len(search_results['distances'][0]) else 0
                        similarity = 1 - distance if isinstance(distance, (int, float)) else 0
                        
                        results.append({
                            'content': doc,
                            'metadata': search_results['metadatas'][0][i] if i < len(search_results['metadatas'][0]) else {},
                            'relevance_score': float(similarity)
                        })
            except Exception as e:
                logger.error(f"Error searching ChromaDB: {str(e)}")
                results = []
        else:
            # Search in-memory store
            results = self._search_in_memory(query_embedding, top_k)
        
        # Sort by relevance score
        results = sorted(results, key=lambda x: x['relevance_score'], reverse=True)
        
        logger.info(f"Found {len(results)} similar chunks")
        return results[:top_k]
    
    def _search_in_memory(self, query_embedding: np.ndarray, top_k: int) -> List[Dict[str, Any]]:
        """
        Search in in-memory store
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results
            
        Returns:
            List of results
        """
        results = []
        
        for chunk_id, chunk_data in self.in_memory_store.items():
            # Calculate cosine similarity
            query_vec = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
            chunk_vec = chunk_data['embedding'] / (np.linalg.norm(chunk_data['embedding']) + 1e-8)
            
            similarity = float(np.dot(query_vec, chunk_vec))
            
            results.append({
                'content': chunk_data['content'],
                'metadata': chunk_data['metadata'],
                'relevance_score': similarity
            })
        
        return sorted(results, key=lambda x: x['relevance_score'], reverse=True)[:top_k]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics
        
        Returns:
            Statistics dictionary
        """
        if self.use_chroma and self.collection:
            count = self.collection.count()
        else:
            count = len(self.in_memory_store)
        
        return {
            'total_chunks': count,
            'backend': 'ChromaDB' if self.use_chroma else 'In-Memory',
            'db_path': str(self.db_path)
        }
    
    def clear(self):
        """Clear all data from database"""
        if self.use_chroma and self.collection:
            # Delete all from collection
            all_ids = self.collection.get()['ids']
            if all_ids:
                self.collection.delete(ids=all_ids)
        else:
            self.in_memory_store.clear()
        
        logger.info("Vector database cleared")
    
    def save_metadata(self):
        """Save database metadata"""
        metadata = self.get_statistics()
        metadata_path = self.db_path / "metadata.json"
        
        try:
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            logger.info(f"Metadata saved to {metadata_path}")
        except Exception as e:
            logger.error(f"Error saving metadata: {str(e)}")


# Global vector database instance
_vector_db: Optional[VectorDatabase] = None


def get_vector_database(db_path: str = "data/vector_db") -> VectorDatabase:
    """Get or create vector database instance"""
    global _vector_db
    if _vector_db is None:
        _vector_db = VectorDatabase(db_path)
    return _vector_db
