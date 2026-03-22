"""API routes for vector database operations"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import logging

from app.services.vector_database_service import VectorDatabaseService
from app.schemas.general import Message

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/vector-db", tags=["Vector Database"])

# Initialize vector database service (singleton)
_vector_db_service = None


def get_vector_db_service() -> VectorDatabaseService:
    """Get or initialize vector database service"""
    global _vector_db_service
    if _vector_db_service is None:
        _vector_db_service = VectorDatabaseService()
    return _vector_db_service


@router.post("/search")
async def search_documents(
    query: str = Query(..., min_length=1, max_length=500, description="Search query"),
    top_k: int = Query(5, ge=1, le=20, description="Number of results to return"),
    similarity_threshold: float = Query(0.3, ge=0.0, le=1.0, description="Minimum similarity score")
):
    """
    Search vector database for similar documents.
    
    Args:
        query: Search query text
        top_k: Number of results to return (default: 5, max: 20)
        similarity_threshold: Minimum similarity score (0.0-1.0)
    
    Returns:
        List of similar documents with similarity scores
    """
    try:
        vector_db = get_vector_db_service()
        results = vector_db.search_similar(query, top_k=top_k, similarity_threshold=similarity_threshold)
        
        return {
            "status": "success",
            "query": query,
            "results_count": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"❌ Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_database_statistics():
    """
    Get vector database statistics.
    
    Returns:
        Database statistics including document count and model status
    """
    try:
        vector_db = get_vector_db_service()
        stats = vector_db.get_statistics()
        
        return {
            "status": "success",
            "statistics": stats
        }
    except Exception as e:
        logger.error(f"❌ Statistics error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_database():
    """
    Clear all data from vector database.
    
    ⚠️ WARNING: This will permanently delete all indexed documents!
    
    Returns:
        Success message
    """
    try:
        vector_db = get_vector_db_service()
        success = vector_db.clear_database()
        
        if success:
            return {
                "status": "success",
                "message": "Vector database cleared successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to clear database")
    except Exception as e:
        logger.error(f"❌ Clear database error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Check vector database health status.
    
    Returns:
        Health status and configuration
    """
    try:
        vector_db = get_vector_db_service()
        stats = vector_db.get_statistics()
        
        is_healthy = (
            stats['documents_stored'] > 0 and 
            stats['embedding_model_available'] and
            stats['chromadb_available']
        )
        
        return {
            "status": "healthy" if is_healthy else "degraded",
            "details": {
                "has_data": stats['documents_stored'] > 0,
                "embedding_model_ready": stats['embedding_model_available'],
                "chromadb_ready": stats['chromadb_available'],
                "documents_indexed": stats['documents_stored']
            }
        }
    except Exception as e:
        logger.error(f"❌ Health check error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search/batch")
async def batch_search(queries: List[str] = Query(..., description="List of search queries")):
    """
    Perform multiple searches in a single request.
    
    Args:
        queries: List of search queries
    
    Returns:
        List of results for each query
    """
    try:
        if not queries or len(queries) > 20:
            raise HTTPException(status_code=400, detail="Provide 1-20 queries")
        
        vector_db = get_vector_db_service()
        all_results = {}
        
        for query in queries:
            results = vector_db.search_similar(query, top_k=5)
            all_results[query] = results
        
        return {
            "status": "success",
            "queries_count": len(queries),
            "results": all_results
        }
    except Exception as e:
        logger.error(f"❌ Batch search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
