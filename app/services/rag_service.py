"""RAG (Retrieval-Augmented Generation) Service for Tourist Places"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import json
import pickle

# Lazy imports for heavy dependencies
SENTENCE_TRANSFORMERS_AVAILABLE = False
SentenceTransformer = None
CHROMADB_AVAILABLE = False
chromadb = None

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
            logging.debug("sentence-transformers not available")
            return False
    return True

def try_import_chromadb():
    """Try to import chromadb, handling Python version incompatibilities"""
    global CHROMADB_AVAILABLE, chromadb
    if not CHROMADB_AVAILABLE:
        try:
            import chromadb as chroma_module
            chromadb = chroma_module
            CHROMADB_AVAILABLE = True
            return True
        except Exception as e:
            logging.debug(f"ChromaDB import failed: {e}")
            CHROMADB_AVAILABLE = False
            return False
    return True

from app.services.pdf_extractor import PDFExtractor

logger = logging.getLogger(__name__)


class RAGService:
    """
    Retrieval-Augmented Generation service for tourist places.
    Uses embeddings and vector search for accurate responses.
    """

    def __init__(self, pdf_path: Optional[str] = None):
        """
        Initialize RAG service.
        
        Args:
            pdf_path: Path to Andhra Pradesh tourist places PDF
        """
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self.embeddings_cache = {}
        self.places_data: List[Dict[str, Any]] = []
        self.pdf_extractor = PDFExtractor()
        
        self._initialize_embeddings()
        self._initialize_vector_db()
        
        if pdf_path:
            self.load_pdf_data(pdf_path)

    def _initialize_embeddings(self):
        """Initialize sentence transformer for embeddings (lazy-loaded)"""
        # Don't load the model during init - load it on first use
        # This significantly speeds up server startup
        logger.info("📊 Embedding model will be loaded on first use")

    def _ensure_embedding_model(self):
        """Ensure embedding model is loaded, loading it if necessary"""
        if self.embedding_model is None:
            try:
                lazy_import_sentence_transformers()
                if SENTENCE_TRANSFORMERS_AVAILABLE:
                    logger.info("📊 Loading embedding model (sentence-transformers) on first use...")
                    self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                    logger.info("✅ Embedding model loaded")
                else:
                    logger.warning("⚠️ sentence-transformers not available")
            except Exception as e:
                logger.error(f"❌ Error loading embedding model: {str(e)}")
                logger.warning("⚠️ Falling back to keyword search only")

    def _initialize_vector_db(self):
        """Initialize ChromaDB vector database"""
        try:
            # Try to import chromadb
            if not try_import_chromadb():
                logger.warning("⚠️ chromadb not available - using memory-based search")
                self.embeddings_cache = {}
                self.collection = None
                return
            
            # Create persistent client
            chroma_path = Path(__file__).parent.parent.parent / "data" / "chroma"
            chroma_path.mkdir(parents=True, exist_ok=True)
            
            try:
                # Try to create PersistentClient
                self.chroma_client = chromadb.PersistentClient(path=str(chroma_path))
                
                # Get or create collection
                self.collection = self.chroma_client.get_or_create_collection(
                    name="tourist_places",
                    metadata={"hnsw:space": "cosine"}
                )
                logger.info("✅ ChromaDB collection initialized")
            except Exception as e:
                logger.warning(f"⚠️ ChromaDB initialization failed ({str(e)}) - using in-memory storage")
                self.embeddings_cache = {}
                self.collection = None
                
        except Exception as e:
            logger.error(f"⚠️ Error initializing ChromaDB: {str(e)} - using fallback method")
            self.embeddings_cache = {}
            self.collection = None

    def load_pdf_data(self, pdf_path: str) -> bool:
        """
        Load tourist places data from PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"📂 Loading PDF data from {pdf_path}")
            
            # Extract places from PDF
            places = self.pdf_extractor.extract_from_pdf(pdf_path)
            
            if not places:
                logger.warning("No places extracted from PDF")
                return False
            
            self.places_data = places
            
            # Add to vector database if available
            if self.embedding_model and self.collection:
                self._index_places_in_db(places)
            else:
                logger.warning("Embedding model or ChromaDB not available. Using keyword search only.")
            
            logger.info(f"✅ Loaded {len(places)} tourist places")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading PDF data: {str(e)}")
            return False

    def _index_places_in_db(self, places: List[Dict[str, Any]]):
        """
        Index places in vector database.
        
        Args:
            places: List of place dictionaries to index
        """
        try:
            # Ensure embedding model is loaded
            self._ensure_embedding_model()
            
            logger.info("🔍 Indexing places in vector database...")
            
            ids = []
            documents = []
            metadatas = []
            embeddings_list = []
            
            for idx, place in enumerate(places):
                place_id = f"place_{idx}"
                
                # Create embeddings from place details
                document_text = f"{place.get('name')}. {place.get('description')}"
                
                ids.append(place_id)
                documents.append(document_text)
                metadatas.append({
                    "name": place.get("name", ""),
                    "location": place.get("location", ""),
                    "district": place.get("district", ""),
                    "type": place.get("type", ""),
                    "state": place.get("state", "Andhra Pradesh")
                })
                
                # Generate embedding if model available
                if self.embedding_model:
                    try:
                        embedding = self.embedding_model.encode(document_text).tolist()
                        embeddings_list.append(embedding)
                        # Also cache for later use
                        self.embeddings_cache[place_id] = embedding
                    except Exception as e:
                        logger.warning(f"Could not embed {place_id}: {str(e)}")
                        embeddings_list.append(None)
            
            # Add to ChromaDB collection if available
            if self.collection:
                try:
                    # Filter out None embeddings
                    valid_ids = []
                    valid_documents = []
                    valid_metadatas = []
                    valid_embeddings = []
                    
                    for id_, doc, meta, emb in zip(ids, documents, metadatas, embeddings_list):
                        if emb is not None:
                            valid_ids.append(id_)
                            valid_documents.append(doc)
                            valid_metadatas.append(meta)
                            valid_embeddings.append(emb)
                    
                    if valid_ids:
                        self.collection.upsert(
                            ids=valid_ids,
                            embeddings=valid_embeddings,
                            metadatas=valid_metadatas,
                            documents=valid_documents
                        )
                        logger.info(f"✅ Indexed {len(valid_ids)} places in ChromaDB")
                except Exception as e:
                    logger.warning(f"⚠️ ChromaDB indexing failed: {str(e)} - using cache only")
            else:
                logger.info(f"✅ Cached embeddings for {len(places)} places in memory")
            
        except Exception as e:
            logger.error(f"❌ Error indexing places: {str(e)}")
            logger.warning("⚠️ Will fall back to keyword search")

    def search_places(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for tourist places using semantic similarity.
        
        Args:
            query: User search query
            top_k: Number of top results to return
            
        Returns:
            List of matching places with relevance scores
        """
        try:
            results = []
            
            # Try vector search first
            if self.embedding_model and self.collection:
                results = self._vector_search(query, top_k)
            
            # Fall back to keyword search if no results
            if not results:
                results = self._keyword_search(query, top_k)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error searching places: {str(e)}")
            return []

    def _vector_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Perform semantic search using embeddings.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of matching places
        """
        try:
            # Ensure embedding model is loaded
            self._ensure_embedding_model()
            
            # Generate embedding for query
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in ChromaDB
            search_results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            results = []
            if search_results['ids'] and len(search_results['ids']) > 0:
                for doc, metadata, distance in zip(
                    search_results['documents'][0],
                    search_results['metadatas'][0],
                    search_results['distances'][0]
                ):
                    # Convert distance to similarity score (cosine distance)
                    similarity = 1 - distance
                    
                    results.append({
                        "name": metadata.get("name", ""),
                        "description": doc,
                        "location": metadata.get("location", ""),
                        "district": metadata.get("district", ""),
                        "type": metadata.get("type", ""),
                        "state": metadata.get("state", ""),
                        "relevance_score": round(similarity, 3)
                    })
            
            logger.info(f"🔍 Vector search found {len(results)} results for: {query}")
            return results
            
        except Exception as e:
            logger.error(f"❌ Error in vector search: {str(e)}")
            return []

    def _keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Perform keyword-based search.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of matching places
        """
        try:
            query_lower = query.lower()
            results = []
            
            # Search by name and description
            for place in self.places_data:
                name_match = query_lower in place.get("name", "").lower()
                description_match = query_lower in place.get("description", "").lower()
                location_match = query_lower in place.get("location", "").lower()
                
                if name_match or description_match or location_match:
                    # Calculate relevance score
                    score = 0
                    if name_match:
                        score += 1.0
                    if description_match:
                        score += 0.5
                    if location_match:
                        score += 0.7
                    
                    place_copy = place.copy()
                    place_copy["relevance_score"] = round(score, 3)
                    results.append(place_copy)
            
            # Sort by relevance and return top k
            results = sorted(results, key=lambda x: x["relevance_score"], reverse=True)[:top_k]
            
            logger.info(f"🔎 Keyword search found {len(results)} results for: {query}")
            return results
            
        except Exception as e:
            logger.error(f"❌ Error in keyword search: {str(e)}")
            return []

    def get_place_details(self, place_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific place.
        
        Args:
            place_name: Name of the place
            
        Returns:
            Place details or None if not found
        """
        for place in self.places_data:
            if place.get("name", "").lower() == place_name.lower():
                return place
        return None

    def get_places_by_district(self, district: str) -> List[Dict[str, Any]]:
        """Get all places in a specific district"""
        return self.pdf_extractor.get_places_by_district(district)

    def get_places_by_type(self, place_type: str) -> List[Dict[str, Any]]:
        """Get all places of a specific type"""
        return self.pdf_extractor.get_places_by_type(place_type)

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about loaded data"""
        indexed_count = 0
        if self.collection:
            try:
                indexed_count = self.collection.count()
            except:
                indexed_count = len(self.embeddings_cache)
        else:
            indexed_count = len(self.embeddings_cache)
            
        return {
            "total_places": len(self.places_data),
            "vector_db_available": self.collection is not None,
            "embedding_model_available": self.embedding_model is not None,
            "places_indexed": indexed_count,
            "fallback_mode": self.collection is None and self.embedding_model is not None
        }
