from pydantic import BaseModel
from typing import Optional

class ChatMessage(BaseModel):
    text: str

class ChatResponse(BaseModel):
    response: str
    status: str

class Destination(BaseModel):
    id: int
    name: str
    country: str
    description: str

class DestinationDetail(Destination):
    population: Optional[str] = None
    currency: Optional[str] = None
    language: Optional[str] = None
