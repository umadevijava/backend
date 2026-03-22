"""RAG Pipeline Configuration"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class RAGConfig:
    """RAG Pipeline Configuration"""
    
    # Data folders
    DATA_FOLDER: str = os.getenv("RAG_DATA_FOLDER", "data")
    
    # Chunking configuration
    CHUNK_SIZE: int = int(os.getenv("RAG_CHUNK_SIZE", "500"))
    CHUNK_OVERLAP: int = int(os.getenv("RAG_CHUNK_OVERLAP", "100"))
    
    # Embedding configuration
    EMBEDDING_MODEL: str = os.getenv(
        "RAG_EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    EMBEDDING_DIMENSION: int = 384  # For all-MiniLM-L6-v2
    
    # Vector database configuration
    VECTOR_DB_PATH: str = os.getenv("RAG_VECTOR_DB_PATH", "data/vector_db")
    VECTOR_DB_BACKEND: str = os.getenv("RAG_VECTOR_DB_BACKEND", "chromadb")  # chromadb or in_memory
    
    # Retrieval configuration
    TOP_K_DEFAULT: int = int(os.getenv("RAG_TOP_K_DEFAULT", "5"))
    TOP_K_MAX: int = int(os.getenv("RAG_TOP_K_MAX", "20"))
    
    # LLM configuration
    LLM_MODEL: str = os.getenv("RAG_LLM_MODEL", "gemma-7b-it")
    LLM_TEMPERATURE: float = float(os.getenv("RAG_LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS: int = int(os.getenv("RAG_LLM_MAX_TOKENS", "2000"))
    LLM_TOP_P: float = float(os.getenv("RAG_LLM_TOP_P", "0.9"))
    
    # Response configuration
    MIN_RESPONSE_LENGTH: int = int(os.getenv("RAG_MIN_RESPONSE_LENGTH", "1000"))
    
    # Evaluation configuration
    ENABLE_EVALUATION: bool = os.getenv("RAG_ENABLE_EVALUATION", "false").lower() == "true"
    EVALUATION_MODEL: str = os.getenv("RAG_EVALUATION_MODEL", "gemma-7b-it")
    
    # Query expansion configuration
    ENABLE_QUERY_EXPANSION: bool = os.getenv("RAG_ENABLE_QUERY_EXPANSION", "true").lower() == "true"
    NUM_EXPANDED_QUERIES: int = int(os.getenv("RAG_NUM_EXPANDED_QUERIES", "5"))


def get_rag_config() -> RAGConfig:
    """Get RAG configuration"""
    return RAGConfig()
