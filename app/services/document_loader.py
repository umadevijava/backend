"""Document Loader - Load documents from various sources (PDF, TXT, etc.)"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import json

try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    pdfplumber = None

logger = logging.getLogger(__name__)


class DocumentLoader:
    """Load documents from various file formats"""
    
    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize document loader.
        
        Args:
            data_path: Path to data folder containing documents
        """
        self.data_path = Path(data_path) if data_path else Path(__file__).parent.parent.parent / "data"
        
        if not self.data_path.exists():
            logger.warning(f"⚠️ Data path does not exist: {self.data_path}")
    
    def load_txt_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Load a text file.
        
        Args:
            file_path: Path to text file
            
        Returns:
            Document dictionary with content and metadata
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            logger.info(f"✅ Loaded TXT: {file_path.name} ({len(content)} chars)")
            
            return {
                'name': file_path.stem,
                'path': str(file_path),
                'type': 'txt',
                'content': content,
                'size': len(content),
                'file_name': file_path.name
            }
        except Exception as e:
            logger.error(f"❌ Error loading TXT {file_path.name}: {str(e)}")
            return None
    
    def load_pdf_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Load a PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Document dictionary with content and metadata
        """
        if not PDF_AVAILABLE:
            logger.warning(f"⚠️ pdfplumber not available for PDF: {file_path.name}")
            return None
        
        try:
            content_parts = []
            total_chars = 0
            
            with pdfplumber.open(file_path) as pdf:
                num_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        content_parts.append(f"[Page {page_num + 1}]\n{text}")
                        total_chars += len(text)
            
            content = "\n\n".join(content_parts)
            
            logger.info(f"✅ Loaded PDF: {file_path.name} ({num_pages} pages, {total_chars} chars)")
            
            return {
                'name': file_path.stem,
                'path': str(file_path),
                'type': 'pdf',
                'content': content,
                'size': total_chars,
                'pages': num_pages,
                'file_name': file_path.name
            }
        except Exception as e:
            logger.error(f"❌ Error loading PDF {file_path.name}: {str(e)}")
            return None
    
    def load_json_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Load a JSON file containing documents.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Document dictionary with content and metadata
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert JSON to readable text
            content = json.dumps(data, indent=2)
            
            logger.info(f"✅ Loaded JSON: {file_path.name} ({len(content)} chars)")
            
            return {
                'name': file_path.stem,
                'path': str(file_path),
                'type': 'json',
                'content': content,
                'size': len(content),
                'file_name': file_path.name
            }
        except Exception as e:
            logger.error(f"❌ Error loading JSON {file_path.name}: {str(e)}")
            return None
    
    def load_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Load a file based on its extension.
        
        Args:
            file_path: Path to file
            
        Returns:
            Document dictionary or None if unable to load
        """
        suffix = file_path.suffix.lower()
        
        if suffix == '.txt':
            return self.load_txt_file(file_path)
        elif suffix == '.pdf':
            return self.load_pdf_file(file_path)
        elif suffix == '.json':
            return self.load_json_file(file_path)
        else:
            logger.warning(f"⚠️ Unsupported file type: {suffix}")
            return None
    
    def load_all_documents(self) -> List[Dict[str, Any]]:
        """
        Load all documents from the data folder.
        
        Returns:
            List of loaded documents
        """
        if not self.data_path.exists():
            logger.error(f"❌ Data path not found: {self.data_path}")
            return []
        
        documents = []
        
        # Supported file extensions
        supported_extensions = ['.txt', '.pdf', '.json']
        
        logger.info("=" * 70)
        logger.info(f"📂 Loading documents from: {self.data_path}")
        logger.info("=" * 70)
        
        # Find all supported files
        for file_path in sorted(self.data_path.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                # Skip vector_db and metadata files
                if file_path.name.startswith('.') or 'vector_db' in file_path.name:
                    continue
                
                doc = self.load_file(file_path)
                if doc:
                    documents.append(doc)
        
        logger.info("=" * 70)
        logger.info(f"✅ Total documents loaded: {len(documents)}")
        logger.info("=" * 70)
        
        return documents
    
    def get_document_stats(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get statistics about loaded documents.
        
        Args:
            documents: List of documents
            
        Returns:
            Statistics dictionary
        """
        total_docs = len(documents)
        total_chars = sum(doc.get('size', 0) for doc in documents)
        doc_types = {}
        
        for doc in documents:
            doc_type = doc.get('type', 'unknown')
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        
        return {
            'total_documents': total_docs,
            'total_characters': total_chars,
            'document_types': doc_types,
            'documents': [
                {
                    'name': doc.get('name'),
                    'type': doc.get('type'),
                    'size': doc.get('size'),
                    'file_name': doc.get('file_name')
                }
                for doc in documents
            ]
        }
