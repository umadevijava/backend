from fastapi import APIRouter

router = APIRouter(tags=["health"])

@router.get("/")
async def health_check():
    """Health check endpoint - verify API is running"""
    return {
        "status": "success",
        "message": "Tourism Guide Chatbot API is running",
        "api_url": "http://localhost:8000",
        "docs_url": "http://localhost:8000/docs"
    }
