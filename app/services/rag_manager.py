"""RAG Service Manager - Singleton for managing RAG instance"""

import logging
from typing import Optional
from pathlib import Path

from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)

# Global RAG service instance
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """
    Get or initialize the RAG service singleton.
    
    Returns:
        Initialized RAGService instance
    """
    global _rag_service
    
    if _rag_service is None:
        logger.info("🚀 Initializing RAG service...")
        _rag_service = RAGService()
        
        # Try to load PDF data if available
        # Check multiple possible locations for the PDF
        possible_paths = [
            "D:/tourist-places-in-andhra-pradesh_compress.pdf",  # Root of D: drive
            "D:\\tourist-places-in-andhra-pradesh_compress.pdf",  # Root of D: drive (Windows path)
            Path(__file__).parent.parent.parent.parent / "tourist-places-in-andhra-pradesh_compress.pdf",  # Root of project
            Path(__file__).parent.parent.parent / "tourist-places-in-andhra-pradesh_compress.pdf",  # Backend folder
        ]
        
        pdf_path = None
        for path_str in possible_paths:
            path_obj = Path(str(path_str))
            if path_obj.exists():
                pdf_path = str(path_obj)
                logger.info(f"📂 Found PDF at {pdf_path}")
                break
        
        if pdf_path:
            success = _rag_service.load_pdf_data(pdf_path)
            if success:
                stats = _rag_service.get_statistics()
                logger.info(f"✅ RAG service initialized with {stats['total_places']} places")
            else:
                logger.warning("⚠️ Failed to load PDF data")
        else:
            logger.warning(f"⚠️ PDF not found at any of the expected locations:")
            for path in possible_paths:
                logger.warning(f"   - {path}")
            logger.info("💡 RAG service ready but without PDF data. Add tourist-places-in-andhra-pradesh_compress.pdf")
    
    return _rag_service


def initialize_rag_service(pdf_path: str) -> bool:
    """
    Initialize RAG service with a specific PDF path.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Success status
    """
    global _rag_service
    
    if _rag_service is None:
        _rag_service = RAGService(pdf_path)
    else:
        _rag_service.load_pdf_data(pdf_path)
    
    return len(_rag_service.places_data) > 0


def reset_rag_service():
    """Reset the RAG service (for testing)"""
    global _rag_service
    _rag_service = None
