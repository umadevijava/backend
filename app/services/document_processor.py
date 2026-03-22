"""Document Processor for cleaning, chunking, and embedding documents"""

import logging
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)


class DocumentCleaner:
    """Cleans and normalizes document text"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean document text by removing noise and normalizing whitespace.
        
        Args:
            text: Raw document text
            
        Returns:
            Cleaned text
        """
        # Remove multiple spaces but preserve newlines
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Remove multiple spaces within the line
            line = re.sub(r' +', ' ', line.strip())
            if line:  # Only keep non-empty lines
                cleaned_lines.append(line)
        
        # Rejoin with newlines
        text = '\n'.join(cleaned_lines)
        
        # Remove special characters but keep meaningful punctuation
        text = re.sub(r'[\x00-\x1F\x7F-\x9F]', '', text)
        
        return text
    
    @staticmethod
    def remove_duplicates(texts: List[str]) -> List[str]:
        """
        Remove duplicate texts from a list.
        
        Args:
            texts: List of text strings
            
        Returns:
            List with duplicates removed
        """
        seen = set()
        unique_texts = []
        
        for text in texts:
            # Use hash of normalized text to detect duplicates
            normalized = text.lower().strip()
            text_hash = hashlib.md5(normalized.encode()).hexdigest()
            
            if text_hash not in seen:
                seen.add(text_hash)
                unique_texts.append(text)
        
        logger.info(f"Removed {len(texts) - len(unique_texts)} duplicate chunks")
        return unique_texts


class DocumentChunker:
    """Splits documents into smaller chunks for processing"""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 100):
        """
        Initialize document chunker.
        
        Args:
            chunk_size: Number of characters per chunk
            overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_by_size(self, text: str) -> List[str]:
        """
        Split text into chunks by character size with overlap.
        
        Args:
            text: Document text to chunk
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk = text[start:end]
            
            # Avoid cutting in the middle of words
            if end < len(text):
                last_space = chunk.rfind(' ')
                if last_space > 0:
                    end = start + last_space
                    chunk = text[start:end]
            
            if chunk.strip():  # Only keep non-empty chunks
                chunks.append(chunk.strip())
            
            # Move to next chunk with overlap
            start = end - self.overlap
        
        return chunks
    
    def chunk_by_sentence(self, text: str) -> List[str]:
        """
        Split text into chunks by sentences.
        
        Args:
            text: Document text to chunk
            
        Returns:
            List of text chunks
        """
        # Split by sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_length = len(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                if chunk_text.strip():
                    chunks.append(chunk_text.strip())
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length + 1  # +1 for space
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            if chunk_text.strip():
                chunks.append(chunk_text.strip())
        
        return chunks
    
    def chunk_by_section(self, text: str) -> List[Dict[str, str]]:
        """
        Split text into chunks by sections (headers).
        
        Args:
            text: Document text to chunk
            
        Returns:
            List of section chunks with metadata
        """
        chunks = []
        current_section = "General"  # Start with General section
        current_content = []
        
        lines = text.split('\n')
        
        for line in lines:
            line_stripped = line.strip()
            
            # Detect headers (lines starting with #, or all caps)
            is_header = (line_stripped.startswith('#') or 
                        (line_stripped and line_stripped.isupper() and len(line_stripped) > 5))
            
            if is_header and line_stripped:
                # Save previous section if it has content
                if current_content:
                    content_text = ' '.join(current_content).strip()
                    if content_text:
                        chunks.append({
                            'section': current_section,
                            'content': content_text
                        })
                
                # Start new section
                current_section = line_stripped.lstrip('#').strip()
                current_content = []
            elif line_stripped:  # Non-empty, non-header line
                current_content.append(line_stripped)
        
        # Save last section
        if current_content:
            content_text = ' '.join(current_content).strip()
            if content_text:
                chunks.append({
                    'section': current_section,
                    'content': content_text
                })
        
        return chunks


class DocumentProcessor:
    """Main document processor combining cleaning and chunking"""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 100):
        """
        Initialize document processor.
        
        Args:
            chunk_size: Target chunk size in characters
            overlap: Overlap between chunks
        """
        self.cleaner = DocumentCleaner()
        self.chunker = DocumentChunker(chunk_size, overlap)
    
    def process_document(self, text: str, doc_name: str = "document") -> List[Dict[str, Any]]:
        """
        Process a document: clean, chunk, and create metadata.
        
        Args:
            text: Document text
            doc_name: Name/identifier for the document
            
        Returns:
            List of processed chunks with metadata
        """
        # Step 1: Chunk FIRST (before cleaning to preserve structure)
        logger.info(f"✂️  Chunking document by sections: {doc_name}")
        section_chunks = self.chunker.chunk_by_section(text)
        
        # Step 2: Clean
        logger.info(f"🧹 Cleaning document: {doc_name}")
        
        # Step 3: Create final chunks
        logger.info(f"📦 Creating fixed-size chunks: {doc_name}")
        processed_chunks = []
        
        for idx, section_chunk in enumerate(section_chunks):
            section = section_chunk.get('section', 'General')
            content = section_chunk.get('content', '')
            
            # Clean the content
            cleaned_content = self.cleaner.clean_text(content)
            
            # If section is too large, split further
            if len(cleaned_content) > self.chunker.chunk_size:
                sub_chunks = self.chunker.chunk_by_size(cleaned_content)
            else:
                sub_chunks = [cleaned_content]
            
            for sub_idx, sub_chunk in enumerate(sub_chunks):
                if sub_chunk.strip():
                    processed_chunks.append({
                        'document': doc_name,
                        'section': section,
                        'content': sub_chunk,
                        'chunk_id': f"{doc_name}_chunk_{idx}_{sub_idx}",
                        'length': len(sub_chunk)
                    })
        
        logger.info(f"✅ Processed {doc_name}: {len(processed_chunks)} chunks created")
        return processed_chunks
    
    def process_documents(self, documents: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Process multiple documents.
        
        Args:
            documents: Dictionary of {doc_name: document_text}
            
        Returns:
            List of all processed chunks
        """
        all_chunks = []
        
        for doc_name, doc_text in documents.items():
            chunks = self.process_document(doc_text, doc_name)
            all_chunks.extend(chunks)
        
        # Remove duplicates
        unique_chunks = []
        seen_content = set()
        
        for chunk in all_chunks:
            content_hash = hashlib.md5(chunk['content'].lower().encode()).hexdigest()
            if content_hash not in seen_content:
                seen_content.add(content_hash)
                unique_chunks.append(chunk)
        
        logger.info(f"📊 Total chunks after deduplication: {len(unique_chunks)}")
        return unique_chunks
    
    def load_documents_from_folder(self, folder_path: str) -> Dict[str, str]:
        """
        Load all text and PDF documents from a folder.
        
        Args:
            folder_path: Path to document folder
            
        Returns:
            Dictionary of {document_name: document_text}
        """
        documents = {}
        folder = Path(folder_path)
        
        # Load text files
        for txt_file in folder.glob('*.txt'):
            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    doc_name = txt_file.stem
                    documents[doc_name] = content
                    logger.info(f"✅ Loaded {doc_name}.txt ({len(content)} chars)")
            except Exception as e:
                logger.error(f"❌ Error loading {txt_file}: {str(e)}")
        
        return documents
