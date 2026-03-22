"""
Complete RAG Pipeline for Tourism Guide Chatbot
Includes: Document Loading, Cleaning, Chunking, Embedding, Vector Storage, and Retrieval
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Tuple
import re

# Document processing
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, PyPDFLoader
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
        """
        Clean text by removing extra whitespace, special characters, etc.
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special unicode characters but keep important punctuation
        text = re.sub(r'[^\w\s.,!?\-]', '', text)
        
        # Remove extra newlines
        text = text.replace('\n\n\n+', '\n\n')
        
        return text.strip()
    
    @staticmethod
    def remove_duplicates(texts: List[str]) -> List[str]:
        """Remove duplicate texts"""
        return list(dict.fromkeys(texts))


class DocumentProcessor:
    """Handle document loading and processing"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.documents = []
        self.cleaner = DataCleaner()
        
    def load_documents(self) -> List[Dict]:
        """
        Load documents from data folder (txt and pdf files)
        Returns list of documents with metadata
        """
        logger.info(f"Loading documents from {self.data_dir}")
        
        documents = []
        
        # Load text files
        for txt_file in self.data_dir.glob('*.txt'):
            try:
                logger.info(f"Loading text file: {txt_file.name}")
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    content = self.cleaner.clean_text(content)
                    
                    documents.append({
                        'content': content,
                        'source': txt_file.name,
                        'type': 'text'
                    })
                    logger.info(f"  ✓ Loaded {len(content)} characters from {txt_file.name}")
            except Exception as e:
                logger.error(f"Error loading {txt_file.name}: {e}")
        
        # Load PDF files
        for pdf_file in self.data_dir.glob('*.pdf'):
            try:
                logger.info(f"Loading PDF file: {pdf_file.name}")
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
                logger.info(f"  ✓ Loaded {len(pdf_reader.pages)} pages from {pdf_file.name}")
            except Exception as e:
                logger.error(f"Error loading {pdf_file.name}: {e}")
        
        logger.info(f"Total documents loaded: {len(documents)}")
        self.documents = documents
        return documents


class DocumentChunker:
    """Handle document chunking"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ".", " ", ""]
        )
        
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        Chunk documents into smaller pieces
        Returns list of chunks with metadata
        """
        logger.info(f"Chunking {len(documents)} documents")
        
        chunks = []
        chunk_id = 0
        
        for doc in documents:
            logger.info(f"Chunking {doc['source']}")
            
            split_texts = self.splitter.split_text(doc['content'])
            logger.info(f"  Created {len(split_texts)} chunks")
            
            for chunk_text in split_texts:
                if len(chunk_text.strip()) > 50:  # Only keep meaningful chunks
                    chunks.append({
                        'id': f"chunk_{chunk_id}",
                        'content': chunk_text,
                        'source': doc['source'],
                        'type': doc['type'],
                        'chunk_size': len(chunk_text)
                    })
                    chunk_id += 1
        
        logger.info(f"Total chunks created: {len(chunks)}")
        return chunks


class EmbeddingGenerator:
    """Handle embedding generation"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        logger.info("Embedding model loaded successfully")
        
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts
        """
        logger.info(f"Generating embeddings for {len(texts)} texts")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()


class VectorDatabase:
    """Handle vector database operations"""
    
    def __init__(self, db_path: str = './vector_db'):
        self.db_path = db_path
        
        # Create or connect to chromadb
        settings = Settings(
            chroma_db_impl="duckdb",
            persist_directory=db_path,
            anonymized_telemetry=False
        )
        
        logger.info(f"Initializing ChromaDB at {db_path}")
        self.client = chromadb.Client(settings)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="tourism_docs",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("Vector database initialized")
        
    def store_chunks(self, chunks: List[Dict], embeddings: List[List[float]]):
        """
        Store chunks and their embeddings in vector database
        """
        logger.info(f"Storing {len(chunks)} chunks in vector database")
        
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
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
        
        logger.info(f"✓ Successfully stored {len(chunks)} chunks")
        
        # Persist the database
        self.client.persist()
        logger.info("Database persisted to disk")
        
    def retrieve_similar_chunks(self, query: str, top_k: int = 5, 
                                embedding_generator: EmbeddingGenerator = None) -> List[Dict]:
        """
        Retrieve the most similar chunks for a given query
        """
        if embedding_generator is None:
            raise ValueError("Embedding generator required for query")
            
        # Generate query embedding
        query_embedding = embedding_generator.generate_embeddings([query])[0]
        
        # Search in vector database
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Format results
        retrieved_chunks = []
        if results['ids'] and len(results['ids']) > 0:
            for i, chunk_id in enumerate(results['ids'][0]):
                retrieved_chunks.append({
                    'id': chunk_id,
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None,
                    'similarity': 1 - results['distances'][0][i] if 'distances' in results else None
                })
        
        return retrieved_chunks


class RAGSystem:
    """Complete RAG System"""
    
    def __init__(self, data_dir: str, vector_db_path: str = './vector_db'):
        self.data_dir = data_dir
        self.vector_db_path = vector_db_path
        
        # Initialize components
        self.document_processor = DocumentProcessor(data_dir)
        self.chunker = DocumentChunker(chunk_size=1000, chunk_overlap=200)
        self.embedding_generator = EmbeddingGenerator()
        self.vector_db = VectorDatabase(vector_db_path)
        
    def build(self):
        """Build the complete RAG system"""
        logger.info("=" * 60)
        logger.info("Starting RAG System Build")
        logger.info("=" * 60)
        
        # Step 1: Load documents
        documents = self.document_processor.load_documents()
        
        # Step 2: Chunk documents
        chunks = self.chunker.chunk_documents(documents)
        
        # Step 3: Generate embeddings
        chunk_texts = [chunk['content'] for chunk in chunks]
        embeddings = self.embedding_generator.generate_embeddings(chunk_texts)
        
        # Step 4: Store in vector database
        self.vector_db.store_chunks(chunks, embeddings)
        
        logger.info("=" * 60)
        logger.info("RAG System Build Complete!")
        logger.info("=" * 60)
        
        return True
    
    def query(self, query_text: str, top_k: int = 5) -> List[Dict]:
        """
        Query the RAG system
        """
        logger.info(f"\nQuery: {query_text}")
        logger.info(f"Retrieving top {top_k} similar chunks...")
        
        results = self.vector_db.retrieve_similar_chunks(
            query_text, 
            top_k=top_k,
            embedding_generator=self.embedding_generator
        )
        
        return results


def main():
    """Main execution"""
    
    # Setup paths
    backend_dir = Path(__file__).parent
    data_dir = backend_dir / 'data'
    vector_db_dir = backend_dir / 'vector_db'
    
    # Initialize and build RAG system
    rag_system = RAGSystem(
        data_dir=str(data_dir),
        vector_db_path=str(vector_db_dir)
    )
    
    # Build the system
    rag_system.build()
    
    # Example queries
    print("\n" + "=" * 60)
    print("Testing RAG System with Sample Queries")
    print("=" * 60)
    
    test_queries = [
        "Tell me about the Eiffel Tower",
        "What is the history of Rome?",
        "Famous temples and shrines in Japan",
        "Tourist attractions in New York",
        "Places to visit in Egypt"
    ]
    
    for query in test_queries:
        print(f"\n{'=' * 60}")
        results = rag_system.query(query, top_k=3)
        
        print(f"\nQuery: {query}")
        print(f"Found {len(results)} relevant chunks:\n")
        
        for i, result in enumerate(results, 1):
            print(f"Result {i}:")
            print(f"  Source: {result['metadata']['source']}")
            print(f"  Similarity: {result['similarity']:.4f}")
            print(f"  Content: {result['content'][:200]}...")
            print()


if __name__ == '__main__':
    main()
