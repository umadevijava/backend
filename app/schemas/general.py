"""General Pydantic schemas used across the API"""

from pydantic import BaseModel
from typing import Optional, Any, Dict, List


class Message(BaseModel):
    """General message response"""
    message: str
    status: str = "success"


class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
    status_code: int = 400


class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None


class HealthStatus(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: Optional[str] = None
    services: Optional[Dict[str, str]] = None
