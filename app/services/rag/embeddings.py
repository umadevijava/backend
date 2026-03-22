"""Embedding Module - Converts text to embeddings"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np

logger = logging.getLogger(__name__)

# Lazy imports for heavy dependencies
SENTENCE_TRANSFORMERS_AVAILABLE = False
SentenceTransformer = None

def lazy_import_sentence_transformers():
    """Lazy import sentence transformers on first use"""
    global SENTENCE_TRANSFORMERS_AVAILABLE, SentenceTransformer
    if not SENTENCE_TRANSFORMERS_AVAILABLE:
        try:
            from sentence_transformers import SentenceTransformer as ST
            SentenceTransformer = ST
            SENTENCE_TRANSFORMERS_AVAILABLE = True
            return True
        except ImportError:
            SENTENCE_TRANSFORMERS_AVAILABLE = False
            logger.warning("sentence-transformers not available")
            return False
    return True


class EmbeddingService:
    """Handles text embedding using various models"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding service
        
        Args:
            model_name: Name of embedding model to use
        """
        self.model_name = model_name
        self.model = None
        self.embedding_dim = 384  # Default for MiniLM
        
        # Don't load model during init - load it on first use
        logger.info(f"EmbeddingService initialized with model (lazy loading): {model_name}")
    
    def _ensure_model(self):
        """Ensure embedding model is loaded, loading it if necessary"""
        if self.model is None:
            lazy_import_sentence_transformers()
            if not SENTENCE_TRANSFORMERS_AVAILABLE:
                logger.warning("Sentence transformers not available, using fallback embeddings")
                return
            
            try:
                logger.info(f"Loading embedding model on first use: {self.model_name}")
                self.model = SentenceTransformer(self.model_name)
                
                # Get embedding dimension
                test_embedding = self.model.encode(["test"])
                self.embedding_dim = test_embedding.shape[1]
                
                logger.info(f"✅ Model loaded successfully - embedding dimension: {self.embedding_dim}")
            
            except Exception as e:
                logger.error(f"❌ Error loading embedding model: {str(e)}")
                self.model = None
    
    def _initialize_model(self):
        """Placeholder for backward compatibility"""
        # Model will be initialized on first use
        pass
    
    def embed_chunks(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Convert chunks to embeddings
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            List of chunks with embeddings added
        """
        texts = [chunk['content'] for chunk in chunks]
        
        embeddings = self.embed_texts(texts)
        
        # Add embeddings to chunks
        for i, chunk in enumerate(chunks):
            chunk['embedding'] = embeddings[i].tolist() if i < len(embeddings) else None
        
        logger.info(f"✅ Embedded {len(chunks)} chunks")
        return chunks
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Embed a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            Numpy array of embeddings
        """
        # Ensure model is loaded
        self._ensure_model()
        
        if self.model is None:
            logger.warning("No embedding model available, returning zero vectors")
            return np.zeros((len(texts), self.embedding_dim))
        
        try:
            embeddings = self.model.encode(texts, show_progress_bar=False)
            return embeddings
        
        except Exception as e:
            logger.error(f"Error embedding texts: {str(e)}")
            return np.zeros((len(texts), self.embedding_dim))
    
    def embed_text(self, text: str) -> Optional[np.ndarray]:
        """
        Embed a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        embeddings = self.embed_texts([text])
        return embeddings[0] if len(embeddings) > 0 else None
    
    def embed_query(self, query: str) -> Optional[np.ndarray]:
        """
        Embed a query (same as embed_text but conceptually for queries)
        
        Args:
            query: Query text
            
        Returns:
            Query embedding vector
        """
        return self.embed_text(query)
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Cosine similarity score (0-1)
        """
        # Normalize vectors
        v1 = vec1 / (np.linalg.norm(vec1) + 1e-8)
        v2 = vec2 / (np.linalg.norm(vec2) + 1e-8)
        
        # Calculate cosine similarity
        similarity = np.dot(v1, v2)
        return float(similarity)


# Global embedding service instance
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service(model_name: str = "all-MiniLM-L6-v2") -> EmbeddingService:
    """Get or create embedding service instance"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService(model_name)
    return _embedding_service
