"""
Standalone RAG System - No external dependencies for vector store
Uses JSON for local storage and numpy for similarity calculation
"""

import json
import logging
import re
import numpy as np
from pathlib import Path
from typing import List, Dict
import pypdf
from sentence_transformers import SentenceTransformer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LocalVectorStore:
    """Local vector store using JSON and numpy"""
    
    def __init__(self, storage_path: str = './vector_db'):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.embeddings_file = self.storage_path / 'embeddings.npy'
        self.metadata_file = self.storage_path / 'metadata.json'
        
        self.embeddings = None
        self.metadata = []
        
    def save(self, embeddings: np.ndarray, metadata: List[Dict]):
        """Save embeddings and metadata"""
        logger.info(f"Saving {len(embeddings)} embeddings to local store...")
        
        # Save embeddings
        np.save(str(self.embeddings_file), embeddings)
        
        # Save metadata
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info("✓ Saved to disk")
        
        self.embeddings = embeddings
        self.metadata = metadata
    
    def load(self):
        """Load embeddings and metadata"""
        if not self.embeddings_file.exists():
            logger.warning("Vector store not found")
            return False
        
        logger.info("Loading vector store...")
        self.embeddings = np.load(str(self.embeddings_file))
        
        with open(self.metadata_file, 'r') as f:
            self.metadata = json.load(f)
        
        logger.info(f"✓ Loaded {len(self.embeddings)} embeddings")
        return True
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict]:
        """Search for similar embeddings using cosine similarity"""
        if self.embeddings is None or len(self.embeddings) == 0:
            return []
        
        # Normalize embeddings
        embeddings_norm = self.embeddings / (np.linalg.norm(self.embeddings, axis=1, keepdims=True) + 1e-8)
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
        
        # Cosine similarity
        similarities = np.dot(embeddings_norm, query_norm)
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if idx < len(self.metadata):
                results.append({
                    'index': int(idx),
                    'similarity': float(similarities[idx]),
                    'metadata': self.metadata[idx]
                })
        
        return results
    
    def get_count(self) -> int:
        """Get number of stored embeddings"""
        return len(self.metadata) if self.metadata else 0


class DataCleaner:
    """Clean text data"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean text"""
        text = ' '.join(text.split())
        text = re.sub(r'\s+', ' ', text)
        return text.strip()


class DocumentProcessor:
    """Load documents"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.cleaner = DataCleaner()
        
    def load_documents(self) -> List[Dict]:
        """Load all documents"""
        logger.info(f"Loading documents from {self.data_dir}")
        documents = []
        
        # Text files
        for txt_file in sorted(self.data_dir.glob('*.txt')):
            try:
                logger.info(f"  {txt_file.name}")
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    content = self.cleaner.clean_text(content)
                    documents.append({
                        'content': content,
                        'source': txt_file.name,
                        'type': 'text'
                    })
                    logger.info(f"    ✓ {len(content):,} characters")
            except Exception as e:
                logger.error(f"    ✗ {e}")
        
        # PDF files
        for pdf_file in sorted(self.data_dir.glob('*.pdf')):
            try:
                logger.info(f"  {pdf_file.name}")
                pdf_reader = pypdf.PdfReader(pdf_file)
                pdf_text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text:
                        pdf_text += f" [Page {page_num + 1}] {text} "
                
                pdf_text = self.cleaner.clean_text(pdf_text)
                documents.append({
                    'content': pdf_text,
                    'source': pdf_file.name,
                    'type': 'pdf'
                })
                logger.info(f"    ✓ {len(pdf_reader.pages)} pages")
            except Exception as e:
                logger.error(f"    ✗ {e}")
        
        logger.info(f"✓ {len(documents)} documents loaded\n")
        return documents


class DocumentChunker:
    """Split documents into chunks"""
    
    def __init__(self, chunk_size: int = 400, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """Chunk documents"""
        logger.info(f"Chunking {len(documents)} documents")
        chunks = []
        chunk_id = 0
        
        for doc in documents:
            text = doc['content']
            logger.info(f"  {doc['source']}")
            
            # Split into chunks
            doc_chunks = []
            start = 0
            while start < len(text):
                end = min(start + self.chunk_size, len(text))
                chunk_text = text[start:end].strip()
                
                if len(chunk_text) > 30:
                    chunks.append({
                        'id': f"chunk_{chunk_id}",
                        'content': chunk_text,
                        'source': doc['source'],
                        'type': doc['type']
                    })
                    doc_chunks.append(chunk_text)
                    chunk_id += 1
                
                start = end - self.chunk_overlap
                if start >= len(text):
                    break
            
            logger.info(f"    → {len(doc_chunks)} chunks")
        
        logger.info(f"✓ {len(chunks)} total chunks\n")
        return chunks


class RAGSystem:
    """Complete RAG system"""
    
    def __init__(self, data_dir: str, vector_db_path: str = './vector_db'):
        self.data_dir = data_dir
        self.vector_db_path = vector_db_path
        
        logger.info("Initializing RAG System Components...\n")
        
        self.processor = DocumentProcessor(data_dir)
        self.chunker = DocumentChunker(chunk_size=400, chunk_overlap=50)
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.vector_store = LocalVectorStore(vector_db_path)
        
    def build(self):
        """Build complete RAG system"""
        logger.info("="*70)
        logger.info("TOURISM GUIDE CHATBOT - RAG SYSTEM BUILD")
        logger.info("="*70 + "\n")
        
        # Step 1: Load documents
        logger.info("[STEP 1] LOADING DOCUMENTS")
        logger.info("-" * 70)
        documents = self.processor.load_documents()
        
        # Step 2: Chunk documents
        logger.info("[STEP 2] CHUNKING DOCUMENTS")
        logger.info("-" * 70)
        chunks = self.chunker.chunk_documents(documents)
        
        # Step 3: Generate embeddings
        logger.info("[STEP 3] GENERATING EMBEDDINGS")
        logger.info("-" * 70)
        chunk_texts = [chunk['content'] for chunk in chunks]
        logger.info(f"Encoding {len(chunk_texts)} chunks...")
        embeddings = self.embedder.encode(chunk_texts, show_progress_bar=True)
        embeddings = np.array(embeddings)
        logger.info(f"✓ Embedding dimension: {embeddings.shape[1]}\n")
        
        # Step 4: Store in vector database
        logger.info("[STEP 4] STORING IN VECTOR DATABASE")
        logger.info("-" * 70)
        
        metadata = []
        for chunk in chunks:
            metadata.append({
                'id': chunk['id'],
                'content': chunk['content'],
                'source': chunk['source'],
                'type': chunk['type']
            })
        
        self.vector_store.save(embeddings, metadata)
        
        logger.info("="*70)
        logger.info("✓ RAG SYSTEM BUILD COMPLETE")
        logger.info("="*70)
        
        stats = {
            'total_documents': len(documents),
            'total_chunks': len(chunks),
            'embedding_dimension': embeddings.shape[1],
            'storage_path': str(self.vector_db_path)
        }
        
        logger.info("\nBuild Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
        return True
    
    def query(self, query_text: str, top_k: int = 3):
        """Query the system"""
        logger.info(f"\nQuery: {query_text}")
        
        # Encode query
        query_embedding = self.embedder.encode(query_text)
        query_embedding = np.array(query_embedding)
        
        # Search
        results = self.vector_store.search(query_embedding, top_k=top_k)
        
        logger.info(f"Found {len(results)} results:\n")
        
        return results


def main():
    backend_dir = Path(__file__).parent
    data_dir = backend_dir / 'data'
    vector_db_dir = backend_dir / 'vector_db'
    
    rag = RAGSystem(str(data_dir), str(vector_db_dir))
    
    try:
        # Build system
        rag.build()
        
        # Test queries
        logger.info("\n" + "="*70)
        logger.info("TESTING RAG SYSTEM")
        logger.info("="*70)
        
        test_queries = [
            "Best tourist attractions in Paris",
            "Egyptian temples and monuments",
            "Things to do in Rome",
            "Popular places in Tokyo",
            "New York landmarks"
        ]
        
        for query in test_queries:
            print(f"\n{'-'*70}")
            results = rag.query(query, top_k=2)
            
            for i, result in enumerate(results, 1):
                print(f"\n{i}. Similarity: {result['similarity']:.4f}")
                print(f"   Source: {result['metadata']['source']}")
                print(f"   Content: {result['metadata']['content'][:120]}...")
        
        print(f"\n{'='*70}")
        print("✓ Tests completed successfully")
        print("="*70)
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return False
    
    return True


if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)
