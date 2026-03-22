"""
Minimal RAG System using only basic Python libraries
Uses TF-IDF for embeddings (built-in via sklearn)
"""

import json
import logging
import re
import numpy as np
from pathlib import Path
from typing import List, Dict
import pypdf
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean text"""
    @staticmethod
    def clean_text(text: str) -> str:
        text = ' '.join(text.split())
        text = re.sub(r'\s+', ' ', text)
        return text.strip()


class DocumentProcessor:
    """Load documents"""
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.cleaner = DataCleaner()
        
    def load_documents(self) -> List[Dict]:
        logger.info(f"Loading documents...")
        documents = []
        
        for txt_file in sorted(self.data_dir.glob('*.txt')):
            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = self.cleaner.clean_text(f.read())
                    documents.append({
                        'content': content,
                        'source': txt_file.name,
                        'type': 'text'
                    })
                    logger.info(f"  ✓ {txt_file.name}")
            except Exception as e:
                logger.error(f"  ✗ {txt_file.name}: {e}")
        
        for pdf_file in sorted(self.data_dir.glob('*.pdf')):
            try:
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
                logger.info(f"  ✓ {pdf_file.name} ({len(pdf_reader.pages)} pages)")
            except Exception as e:
                logger.error(f"  ✗ {pdf_file.name}: {e}")
        
        logger.info(f"✓ Loaded {len(documents)} documents\n")
        return documents


class DocumentChunker:
    """Chunk documents"""
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        logger.info(f"Chunking documents...")
        chunks = []
        chunk_id = 0
        
        for doc in documents:
            text = doc['content']
            start = 0
            doc_chunks = 0
            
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
                    chunk_id += 1
                    doc_chunks += 1
                
                start = end - self.overlap
                if start >= len(text):
                    break
            
            logger.info(f"  {doc['source']}: {doc_chunks} chunks")
        
        logger.info(f"✓ Created {len(chunks)} chunks\n")
        return chunks


class RAGSystem:
    """RAG System with TF-IDF embeddings"""
    
    def __init__(self, data_dir: str, vector_db_path: str = './vector_db'):
        self.data_dir = data_dir
        self.vector_db_path = Path(vector_db_path)
        self.vector_db_path.mkdir(parents=True, exist_ok=True)
        
        self.processor = DocumentProcessor(data_dir)
        self.chunker = DocumentChunker(chunk_size=500, overlap=50)
        self.vectorizer = None
        self.embeddings = None
        self.metadata = []
        
    def build(self):
        """Build RAG system"""
        logger.info("="*70)
        logger.info("TOURISM GUIDE CHATBOT - RAG SYSTEM")
        logger.info("="*70 + "\n")
        
        # Load
        logger.info("[STEP 1] LOADING DOCUMENTS")
        logger.info("-"*70)
        documents = self.processor.load_documents()
        
        # Chunk
        logger.info("[STEP 2] CHUNKING DOCUMENTS")
        logger.info("-"*70)
        chunks = self.chunker.chunk_documents(documents)
        
        # Vectorize
        logger.info("[STEP 3] CREATING TF-IDF EMBEDDINGS")
        logger.info("-"*70)
        chunk_texts = [chunk['content'] for chunk in chunks]
        
        self.vectorizer = TfidfVectorizer(
            max_df=0.9,
            min_df=1,
            max_features=1000,
            ngram_range=(1, 2)
        )
        
        logger.info(f"Vectorizing {len(chunk_texts)} chunks...")
        self.embeddings = self.vectorizer.fit_transform(chunk_texts)
        logger.info(f"✓ Embedding matrix shape: {self.embeddings.shape}\n")
        
        # Store metadata
        logger.info("[STEP 4] STORING METADATA")
        logger.info("-"*70)
        
        self.metadata = []
        for chunk in chunks:
            self.metadata.append({
                'id': chunk['id'],
                'content': chunk['content'],
                'source': chunk['source'],
                'type': chunk['type']
            })
        
        # Save
        self._save()
        
        logger.info("="*70)
        logger.info(f"✓ RAG SYSTEM BUILD COMPLETE")
        logger.info("="*70)
        logger.info(f"  Chunks: {len(chunks)}")
        logger.info(f"  Features: {self.embeddings.shape[1]}")
        logger.info(f"  Storage: {self.vector_db_path}\n")
        
        return True
    
    def _save(self):
        """Save system to disk"""
        import pickle
        
        # Save vectorizer and embeddings
        with open(self.vector_db_path / 'vectorizer.pkl', 'wb') as f:
            pickle.dump(self.vectorizer, f)
        
        # Save embeddings
        np.save(self.vector_db_path / 'embeddings.npy', self.embeddings.toarray())
        
        # Save metadata
        with open(self.vector_db_path / 'metadata.json', 'w') as f:
            json.dump(self.metadata, f, indent=2)
        
        logger.info("✓ Saved to disk")
    
    def query(self, query_text, top_k=3):
        """Query system"""
        query_vector = self.vectorizer.transform([query_text])
        similarities = cosine_similarity(query_vector, self.embeddings)[0]
        
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:
                results.append({
                    'similarity': float(similarities[idx]),
                    'metadata': self.metadata[idx]
                })
        
        return results


def main():
    backend_dir = Path(__file__).parent
    rag = RAGSystem(str(backend_dir / 'data'), str(backend_dir / 'vector_db'))
    
    # Build
    rag.build()
    
    # Test
    logger.info("TESTING RAG SYSTEM")
    logger.info("-"*70)
    
    test_queries = [
        "Paris tourist attractions",
        "Egyptian temples",
        "Rome landmarks",
        "Tokyo culture",
        "New York city"
    ]
    
    for query in test_queries:
        logger.info(f"\nQuery: {query}")
        results = rag.query(query, top_k=2)
        
        for i, result in enumerate(results, 1):
            sim = result['similarity']
            source = result['metadata']['source']
            content = result['metadata']['content'][:100]
            logger.info(f"  {i}. [{sim:.4f}] {source}: {content}...")
    
    logger.info("\n" + "="*70)
    logger.info("✓ Tests completed")
    logger.info("="*70)


if __name__ == '__main__':
    import sys
    try:
        main()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)
