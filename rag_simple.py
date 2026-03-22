"""
Simplified RAG Pipeline for Tourism Guide Chatbot
Uses only basic dependencies: sentence-transformers, chromadb
No langchain dependency to avoid installation issues
"""

import os
import json
import logging
import re
from pathlib import Path
from typing import List, Dict, Tuple
import pypdf

# Embeddings
from sentence_transformers import SentenceTransformer

# Vector Database
import chromadb
from chromadb.config import Settings

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataCleaner:
    """Handle data cleaning operations"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean text by removing extra whitespace and special characters"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        return text.strip()


class DocumentProcessor:
    """Handle document loading and processing"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.cleaner = DataCleaner()
        
    def load_documents(self) -> List[Dict]:
        """Load documents from data folder"""
        logger.info(f"Loading documents from {self.data_dir}")
        documents = []
        
        # Load text files
        for txt_file in self.data_dir.glob('*.txt'):
            try:
                logger.info(f"  Loading: {txt_file.name}")
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    content = self.cleaner.clean_text(content)
                    documents.append({
                        'content': content,
                        'source': txt_file.name,
                        'type': 'text'
                    })
                    logger.info(f"    ✓ {len(content)} characters loaded")
            except Exception as e:
                logger.error(f"    ✗ Error: {e}")
        
        # Load PDF files
        for pdf_file in self.data_dir.glob('*.pdf'):
            try:
                logger.info(f"  Loading: {pdf_file.name}")
                pdf_reader = pypdf.PdfReader(pdf_file)
                pdf_text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text:
                        pdf_text += f"\n[Page {page_num + 1}]\n{text}"
                
                pdf_text = self.cleaner.clean_text(pdf_text)
                documents.append({
                    'content': pdf_text,
                    'source': pdf_file.name,
                    'type': 'pdf'
                })
                logger.info(f"    ✓ {len(pdf_reader.pages)} pages loaded")
            except Exception as e:
                logger.error(f"    ✗ Error: {e}")
        
        logger.info(f"✓ Total documents loaded: {len(documents)}")
        return documents


class DocumentChunker:
    """Handle document chunking"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
    def split_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into chunks with overlap"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk = text[start:end]
            
            if len(chunk.strip()) > 30:  # Only keep meaningful chunks
                chunks.append(chunk)
            
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """Chunk documents into smaller pieces"""
        logger.info(f"Chunking {len(documents)} documents")
        chunks = []
        chunk_id = 0
        
        for doc in documents:
            logger.info(f"  Chunking: {doc['source']}")
            split_texts = self.split_text(
                doc['content'], 
                self.chunk_size, 
                self.chunk_overlap
            )
            
            logger.info(f"    Created {len(split_texts)} chunks")
            
            for chunk_text in split_texts:
                chunks.append({
                    'id': f"chunk_{chunk_id}",
                    'content': chunk_text,
                    'source': doc['source'],
                    'type': doc['type'],
                    'chunk_size': len(chunk_text)
                })
                chunk_id += 1
        
        logger.info(f"✓ Total chunks created: {len(chunks)}")
        return chunks


class EmbeddingGenerator:
    """Handle embedding generation"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        logger.info("✓ Embedding model loaded")
        
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts"""
        logger.info(f"Generating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()


class VectorDatabase:
    """Handle vector database operations"""
    
    def __init__(self, db_path: str = './vector_db'):
        self.db_path = db_path
        
        logger.info(f"Initializing ChromaDB at {db_path}")
        
        settings = Settings(
            chroma_db_impl="duckdb",
            persist_directory=db_path,
            anonymized_telemetry=False
        )
        
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection(
            name="tourism_docs",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("✓ Vector database initialized")
        
    def store_chunks(self, chunks: List[Dict], embeddings: List[List[float]]):
        """Store chunks and embeddings in vector database"""
        logger.info(f"Storing {len(chunks)} chunks in vector database...")
        
        ids = [chunk['id'] for chunk in chunks]
        documents = [chunk['content'] for chunk in chunks]
        metadatas = [
            {
                'source': chunk['source'],
                'type': chunk['type'],
                'chunk_size': str(chunk['chunk_size'])
            }
            for chunk in chunks
        ]
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
        
        logger.info(f"✓ Stored {len(chunks)} chunks")
        
        # Persist
        self.client.persist()
        logger.info("✓ Database persisted")
        
    def retrieve_similar_chunks(self, query: str, top_k: int = 5, 
                                embedding_generator: EmbeddingGenerator = None) -> List[Dict]:
        """Retrieve similar chunks"""
        if embedding_generator is None:
            raise ValueError("Embedding generator required")
        
        query_embedding = embedding_generator.generate_embeddings([query])[0]
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        retrieved = []
        if results['ids'] and len(results['ids']) > 0:
            for i, chunk_id in enumerate(results['ids'][0]):
                retrieved.append({
                    'id': chunk_id,
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'similarity': 1 - results['distances'][0][i]
                })
        
        return retrieved


class RAGSystem:
    """Complete RAG System"""
    
    def __init__(self, data_dir: str, vector_db_path: str = './vector_db'):
        self.data_dir = data_dir
        self.vector_db_path = vector_db_path
        
        self.document_processor = DocumentProcessor(data_dir)
        self.chunker = DocumentChunker(chunk_size=500, chunk_overlap=100)
        self.embedding_generator = EmbeddingGenerator()
        self.vector_db = VectorDatabase(vector_db_path)
        
    def build(self):
        """Build the RAG system"""
        logger.info("=" * 70)
        logger.info("BUILDING RAG SYSTEM - Tourism Guide Chatbot")
        logger.info("=" * 70)
        
        # Step 1: Load documents
        logger.info("\n[STEP 1] Loading Documents...")
        documents = self.document_processor.load_documents()
        
        # Step 2: Chunk documents
        logger.info("\n[STEP 2] Chunking Documents...")
        chunks = self.chunker.chunk_documents(documents)
        
        # Step 3: Generate embeddings
        logger.info("\n[STEP 3] Generating Embeddings...")
        chunk_texts = [chunk['content'] for chunk in chunks]
        embeddings = self.embedding_generator.generate_embeddings(chunk_texts)
        
        # Step 4: Store in vector database
        logger.info("\n[STEP 4] Storing in Vector Database...")
        self.vector_db.store_chunks(chunks, embeddings)
        
        logger.info("\n" + "=" * 70)
        logger.info("✓ RAG SYSTEM BUILD COMPLETE!")
        logger.info("=" * 70)
        
        return True
    
    def query(self, query_text: str, top_k: int = 5) -> List[Dict]:
        """Query the RAG system"""
        logger.info(f"\nQuery: {query_text}")
        results = self.vector_db.retrieve_similar_chunks(
            query_text, 
            top_k=top_k,
            embedding_generator=self.embedding_generator
        )
        return results


def main():
    """Main execution"""
    
    backend_dir = Path(__file__).parent
    data_dir = backend_dir / 'data'
    vector_db_dir = backend_dir / 'vector_db'
    
    # Build RAG system
    rag_system = RAGSystem(
        data_dir=str(data_dir),
        vector_db_path=str(vector_db_dir)
    )
    
    try:
        rag_system.build()
        
        # Test queries
        print("\n" + "=" * 70)
        print("TESTING RAG SYSTEM")
        print("=" * 70)
        
        test_queries = [
            "Tell me about Paris attractions",
            "What are famous temples in Egypt",
            "Tourist places in Rome",
            "Best places to visit in Tokyo",
            "Famous landmarks in New York"
        ]
        
        for query in test_queries:
            print(f"\n{'=' * 70}")
            results = rag_system.query(query, top_k=2)
            
            print(f"\nQuery: {query}")
            print(f"Results: {len(results)} chunks found\n")
            
            for i, result in enumerate(results, 1):
                print(f"Result {i} (Similarity: {result['similarity']:.4f}):")
                print(f"  Source: {result['metadata']['source']}")
                print(f"  Content: {result['content'][:150]}...")
                print()
            
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return False
    
    return True


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
