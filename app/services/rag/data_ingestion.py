"""Data Ingestion Module - Reads and processes files from data folder"""

import os
import logging
from typing import List, Dict, Any
from pathlib import Path

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

logger = logging.getLogger(__name__)


class DataIngestion:
    """Handles ingestion of various document formats"""
    
    def __init__(self, data_path: str = "data"):
        """
        Initialize data ingestion
        
        Args:
            data_path: Path to data folder
        """
        self.data_path = Path(data_path)
        self.supported_formats = ['.txt', '.pdf', '.md']
        logger.info(f"DataIngestion initialized with path: {self.data_path}")
    
    def ingest_all_documents(self) -> List[Dict[str, Any]]:
        """
        Ingest all documents from data folder
        
        Returns:
            List of document dictionaries with content and metadata
        """
        if not self.data_path.exists():
            logger.warning(f"Data path does not exist: {self.data_path}")
            return []
        
        documents = []
        
        for file_path in self.data_path.iterdir():
            if file_path.suffix.lower() not in self.supported_formats:
                continue
            
            logger.info(f"Ingesting file: {file_path.name}")
            
            try:
                if file_path.suffix.lower() == '.pdf':
                    docs = self._ingest_pdf(file_path)
                elif file_path.suffix.lower() in ['.txt', '.md']:
                    docs = self._ingest_text(file_path)
                else:
                    continue
                
                documents.extend(docs)
                logger.info(f"✅ Successfully ingested {file_path.name} - {len(docs)} documents")
            
            except Exception as e:
                logger.error(f"❌ Error ingesting {file_path.name}: {str(e)}")
                continue
        
        logger.info(f"📊 Total documents ingested: {len(documents)}")
        return documents
    
    def _ingest_pdf(self, file_path: Path) -> List[Dict[str, Any]]:
        """Ingest PDF file"""
        documents = []
        
        try:
            if pdfplumber:
                with pdfplumber.open(file_path) as pdf:
                    for page_num, page in enumerate(pdf.pages, 1):
                        text = page.extract_text()
                        if text.strip():
                            documents.append({
                                'content': text,
                                'metadata': {
                                    'source': file_path.name,
                                    'page': page_num,
                                    'type': 'pdf'
                                }
                            })
            else:
                logger.warning("pdfplumber not installed, skipping PDF processing")
        
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
        
        return documents
    
    def _ingest_text(self, file_path: Path) -> List[Dict[str, Any]]:
        """Ingest text or markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path.name,
                    'type': file_path.suffix.lower().strip('.')
                }
            }]
        
        except Exception as e:
            logger.error(f"Error reading text file: {str(e)}")
            return []
    
    def ingest_single_document(self, file_path: str) -> List[Dict[str, Any]]:
        """Ingest a single document"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return []
        
        if file_path.suffix.lower() == '.pdf':
            return self._ingest_pdf(file_path)
        elif file_path.suffix.lower() in ['.txt', '.md']:
            return self._ingest_text(file_path)
        else:
            logger.error(f"Unsupported file format: {file_path.suffix}")
            return []


# Global ingestion instance
_data_ingestion: DataIngestion = None


def get_data_ingestion(data_path: str = "data") -> DataIngestion:
    """Get or create data ingestion instance"""
    global _data_ingestion
    if _data_ingestion is None:
        _data_ingestion = DataIngestion(data_path)
    return _data_ingestion
