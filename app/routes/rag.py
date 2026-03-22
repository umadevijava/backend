"""RAG API Routes - FastAPI endpoints for RAG pipeline"""

import logging
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/rag", tags=["RAG"])


# Request/Response models
class RAGQueryRequest(BaseModel):
    """Request model for RAG query"""
    query: str
    top_k: int = 5
    evaluate: bool = False


class RAGQueryResponse(BaseModel):
    """Response model for RAG query"""
    status: str
    query: str
    response: str
    response_length: int
    meets_minimum_length: bool
    expanded_queries: Optional[list] = None
    retrieved_chunks_count: Optional[int] = None
    evaluation: Optional[Dict[str, Any]] = None


class RAGStatusResponse(BaseModel):
    """Response model for RAG status"""
    is_indexed: bool
    document_count: int
    chunk_count: int
    last_indexed: Optional[str] = None


class RAGInitResponse(BaseModel):
    """Response model for RAG initialization"""
    status: str
    document_count: int
    chunk_count: int
    last_indexed: Optional[str] = None


# Initialize orchestrator (lazy loading)
rag_orchestrator = None


def get_orchestrator():
    """Get RAG orchestrator instance (lazy load)"""
    global rag_orchestrator
    if rag_orchestrator is None:
        # Import orchestrator on first use to avoid startup issues
        try:
            from app.services.rag.orchestrator import get_rag_orchestrator
            rag_orchestrator = get_rag_orchestrator(data_folder="data")
        except ImportError as e:
            logger.error(f"Failed to load RAG orchestrator: {str(e)}")
            raise HTTPException(
                status_code=503,
                detail=f"RAG service unavailable: {str(e)}"
            )
    return rag_orchestrator


@router.on_event("startup")
async def startup_event():
    """Initialize RAG pipeline on startup"""
    logger.info("Initializing RAG pipeline on startup")
    try:
        # Lazy initialization - don't initialize on startup
        # This allows the backend to start even if RAG has issues
        logger.info("RAG pipeline will be initialized on first use")
    except Exception as e:
        logger.error(f"Error initializing RAG pipeline: {str(e)}")


@router.get("/status", response_model=RAGStatusResponse)
async def get_rag_status():
    """
    Get RAG pipeline status
    
    Returns:
        Current status of RAG pipeline (indexed, document count, etc.)
    """
    try:
        orchestrator = get_orchestrator()
        status = orchestrator.get_status()
        return status
    except Exception as e:
        logger.error(f"Error getting RAG status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/initialize", response_model=RAGInitResponse)
async def initialize_rag(force_reindex: bool = False):
    """
    Initialize RAG pipeline
    
    Args:
        force_reindex: Force reindexing even if already indexed
        
    Returns:
        Initialization status
    """
    try:
        orchestrator = get_orchestrator()
        result = await orchestrator.initialize(force_reindex=force_reindex)
        
        if result.get('status') == 'error':
            raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
        return result
    except Exception as e:
        logger.error(f"Error initializing RAG: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=RAGQueryResponse)
async def rag_chat(request: RAGQueryRequest):
    """
    Process RAG query
    
    Args:
        request: Query request with query text and options
        
    Returns:
        RAG response with generated text and context
    """
    try:
        if not request.query or len(request.query.strip()) == 0:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        orchestrator = get_orchestrator()
        
        # Check if indexed
        status = orchestrator.get_status()
        if not status['is_indexed']:
            raise HTTPException(
                status_code=400,
                detail="RAG pipeline not initialized. Call /api/v1/rag/initialize first."
            )
        
        # Process query
        result = await orchestrator.query(
            user_query=request.query,
            top_k=request.top_k,
            evaluate=request.evaluate
        )
        
        if result.get('status') == 'error':
            raise HTTPException(status_code=500, detail=result.get('error', 'Error processing query'))
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing RAG query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reindex", response_model=RAGInitResponse)
async def reindex_rag():
    """
    Force reindex of all documents
    
    Returns:
        Reindex status
    """
    try:
        orchestrator = get_orchestrator()
        result = await orchestrator.reindex()
        
        if result.get('status') == 'error':
            raise HTTPException(status_code=500, detail=result.get('error', 'Unknown error'))
        
        return result
    except Exception as e:
        logger.error(f"Error reindexing RAG: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/evaluate/{response_id}")
async def get_evaluation(response_id: str):
    """
    Get evaluation results for a response
    
    Args:
        response_id: ID of the response to evaluate
        
    Returns:
        Evaluation results
    """
    try:
        # TODO: Implement response history tracking and retrieval
        raise HTTPException(status_code=501, detail="Response evaluation history not yet implemented")
    except Exception as e:
        logger.error(f"Error getting evaluation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
