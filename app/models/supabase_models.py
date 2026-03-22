"""Pydantic models for Supabase database tables"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class PriceRange(str, Enum):
    """Price range options"""
    BUDGET = "Budget"
    MID_RANGE = "Mid-range"
    EXPENSIVE = "Expensive"
    LUXURY = "Luxury"


class AttractionType(str, Enum):
    """Attraction type options"""
    HISTORICAL = "Historical"
    NATURAL = "Natural"
    ADVENTURE = "Adventure"
    CULTURAL = "Cultural"
    RELIGIOUS = "Religious"


# ============================================================
# Destination Models
# ============================================================

class DestinationBase(BaseModel):
    """Base destination model"""
    name: str
    state: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    best_season: Optional[str] = None
    entry_fee: Optional[float] = None
    rating: Optional[float] = Field(None, ge=0, le=5)


class DestinationCreate(DestinationBase):
    """Model for creating a destination"""
    pass


class Destination(DestinationBase):
    """Complete destination model with metadata"""
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================
# Hotel Models
# ============================================================

class HotelBase(BaseModel):
    """Base hotel model"""
    destination_id: str
    name: str
    price_range: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    amenities: Optional[List[str]] = None


class HotelCreate(HotelBase):
    """Model for creating a hotel"""
    pass


class Hotel(HotelBase):
    """Complete hotel model with metadata"""
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================
# Restaurant Models
# ============================================================

class RestaurantBase(BaseModel):
    """Base restaurant model"""
    destination_id: str
    name: str
    cuisine_type: Optional[str] = None
    price_range: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)


class RestaurantCreate(RestaurantBase):
    """Model for creating a restaurant"""
    pass


class Restaurant(RestaurantBase):
    """Complete restaurant model with metadata"""
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================
# Attraction Models
# ============================================================

class AttractionBase(BaseModel):
    """Base attraction model"""
    destination_id: str
    name: str
    type: Optional[str] = None
    timings: Optional[str] = None
    entry_fee: Optional[float] = None


class AttractionCreate(AttractionBase):
    """Model for creating an attraction"""
    pass


class Attraction(AttractionBase):
    """Complete attraction model with metadata"""
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================
# Chat History Models
# ============================================================

class ChatMessageBase(BaseModel):
    """Base chat message model"""
    user_id: str
    message: str
    response: str
    destination_id: Optional[str] = None


class ChatMessageCreate(ChatMessageBase):
    """Model for creating a chat message"""
    pass


class ChatMessage(ChatMessageBase):
    """Complete chat message model with metadata"""
    id: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================
# Enriched Response Models
# ============================================================

class DestinationWithDetails(Destination):
    """Destination with related hotels, restaurants, and attractions"""
    hotels: Optional[List[Hotel]] = None
    restaurants: Optional[List[Restaurant]] = None
    attractions: Optional[List[Attraction]] = None


class SearchResponse(BaseModel):
    """Search response model"""
    destinations: List[Destination]
    total: int
    query: str


class ChatHistoryResponse(BaseModel):
    """Chat history response model"""
    messages: List[ChatMessage]
    user_id: str
    total: int
