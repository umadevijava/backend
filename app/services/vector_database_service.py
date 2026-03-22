"""Enhanced Vector Database Service for document embeddings and retrieval"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import numpy as np
from datetime import datetime

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

CHROMADB_AVAILABLE = False
chromadb = None

def _try_import_chromadb():
    """Try to import chromadb, handling compatibility issues"""
    global CHROMADB_AVAILABLE, chromadb
    try:
        import chromadb
        CHROMADB_AVAILABLE = True
        return True
    except Exception as e:
        logger_temp = logging.getLogger(__name__)
        logger_temp.warning(f"ChromaDB import failed (Python version compatibility?): {e}")
        CHROMADB_AVAILABLE = False
        chromadb = None
        return False

logger = logging.getLogger(__name__)


class VectorDatabaseService:
    """
    Advanced Vector Database Service for document retrieval with embeddings.
    Supports ChromaDB with fallback to in-memory storage.
    """
    
    def __init__(self, db_path: Optional[str] = None, use_chromadb: bool = True):
        """
        Initialize vector database service.
        
        Args:
            db_path: Path to persist vector database
            use_chromadb: Whether to use ChromaDB (if available)
        """
        self.db_path = db_path or Path(__file__).parent.parent.parent / "data" / "vector_db"
        self.db_path = Path(self.db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self.in_memory_embeddings = {}  # Fallback storage
        self.documents_metadata = {}  # Document metadata
        
        self._initialize_embeddings()
        
        # Try to import ChromaDB if requested
        if use_chromadb:
            _try_import_chromadb()
            if CHROMADB_AVAILABLE:
                self._initialize_chromadb()
            else:
                logger.warning("⚠️ ChromaDB not available - using in-memory storage")
        else:
            logger.warning("⚠️ ChromaDB disabled - using in-memory storage")
    
    def _initialize_embeddings(self):
        """Initialize embedding model"""
        try:
            if not SENTENCE_TRANSFORMERS_AVAILABLE:
                logger.warning("⚠️ sentence-transformers not available")
                return
            
            logger.info("📊 Loading embedding model...")
            # Using a high-quality model
            self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
            logger.info("✅ Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Error loading embedding model: {str(e)}")
    
    def _initialize_chromadb(self):
        """Initialize ChromaDB vector database"""
        try:
            logger.info("🗄️  Initializing ChromaDB...")
            self.chroma_client = chromadb.PersistentClient(path=str(self.db_path))
            
            # Create or get collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("✅ ChromaDB collection initialized")
        except Exception as e:
            logger.error(f"❌ Error initializing ChromaDB: {str(e)}")
            self.collection = None
    
    def add_documents(self, chunks: List[Dict[str, Any]], batch_size: int = 100) -> int:
        """
        Add processed document chunks to the vector database.
        
        Args:
            chunks: List of document chunks with metadata
            batch_size: Number of chunks to process at once
            
        Returns:
            Number of chunks successfully added
        """
        if not chunks:
            logger.warning("⚠️ No chunks to add")
            return 0
        
        logger.info(f"📥 Adding {len(chunks)} chunks to vector database...")
        
        added_count = 0
        
        # Process in batches
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            
            try:
                ids = []
                documents = []
                metadatas = []
                embeddings = []
                
                for chunk in batch:
                    chunk_id = chunk.get('chunk_id', f"chunk_{i}_{len(ids)}")
                    content = chunk.get('content', '')
                    
                    ids.append(chunk_id)
                    documents.append(content)
                    
                    # Create metadata
                    metadata = {
                        'document': chunk.get('document', 'unknown'),
                        'section': chunk.get('section', 'general'),
                        'length': chunk.get('length', len(content)),
                        'timestamp': datetime.now().isoformat()
                    }
                    metadatas.append(metadata)
                    
                    # Generate embedding
                    if self.embedding_model:
                        try:
                            embedding = self.embedding_model.encode(content, convert_to_numpy=True)
                            embeddings.append(embedding.tolist())
                            
                            # Cache embedding
                            self.in_memory_embeddings[chunk_id] = embedding.tolist()
                        except Exception as e:
                            logger.warning(f"⚠️ Failed to embed {chunk_id}: {str(e)}")
                            embeddings.append(None)
                    
                    # Store metadata
                    self.documents_metadata[chunk_id] = {
                        **metadata,
                        'content': content
                    }
                
                # Add to ChromaDB if available
                if self.collection and embeddings:
                    try:
                        # Filter out None embeddings
                        valid_data = [
                            (id_, doc, meta, emb)
                            for id_, doc, meta, emb in zip(ids, documents, metadatas, embeddings)
                            if emb is not None
                        ]
                        
                        if valid_data:
                            ids_v, docs_v, metas_v, embs_v = zip(*valid_data)
                            self.collection.upsert(
                                ids=list(ids_v),
                                documents=list(docs_v),
                                metadatas=list(metas_v),
                                embeddings=list(embs_v)
                            )
                            added_count += len(valid_data)
                    except Exception as e:
                        logger.error(f"❌ Error adding to ChromaDB: {str(e)}")
                
                logger.info(f"✅ Batch {i//batch_size + 1}: Added {len(ids)} chunks")
                
            except Exception as e:
                logger.error(f"❌ Error processing batch: {str(e)}")
        
        logger.info(f"📊 Total chunks added: {added_count}")
        return added_count
    
    def search_similar(self, query: str, top_k: int = 5, 
                      similarity_threshold: float = 0.3) -> List[Dict[str, Any]]:
        """
        Search for similar documents using semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score to include
            
        Returns:
            List of similar documents with relevance scores
        """
        logger.info(f"🔍 Searching for similar documents: '{query}'")
        
        if not self.embedding_model:
            logger.error("❌ Embedding model not available")
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query, convert_to_numpy=True)
            
            results = []
            
            # Search using ChromaDB if available
            if self.collection:
                try:
                    search_results = self.collection.query(
                        query_embeddings=[query_embedding.tolist()],
                        n_results=top_k * 2,  # Get more results for filtering
                        include=['documents', 'metadatas', 'distances']
                    )
                    
                    if search_results['ids'] and len(search_results['ids']) > 0:
                        for idx, (doc_id, distance, metadata) in enumerate(
                            zip(search_results['ids'][0], 
                                search_results['distances'][0],
                                search_results['metadatas'][0])
                        ):
                            # Convert distance to similarity (cosine distance to similarity)
                            similarity = 1 - distance
                            
                            if similarity >= similarity_threshold:
                                results.append({
                                    'chunk_id': doc_id,
                                    'document': metadata.get('document', 'unknown'),
                                    'section': metadata.get('section', 'general'),
                                    'content': search_results['documents'][0][idx],
                                    'similarity_score': round(float(similarity), 4),
                                    'rank': len(results) + 1
                                })
                            
                            if len(results) >= top_k:
                                break
                    
                    logger.info(f"🎯 ChromaDB search: Found {len(results)} similar chunks")
                    return results
                    
                except Exception as e:
                    logger.error(f"❌ ChromaDB search error: {str(e)}")
            
            # Fallback to in-memory search
            logger.info("⚠️ Falling back to in-memory search...")
            
            results = self._similarity_search_memory(query_embedding, top_k, similarity_threshold)
            logger.info(f"🎯 Memory search: Found {len(results)} similar chunks")
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error searching: {str(e)}")
            return []
    
    def _similarity_search_memory(self, query_embedding: np.ndarray, 
                                  top_k: int, threshold: float) -> List[Dict[str, Any]]:
        """
        Search using in-memory embeddings.
        
        Args:
            query_embedding: Query embedding
            top_k: Number of results
            threshold: Similarity threshold
            
        Returns:
            List of similar documents
        """
        results = []
        
        # Calculate similarities
        similarities = {}
        for chunk_id, embedding in self.in_memory_embeddings.items():
            # Calculate cosine similarity
            similarity = np.dot(query_embedding, embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(embedding)
            )
            
            if similarity >= threshold:
                similarities[chunk_id] = similarity
        
        # Sort by similarity and get top k
        sorted_ids = sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        for rank, (chunk_id, similarity) in enumerate(sorted_ids, 1):
            metadata = self.documents_metadata.get(chunk_id, {})
            results.append({
                'chunk_id': chunk_id,
                'document': metadata.get('document', 'unknown'),
                'section': metadata.get('section', 'general'),
                'content': metadata.get('content', ''),
                'similarity_score': round(float(similarity), 4),
                'rank': rank
            })
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {
            'in_memory_embeddings': len(self.in_memory_embeddings),
            'documents_stored': len(self.documents_metadata),
            'embedding_model_available': self.embedding_model is not None,
            'chromadb_available': self.collection is not None,
            'database_path': str(self.db_path)
        }
        
        if self.collection:
            try:
                count = self.collection.count()
                stats['chromadb_count'] = count
            except:
                pass
        
        return stats
    
    def clear_database(self) -> bool:
        """Clear all data from database"""
        try:
            logger.warning("🗑️  Clearing vector database...")
            
            self.in_memory_embeddings.clear()
            self.documents_metadata.clear()
            
            if self.collection:
                # Delete collection and recreate
                try:
                    self.chroma_client.delete_collection(name="documents")
                    self.collection = self.chroma_client.get_or_create_collection(
                        name="documents",
                        metadata={"hnsw:space": "cosine"}
                    )
                except:
                    pass
            
            logger.info("✅ Database cleared")
            return True
        except Exception as e:
            logger.error(f"❌ Error clearing database: {str(e)}")
            return False
    
    def export_metadata(self, export_path: str) -> bool:
        """Export metadata to JSON"""
        try:
            export_file = Path(export_path)
            export_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Prepare data for JSON (remove embeddings which are too large)
            export_data = {
                'documents': {
                    chunk_id: {k: v for k, v in meta.items() if k != 'content'}
                    for chunk_id, meta in self.documents_metadata.items()
                },
                'statistics': self.get_statistics(),
                'export_date': datetime.now().isoformat()
            }
            
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Metadata exported to {export_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error exporting metadata: {str(e)}")
            return False
