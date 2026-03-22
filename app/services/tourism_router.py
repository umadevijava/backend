"""Tourism data router - fetches relevant data based on detected intent

Routes queries to appropriate Supabase tables and APIs.
Returns formatted database results for the response formatter.
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

from app.services.intent_detector import IntentType, DetectedIntent
from app.services.supabase_service import get_supabase_service
import httpx

logger = logging.getLogger(__name__)


@dataclass
class TourismData:
    """Container for tourism data fetched based on intent"""
    intent: IntentType
    query: str
    entity: Optional[str]
    data: Dict[str, Any]
    sources: List[str]  # Which data sources were used (e.g., ["destinations", "hotels"])


class TourismRouter:
    """
    Routes queries to appropriate data sources based on intent.
    Fetches data from Supabase and external APIs.
    """

    def __init__(self):
        """Initialize tourism router"""
        self.supabase = get_supabase_service()

    async def route_and_fetch(
        self, detected_intent: DetectedIntent
    ) -> Optional[TourismData]:
        """
        Fetch data from appropriate source based on detected intent.
        
        Args:
            detected_intent: Result from intent detector
            
        Returns:
            TourismData with fetched information or None
        """
        try:
            logger.info(f"Routing query: {detected_intent.intent.value}")
            
            if detected_intent.intent == IntentType.DESTINATION:
                return await self._fetch_destination_info(detected_intent)
            
            elif detected_intent.intent == IntentType.HOTEL:
                return await self._fetch_hotel_info(detected_intent)
            
            elif detected_intent.intent == IntentType.RESTAURANT:
                return await self._fetch_restaurant_info(detected_intent)
            
            elif detected_intent.intent == IntentType.WEATHER:
                return await self._fetch_weather_info(detected_intent)
            
            elif detected_intent.intent == IntentType.ITINERARY:
                return await self._fetch_itinerary_info(detected_intent)
            
            elif detected_intent.intent == IntentType.TRANSPORT:
                return await self._fetch_transport_info(detected_intent)
            
            else:
                # General query - no specific data needed
                return None

        except Exception as e:
            logger.error(f"Error routing query: {str(e)}")
            return None

    async def _fetch_destination_info(
        self, intent: DetectedIntent
    ) -> Optional[TourismData]:
        """Fetch destination information from Supabase"""
        try:
            data = {"destination": None, "hotels": [], "attractions": []}
            sources = []
            
            # Search for destination by name or entity
            query = intent.entity or intent.raw_query
            
            # Try to find destination
            search_results = await self.supabase.search_destinations(
                query, search_type="name"
            )
            
            if search_results.destinations:
                destination = search_results.destinations[0]
                data["destination"] = {
                    "id": destination.id,
                    "name": destination.name,
                    "state": destination.state,
                    "description": destination.description,
                    "best_season": destination.best_season,
                    "entry_fee": destination.entry_fee,
                    "rating": destination.rating,
                }
                sources.append("destinations")
                
                # Also fetch hotels and attractions for this destination
                hotels = await self.supabase.get_hotels_by_destination(destination.id)
                if hotels:
                    data["hotels"] = [
                        {
                            "name": h.name,
                            "price_range": h.price_range,
                            "rating": h.rating,
                            "amenities": h.amenities,
                        }
                        for h in hotels[:3]  # Top 3 hotels
                    ]
                    sources.append("hotels")
                
                attractions = await self.supabase.get_attractions_by_destination(
                    destination.id
                )
                if attractions:
                    data["attractions"] = [
                        {
                            "name": a.name,
                            "type": a.type,
                            "timings": a.timings,
                            "entry_fee": a.entry_fee,
                        }
                        for a in attractions[:3]  # Top 3 attractions
                    ]
                    sources.append("attractions")
            
            if not sources:
                logger.warning(f"No destination data found for: {query}")
                return None
            
            return TourismData(
                intent=IntentType.DESTINATION,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching destination info: {str(e)}")
            return None

    async def _fetch_hotel_info(self, intent: DetectedIntent) -> Optional[TourismData]:
        """Fetch hotel information from Supabase"""
        try:
            data = {"hotels": [], "destination": None}
            sources = []
            
            # First, try to find destination if entity is a destination name
            query = intent.entity or intent.raw_query
            
            search_results = await self.supabase.search_destinations(
                query, search_type="name"
            )
            
            if search_results.destinations:
                destination = search_results.destinations[0]
                data["destination"] = destination.name
                
                # Fetch hotels for this destination
                hotels = await self.supabase.get_hotels_by_destination(destination.id)
                if hotels:
                    data["hotels"] = [
                        {
                            "name": h.name,
                            "destination": destination.name,
                            "price_range": h.price_range,
                            "rating": h.rating,
                            "amenities": h.amenities,
                        }
                        for h in hotels
                    ]
                    sources.append("hotels")
            
            if not sources:
                logger.warning(f"No hotel data found for: {query}")
                return None
            
            return TourismData(
                intent=IntentType.HOTEL,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching hotel info: {str(e)}")
            return None

    async def _fetch_restaurant_info(
        self, intent: DetectedIntent
    ) -> Optional[TourismData]:
        """Fetch restaurant information from Supabase"""
        try:
            data = {"restaurants": [], "destination": None}
            sources = []
            
            # Try to find destination
            query = intent.entity or intent.raw_query
            
            search_results = await self.supabase.search_destinations(
                query, search_type="name"
            )
            
            if search_results.destinations:
                destination = search_results.destinations[0]
                data["destination"] = destination.name
                
                # Fetch restaurants for this destination
                restaurants = await self.supabase.get_restaurants_by_destination(
                    destination.id
                )
                if restaurants:
                    data["restaurants"] = [
                        {
                            "name": r.name,
                            "destination": destination.name,
                            "cuisine_type": r.cuisine_type,
                            "price_range": r.price_range,
                            "rating": r.rating,
                        }
                        for r in restaurants
                    ]
                    sources.append("restaurants")
            
            if not sources:
                logger.warning(f"No restaurant data found for: {query}")
                return None
            
            return TourismData(
                intent=IntentType.RESTAURANT,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching restaurant info: {str(e)}")
            return None

    async def _fetch_weather_info(self, intent: DetectedIntent) -> Optional[TourismData]:
        """Fetch weather and seasonal information"""
        try:
            data = {"weather": {}, "best_season": None}
            sources = []
            
            # Try to find destination
            query = intent.entity or intent.raw_query
            
            search_results = await self.supabase.search_destinations(
                query, search_type="name"
            )
            
            if search_results.destinations:
                destination = search_results.destinations[0]
                data["best_season"] = destination.best_season
                sources.append("seasonal_info")
                
                # Try to fetch weather data from external API if configured
                weather_data = await self._fetch_external_weather(destination.name)
                if weather_data:
                    data["weather"] = weather_data
                    sources.append("weather_api")
            
            if not sources:
                logger.warning(f"No weather data found for: {query}")
                return None
            
            return TourismData(
                intent=IntentType.WEATHER,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching weather info: {str(e)}")
            return None

    async def _fetch_itinerary_info(self, intent: DetectedIntent) -> Optional[TourismData]:
        """Fetch data for itinerary planning"""
        try:
            data = {
                "destination": None,
                "attractions": [],
                "restaurants": [],
                "hotels": [],
            }
            sources = []
            
            # Try to find destination
            query = intent.entity or intent.raw_query
            
            search_results = await self.supabase.search_destinations(
                query, search_type="name"
            )
            
            if search_results.destinations:
                destination = search_results.destinations[0]
                data["destination"] = destination.name
                
                # Fetch attractions
                attractions = await self.supabase.get_attractions_by_destination(
                    destination.id
                )
                if attractions:
                    data["attractions"] = [
                        {"name": a.name, "type": a.type, "timings": a.timings}
                        for a in attractions
                    ]
                    sources.append("attractions")
                
                # Fetch restaurants
                restaurants = await self.supabase.get_restaurants_by_destination(
                    destination.id
                )
                if restaurants:
                    data["restaurants"] = [
                        {"name": r.name, "cuisine_type": r.cuisine_type}
                        for r in restaurants
                    ]
                    sources.append("restaurants")
                
                # Fetch hotels
                hotels = await self.supabase.get_hotels_by_destination(destination.id)
                if hotels:
                    data["hotels"] = [
                        {"name": h.name, "price_range": h.price_range} for h in hotels
                    ]
                    sources.append("hotels")
            
            if not sources:
                logger.warning(f"No itinerary data found for: {query}")
                return None
            
            return TourismData(
                intent=IntentType.ITINERARY,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching itinerary info: {str(e)}")
            return None

    async def _fetch_transport_info(self, intent: DetectedIntent) -> Optional[TourismData]:
        """Fetch transport and travel information"""
        try:
            data = {"destinations": [], "travel_info": ""}
            sources = []
            
            # Try to extract source and destination from query
            query = intent.raw_query.lower()
            
            # Simple extraction: look for "from X to Y" pattern
            destinations_found = [
                search_results.destinations[0]
                for search_results in [
                    await self.supabase.search_destinations(intent.entity or query)
                ]
                if search_results.destinations
            ]
            
            if destinations_found:
                data["destinations"] = [
                    {
                        "name": d.name,
                        "state": d.state,
                    }
                    for d in destinations_found
                ]
                sources.append("destinations")
            
            if not sources:
                # Still return something generic about transport
                data["travel_info"] = (
                    "General travel information about India's transport system"
                )
                sources.append("general_travel_info")
            
            return TourismData(
                intent=IntentType.TRANSPORT,
                query=intent.raw_query,
                entity=intent.entity,
                data=data,
                sources=sources,
            )

        except Exception as e:
            logger.error(f"Error fetching transport info: {str(e)}")
            return None

    async def _fetch_external_weather(self, location: str) -> Optional[Dict[str, Any]]:
        """Fetch weather data from external API"""
        try:
            from app.config import get_settings
            
            settings = get_settings()
            if not settings.openweather_api_key:
                logger.warning("OpenWeather API key not configured")
                return None
            
            # This is a placeholder - you would implement actual weather API call
            logger.info(f"Would fetch real weather for: {location}")
            return None

        except Exception as e:
            logger.error(f"Error fetching external weather: {str(e)}")
            return None


# Create singleton instance
_tourism_router: Optional[TourismRouter] = None


def get_tourism_router() -> TourismRouter:
    """Get or create the tourism router singleton"""
    global _tourism_router
    if _tourism_router is None:
        _tourism_router = TourismRouter()
    return _tourism_router
