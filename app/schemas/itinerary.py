"""
Pydantic models for itinerary generation and response
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class TravelStyle(str, Enum):
    """Travel style categories"""
    BUDGET = "budget"
    STANDARD = "standard"
    LUXURY = "luxury"
    ADVENTURE = "adventure"
    ROMANCE = "romance"
    FAMILY = "family"


class Activity(BaseModel):
    """Represents a single activity in the itinerary"""
    title: str = Field(..., description="Activity title/name")
    time_slot: str = Field(..., description="Time slot: morning, afternoon, evening")
    duration: str = Field(..., description="Duration (e.g., '2 hours', '1.5 hours')")
    description: str = Field(..., description="Detailed activity description")
    category: str = Field(..., description="Category: attraction, restaurant, hotel, travel, leisure")
    location: Optional[str] = Field(None, description="Location/place name")
    cost_estimate: Optional[str] = Field(None, description="Estimated cost (e.g., '₹500-1000')")
    notes: Optional[str] = Field(None, description="Additional tips or notes")

    class Config:
        example = {
            "title": "Taj Mahal Visit",
            "time_slot": "morning",
            "duration": "3 hours",
            "description": "Visit the iconic Taj Mahal with a knowledgeable guide",
            "category": "attraction",
            "location": "Agra",
            "cost_estimate": "₹500",
            "notes": "Go early to avoid crowds. Sunrise visit recommended."
        }


class DayPlan(BaseModel):
    """Represents a day's itinerary"""
    day: int = Field(..., description="Day number (1-indexed)")
    title: str = Field(..., description="Day title/theme")
    morning: Optional[Activity] = Field(None, description="Morning activity")
    afternoon: Optional[Activity] = Field(None, description="Afternoon activity")
    evening: Optional[Activity] = Field(None, description="Evening activity")
    meals: Optional[List[str]] = Field(None, description="Meal recommendations")
    accommodation: Optional[str] = Field(None, description="Hotel/accommodation recommendation")
    transportation: Optional[str] = Field(None, description="Local transportation tips")
    total_cost_estimate: Optional[str] = Field(None, description="Total daily cost estimate")
    daily_notes: Optional[str] = Field(None, description="Tips, warnings, or special notes")

    class Config:
        example = {
            "day": 1,
            "title": "Arrival & City Exploration",
            "morning": {
                "title": "Arrival at Hotel",
                "time_slot": "morning",
                "duration": "2 hours",
                "description": "Check into hotel and freshen up",
                "category": "hotel",
                "notes": "Hotel staff will provide local area guidance"
            },
            "afternoon": {
                "title": "Taj Mahal Visit",
                "time_slot": "afternoon",
                "duration": "4 hours",
                "description": "Visit the iconic Taj Mahal",
                "category": "attraction",
                "cost_estimate": "₹500"
            },
            "evening": {
                "title": "Dinner & Local Walk",
                "time_slot": "evening",
                "duration": "2 hours",
                "description": "Enjoy local cuisne and evening stroll",
                "category": "restaurant"
            },
            "meals": ["Breakfast at hotel", "Lunch near Taj Mahal", "Dinner at local restaurant"],
            "accommodation": "Premium hotel near Taj Mahal",
            "total_cost_estimate": "₹3000-4000"
        }


class ItineraryRequest(BaseModel):
    """Request model for itinerary generation"""
    destination: str = Field(..., description="Destination city/place", min_length=2, max_length=100)
    days: int = Field(..., description="Number of days for the itinerary", ge=1, le=30)
    travel_style: TravelStyle = Field(default=TravelStyle.STANDARD, description="Travel style preference")
    budget_per_day: Optional[str] = Field(None, description="Budget per day (e.g., '₹5000-10000')")
    interests: Optional[List[str]] = Field(None, description="List of interests (e.g., ['history', 'nature', 'food'])")
    group_type: Optional[str] = Field(None, description="Group type: solo, couple, family, group")

    class Config:
        example = {
            "destination": "Jaipur",
            "days": 3,
            "travel_style": "standard",
            "budget_per_day": "₹5000-10000",
            "interests": ["history", "culture", "food"],
            "group_type": "family"
        }


class ItineraryResponse(BaseModel):
    """Response model for complete itinerary"""
    status: str = Field(..., description="Response status: success/error")
    destination: str = Field(..., description="Destination requested")
    days: int = Field(..., description="Number of days in itinerary")
    travel_style: TravelStyle = Field(..., description="Travel style used")
    itinerary: List[DayPlan] = Field(..., description="List of day plans")
    summary: Optional[str] = Field(None, description="Overall itinerary summary")
    total_estimated_cost: Optional[str] = Field(None, description="Total estimated cost")
    packing_tips: Optional[List[str]] = Field(None, description="What to pack")
    best_time_to_visit: Optional[str] = Field(None, description="Best time to visit destination")
    important_notes: Optional[List[str]] = Field(None, description="Important tips and warnings")

    class Config:
        example = {
            "status": "success",
            "destination": "Jaipur",
            "days": 3,
            "travel_style": "standard",
            "summary": "A perfect blend of history, culture, and modern Jaipur experience",
            "total_estimated_cost": "₹8000-12000",
            "itinerary": [],
            "packing_tips": ["Light summer clothes", "Sunscreen", "Comfortable walking shoes"],
            "best_time_to_visit": "October to March",
            "important_notes": ["Book hotels in advance", "Hire local guide for better experience"]
        }


class ItineraryError(BaseModel):
    """Error response model"""
    status: str = Field(default="error", description="Status indicator")
    message: str = Field(..., description="Error message")
    destination: Optional[str] = Field(None, description="Destination requested")
    code: Optional[str] = Field(None, description="Error code")

    class Config:
        example = {
            "status": "error",
            "message": "Could not generate itinerary for requested destination",
            "destination": "Unknown Place",
            "code": "DESTINATION_NOT_FOUND"
        }


class TravelStyleInfo(BaseModel):
    """Information about a travel style"""
    style: TravelStyle = Field(..., description="Travel style")
    description: str = Field(..., description="Description of the travel style")
    average_daily_cost: str = Field(..., description="Average daily cost range")
    characteristics: List[str] = Field(..., description="Key characteristics")

    class Config:
        example = {
            "style": "budget",
            "description": "Budget-conscious travel focusing on value and local experiences",
            "average_daily_cost": "₹2000-4000",
            "characteristics": [
                "Local transportation (buses, trains)",
                "Budget hotels and guesthouses",
                "Street food and local eateries",
                "Free/low-cost attractions",
                "Group tours and activities"
            ]
        }
