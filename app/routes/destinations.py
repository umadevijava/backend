"""API routes for Supabase database operations"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
import logging

from app.services.supabase_service import get_supabase_service, SupabaseService
from app.models.supabase_models import (
    Destination,
    Hotel,
    Restaurant,
    Attraction,
    DestinationWithDetails,
    SearchResponse,
    ChatHistoryResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/destinations",
    tags=["Destinations & Tourism Data"],
    responses={
        404: {"description": "Resource not found"},
        500: {"description": "Internal server error"},
    },
)


# ============================================================
# Destination Endpoints
# ============================================================

@router.get("", response_model=List[Destination])
async def get_all_destinations(
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get all tourism destinations
    
    Returns:
        List of all destinations in the database
    """
    try:
        destinations = await supabase.get_all_destinations()
        return destinations
    except Exception as e:
        logger.error(f"Error fetching destinations: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch destinations: {str(e)}"
        )


@router.get("/search", response_model=SearchResponse)
async def search_destinations(
    query: str = Query(..., min_length=2, description="Search query"),
    search_type: str = Query(
        "all",
        description="Search type: 'name', 'state', or 'all'"
    ),
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Search destinations by name or state
    
    Args:
        query: Search string (minimum 2 characters)
        search_type: Type of search - "name", "state", or "all"
    
    Returns:
        SearchResponse with matching destinations
    """
    try:
        if len(query.strip()) < 2:
            raise HTTPException(
                status_code=400,
                detail="Search query must be at least 2 characters"
            )
        
        results = await supabase.search_destinations(query, search_type)
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching destinations: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/state/{state}", response_model=List[Destination])
async def get_destinations_by_state(
    state: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get all destinations in a specific state
    
    Args:
        state: State name (e.g., "Rajasthan", "Kerala")
    
    Returns:
        List of destinations in the specified state
    """
    try:
        destinations = await supabase.get_destinations_by_state(state)
        if not destinations:
            raise HTTPException(
                status_code=404,
                detail=f"No destinations found in {state}"
            )
        return destinations
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching destinations by state: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch destinations: {str(e)}"
        )


@router.get("/{destination_id}", response_model=Destination)
async def get_destination(
    destination_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get a specific destination by ID
    
    Args:
        destination_id: UUID of the destination
    
    Returns:
        Destination details
    """
    try:
        destination = await supabase.get_destination_by_id(destination_id)
        if not destination:
            raise HTTPException(
                status_code=404,
                detail=f"Destination {destination_id} not found"
            )
        return destination
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching destination: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch destination: {str(e)}"
        )


@router.get("/{destination_id}/details", response_model=DestinationWithDetails)
async def get_destination_with_details(
    destination_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get a destination with all its hotels, restaurants, and attractions
    
    Args:
        destination_id: UUID of the destination
    
    Returns:
        DestinationWithDetails with related entities
    """
    try:
        destination = await supabase.get_destination_with_details(destination_id)
        if not destination:
            raise HTTPException(
                status_code=404,
                detail=f"Destination {destination_id} not found"
            )
        return destination
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching destination details: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch destination details: {str(e)}"
        )


# ============================================================
# Hotel Endpoints
# ============================================================

@router.get("/{destination_id}/hotels", response_model=List[Hotel])
async def get_hotels_by_destination(
    destination_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get all hotels for a specific destination
    
    Args:
        destination_id: UUID of the destination
    
    Returns:
        List of hotels in the destination
    """
    try:
        hotels = await supabase.get_hotels_by_destination(destination_id)
        if not hotels:
            raise HTTPException(
                status_code=404,
                detail=f"No hotels found for destination {destination_id}"
            )
        return hotels
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching hotels: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch hotels: {str(e)}"
        )


@router.get("/hotels/{hotel_id}", response_model=Hotel)
async def get_hotel(
    hotel_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get a specific hotel by ID
    
    Args:
        hotel_id: UUID of the hotel
    
    Returns:
        Hotel details
    """
    try:
        hotel = await supabase.get_hotel_by_id(hotel_id)
        if not hotel:
            raise HTTPException(
                status_code=404,
                detail=f"Hotel {hotel_id} not found"
            )
        return hotel
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching hotel: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch hotel: {str(e)}"
        )


# ============================================================
# Restaurant Endpoints
# ============================================================

@router.get("/{destination_id}/restaurants", response_model=List[Restaurant])
async def get_restaurants_by_destination(
    destination_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get all restaurants for a specific destination
    
    Args:
        destination_id: UUID of the destination
    
    Returns:
        List of restaurants in the destination
    """
    try:
        restaurants = await supabase.get_restaurants_by_destination(destination_id)
        if not restaurants:
            raise HTTPException(
                status_code=404,
                detail=f"No restaurants found for destination {destination_id}"
            )
        return restaurants
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching restaurants: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch restaurants: {str(e)}"
        )


@router.get("/restaurants/{restaurant_id}", response_model=Restaurant)
async def get_restaurant(
    restaurant_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get a specific restaurant by ID
    
    Args:
        restaurant_id: UUID of the restaurant
    
    Returns:
        Restaurant details
    """
    try:
        restaurant = await supabase.get_restaurant_by_id(restaurant_id)
        if not restaurant:
            raise HTTPException(
                status_code=404,
                detail=f"Restaurant {restaurant_id} not found"
            )
        return restaurant
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching restaurant: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch restaurant: {str(e)}"
        )


# ============================================================
# Attraction Endpoints
# ============================================================

@router.get("/{destination_id}/attractions", response_model=List[Attraction])
async def get_attractions_by_destination(
    destination_id: str,
    supabase: SupabaseService = Depends(get_supabase_service),
):
    """
    Get all attractions for a specific destination
    
    Args:
        destination_id: UUID of the destination
    
    Returns:
        List of attractions in the destination
    """
    try:
        attractions = await supabase.get_attractions_by_destination(destination_id)
        if not attractions:
            raise HTTPException(
                status_code=404,
                detail=f"No attractions found for destination {destination_id}"
            )
        return attractions
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching attractions: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch attractions: {str(e)}"
        )
