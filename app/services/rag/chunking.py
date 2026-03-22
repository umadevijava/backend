"""Chunking Module - Splits documents into chunks with overlap"""

import logging
from typing import List, Dict, Any
import re

logger = logging.getLogger(__name__)


class ChunkingStrategy:
    """Handles document chunking with overlap strategy"""
    
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        """
        Initialize chunking strategy
        
        Args:
            chunk_size: Size of each chunk in characters
            overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        logger.info(f"ChunkingStrategy initialized - size: {chunk_size}, overlap: {overlap}")
    
    def chunk_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Chunk all documents
        
        Args:
            documents: List of document dictionaries with content and metadata
            
        Returns:
            List of chunked documents
        """
        chunked_docs = []
        
        for doc in documents:
            chunks = self._chunk_text(doc['content'], doc['metadata'])
            chunked_docs.extend(chunks)
            logger.info(f"Chunked '{doc['metadata'].get('source', 'unknown')}' into {len(chunks)} chunks")
        
        logger.info(f"📊 Total chunks created: {len(chunked_docs)}")
        return chunked_docs
    
    def _chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            metadata: Document metadata
            
        Returns:
            List of chunk dictionaries
        """
        # Split by sentences first for better semantics
        sentences = self._split_into_sentences(text)
        
        chunks = []
        current_chunk = ""
        chunk_num = 0
        
        for sentence in sentences:
            # Add sentence to current chunk
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            
            if len(test_chunk) > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append({
                    'content': current_chunk.strip(),
                    'metadata': {
                        **metadata,
                        'chunk_id': chunk_num,
                        'chunk_start': len(current_chunk) > 0
                    }
                })
                chunk_num += 1
                
                # Start new chunk with overlap
                # Keep last portion of previous chunk for overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk = test_chunk
        
        # Add remaining chunk
        if current_chunk.strip():
            chunks.append({
                'content': current_chunk.strip(),
                'metadata': {
                    **metadata,
                    'chunk_id': chunk_num,
                    'is_last': True
                }
            })
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences
        
        Args:
            text: Text to split
            
        Returns:
            List of sentences
        """
        # Split by common sentence endings
        sentences = re.split(r'(?<=[.!?])+(?=[A-Z])', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _get_overlap_text(self, text: str) -> str:
        """
        Get last portion of text for overlap
        
        Args:
            text: Text to extract overlap from
            
        Returns:
            Overlap text
        """
        if len(text) <= self.overlap:
            return text
        
        # Find last complete sentence within overlap range
        start_pos = len(text) - self.overlap
        last_sentence_end = text.rfind('.', start_pos)
        
        if last_sentence_end == -1:
            return text[-self.overlap:]
        
        return text[last_sentence_end + 1:].strip()


# Global chunking instance
_chunking_strategy: ChunkingStrategy = None


def get_chunking_strategy(chunk_size: int = 500, overlap: int = 100) -> ChunkingStrategy:
    """Get or create chunking strategy instance"""
    global _chunking_strategy
    if _chunking_strategy is None:
        _chunking_strategy = ChunkingStrategy(chunk_size, overlap)
    return _chunking_strategy
