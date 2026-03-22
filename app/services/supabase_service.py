"""Supabase service for managing database operations"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

# Make supabase imports optional
try:
    from supabase import create_client, Client
    from postgrest.exceptions import APIError
except ImportError:
    create_client = None
    Client = None
    APIError = Exception

from app.config import get_settings
from app.models.supabase_models import (
    Destination,
    Hotel,
    Restaurant,
    Attraction,
    ChatMessage,
    DestinationWithDetails,
    SearchResponse,
    ChatHistoryResponse,
)

logger = logging.getLogger(__name__)


class SupabaseService:
    """Service for managing Supabase database operations"""

    def __init__(self):
        """Initialize Supabase client"""
        settings = get_settings()
        
        if not settings.supabase_url or not settings.supabase_key:
            logger.warning(
                "Supabase credentials not configured. "
                "Set SUPABASE_URL and SUPABASE_KEY in .env file"
            )
            self.client: Optional[Client] = None
        elif create_client is None:
            logger.warning(
                "Supabase package not installed. "
                "Running in demo mode without database features."
            )
            self.client = None
        else:
            try:
                self.client = create_client(
                    settings.supabase_url,
                    settings.supabase_key
                )
                logger.info("✅ Supabase client initialized successfully")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Supabase client: {str(e)}")
                self.client = None

    def _check_client(self) -> bool:
        """Check if Supabase client is initialized"""
        if not self.client:
            logger.error("Supabase client not initialized")
            return False
        return True

    # ============================================================
    # Destination Operations
    # ============================================================

    async def get_all_destinations(self) -> List[Destination]:
        """Fetch all destinations from the database"""
        try:
            if not self._check_client():
                return []

            response = self.client.table("destinations").select("*").execute()
            
            if response.data:
                destinations = [
                    Destination(**item) for item in response.data
                ]
                logger.info(f"✅ Retrieved {len(destinations)} destinations")
                return destinations
            
            logger.info("No destinations found")
            return []

        except APIError as e:
            logger.error(f"❌ API Error fetching destinations: {str(e)}")
            raise Exception(f"Failed to fetch destinations: {str(e)}")
        except Exception as e:
            logger.error(f"❌ Error fetching destinations: {str(e)}")
            raise Exception(f"Failed to fetch destinations: {str(e)}")

    async def get_destination_by_id(self, destination_id: str) -> Optional[Destination]:
        """Get a single destination by ID"""
        try:
            if not self._check_client():
                return None

            response = (
                self.client.table("destinations")
                .select("*")
                .eq("id", destination_id)
                .single()
                .execute()
            )

            if response.data:
                destination = Destination(**response.data)
                logger.info(f"✅ Retrieved destination: {destination.name}")
                return destination

            logger.warning(f"Destination not found: {destination_id}")
            return None

        except APIError as e:
            logger.error(f"❌ API Error fetching destination: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching destination: {str(e)}")
            return None

    async def search_destinations(
        self, query: str, search_type: str = "all"
    ) -> SearchResponse:
        """
        Search destinations by name or state
        
        Args:
            query: Search string
            search_type: "name", "state", or "all" (default)
        
        Returns:
            SearchResponse with matching destinations
        """
        try:
            if not self._check_client():
                return SearchResponse(destinations=[], total=0, query=query)

            if not query or len(query.strip()) < 2:
                return SearchResponse(destinations=[], total=0, query=query)

            query_upper = query.upper()
            
            # Build the filter based on search type
            if search_type == "name":
                response = (
                    self.client.table("destinations")
                    .select("*")
                    .ilike("name", f"%{query}%")
                    .execute()
                )
            elif search_type == "state":
                response = (
                    self.client.table("destinations")
                    .select("*")
                    .ilike("state", f"%{query}%")
                    .execute()
                )
            else:  # search all fields
                response = (
                    self.client.table("destinations")
                    .select("*")
                    .or_(f"name.ilike.%{query}%,state.ilike.%{query}%")
                    .execute()
                )

            if response.data:
                destinations = [
                    Destination(**item) for item in response.data
                ]
                logger.info(f"✅ Search found {len(destinations)} results for: {query}")
                return SearchResponse(
                    destinations=destinations,
                    total=len(destinations),
                    query=query
                )

            logger.info(f"No destinations found for query: {query}")
            return SearchResponse(destinations=[], total=0, query=query)

        except APIError as e:
            logger.error(f"❌ API Error searching destinations: {str(e)}")
            return SearchResponse(destinations=[], total=0, query=query)
        except Exception as e:
            logger.error(f"❌ Error searching destinations: {str(e)}")
            return SearchResponse(destinations=[], total=0, query=query)

    async def get_destinations_by_state(self, state: str) -> List[Destination]:
        """Get all destinations in a specific state"""
        try:
            if not self._check_client():
                return []

            response = (
                self.client.table("destinations")
                .select("*")
                .ilike("state", f"%{state}%")
                .execute()
            )

            if response.data:
                destinations = [
                    Destination(**item) for item in response.data
                ]
                logger.info(f"✅ Retrieved {len(destinations)} destinations from {state}")
                return destinations

            return []

        except APIError as e:
            logger.error(f"❌ API Error fetching destinations by state: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"❌ Error fetching destinations by state: {str(e)}")
            return []

    # ============================================================
    # Hotel Operations
    # ============================================================

    async def get_hotels_by_destination(self, destination_id: str) -> List[Hotel]:
        """Get all hotels for a specific destination"""
        try:
            if not self._check_client():
                return []

            response = (
                self.client.table("hotels")
                .select("*")
                .eq("destination_id", destination_id)
                .execute()
            )

            if response.data:
                hotels = [Hotel(**item) for item in response.data]
                logger.info(f"✅ Retrieved {len(hotels)} hotels for destination {destination_id}")
                return hotels

            logger.info(f"No hotels found for destination: {destination_id}")
            return []

        except APIError as e:
            logger.error(f"❌ API Error fetching hotels: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"❌ Error fetching hotels: {str(e)}")
            return []

    async def get_hotel_by_id(self, hotel_id: str) -> Optional[Hotel]:
        """Get a single hotel by ID"""
        try:
            if not self._check_client():
                return None

            response = (
                self.client.table("hotels")
                .select("*")
                .eq("id", hotel_id)
                .single()
                .execute()
            )

            if response.data:
                hotel = Hotel(**response.data)
                logger.info(f"✅ Retrieved hotel: {hotel.name}")
                return hotel

            return None

        except APIError as e:
            logger.error(f"❌ API Error fetching hotel: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching hotel: {str(e)}")
            return None

    # ============================================================
    # Restaurant Operations
    # ============================================================

    async def get_restaurants_by_destination(self, destination_id: str) -> List[Restaurant]:
        """Get all restaurants for a specific destination"""
        try:
            if not self._check_client():
                return []

            response = (
                self.client.table("restaurants")
                .select("*")
                .eq("destination_id", destination_id)
                .execute()
            )

            if response.data:
                restaurants = [
                    Restaurant(**item) for item in response.data
                ]
                logger.info(
                    f"✅ Retrieved {len(restaurants)} restaurants for destination {destination_id}"
                )
                return restaurants

            logger.info(f"No restaurants found for destination: {destination_id}")
            return []

        except APIError as e:
            logger.error(f"❌ API Error fetching restaurants: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"❌ Error fetching restaurants: {str(e)}")
            return []

    async def get_restaurant_by_id(self, restaurant_id: str) -> Optional[Restaurant]:
        """Get a single restaurant by ID"""
        try:
            if not self._check_client():
                return None

            response = (
                self.client.table("restaurants")
                .select("*")
                .eq("id", restaurant_id)
                .single()
                .execute()
            )

            if response.data:
                restaurant = Restaurant(**response.data)
                logger.info(f"✅ Retrieved restaurant: {restaurant.name}")
                return restaurant

            return None

        except APIError as e:
            logger.error(f"❌ API Error fetching restaurant: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching restaurant: {str(e)}")
            return None

    # ============================================================
    # Attraction Operations
    # ============================================================

    async def get_attractions_by_destination(self, destination_id: str) -> List[Attraction]:
        """Get all attractions for a specific destination"""
        try:
            if not self._check_client():
                return []

            response = (
                self.client.table("attractions")
                .select("*")
                .eq("destination_id", destination_id)
                .execute()
            )

            if response.data:
                attractions = [
                    Attraction(**item) for item in response.data
                ]
                logger.info(
                    f"✅ Retrieved {len(attractions)} attractions for destination {destination_id}"
                )
                return attractions

            logger.info(f"No attractions found for destination: {destination_id}")
            return []

        except APIError as e:
            logger.error(f"❌ API Error fetching attractions: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"❌ Error fetching attractions: {str(e)}")
            return []

    # ============================================================
    # Destination with Complete Details
    # ============================================================

    async def get_destination_with_details(
        self, destination_id: str
    ) -> Optional[DestinationWithDetails]:
        """Get a destination with all its hotels, restaurants, and attractions"""
        try:
            destination = await self.get_destination_by_id(destination_id)
            if not destination:
                return None

            hotels = await self.get_hotels_by_destination(destination_id)
            restaurants = await self.get_restaurants_by_destination(destination_id)
            attractions = await self.get_attractions_by_destination(destination_id)

            return DestinationWithDetails(
                **destination.dict(),
                hotels=hotels,
                restaurants=restaurants,
                attractions=attractions
            )

        except Exception as e:
            logger.error(f"❌ Error fetching destination with details: {str(e)}")
            return None

    # ============================================================
    # Chat History Operations
    # ============================================================

    async def save_chat_message(
        self,
        user_id: str,
        message: str,
        response: str,
        destination_id: Optional[str] = None,
    ) -> Optional[ChatMessage]:
        """Save a chat message to the database"""
        try:
            if not self._check_client():
                logger.error("Cannot save chat message: Supabase client not initialized")
                return None

            # Create chat_history table if it doesn't exist (for first-time use)
            data = {
                "user_id": user_id,
                "message": message,
                "response": response,
                "destination_id": destination_id,
                "created_at": datetime.utcnow().isoformat(),
            }

            response_obj = (
                self.client.table("chat_history")
                .insert(data)
                .execute()
            )

            if response_obj.data:
                chat_message = ChatMessage(**response_obj.data[0])
                logger.info(f"✅ Chat message saved for user: {user_id}")
                return chat_message

            logger.warning("Failed to save chat message")
            return None

        except APIError as e:
            if "does not exist" in str(e):
                logger.warning(
                    "chat_history table not found. "
                    "Run the database schema SQL to create it."
                )
            else:
                logger.error(f"❌ API Error saving chat message: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error saving chat message: {str(e)}")
            return None

    async def get_chat_history(
        self, user_id: str, limit: int = 50
    ) -> ChatHistoryResponse:
        """Get chat history for a user"""
        try:
            if not self._check_client():
                return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

            response = (
                self.client.table("chat_history")
                .select("*")
                .eq("user_id", user_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )

            if response.data:
                messages = [ChatMessage(**item) for item in response.data]
                logger.info(f"✅ Retrieved {len(messages)} chat messages for user: {user_id}")
                return ChatHistoryResponse(
                    messages=messages,
                    user_id=user_id,
                    total=len(messages)
                )

            logger.info(f"No chat history found for user: {user_id}")
            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

        except APIError as e:
            if "does not exist" in str(e):
                logger.warning("chat_history table not found")
            else:
                logger.error(f"❌ API Error fetching chat history: {str(e)}")
            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)
        except Exception as e:
            logger.error(f"❌ Error fetching chat history: {str(e)}")
            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

    async def get_chat_history_for_destination(
        self, user_id: str, destination_id: str, limit: int = 20
    ) -> ChatHistoryResponse:
        """Get chat history for a user regarding a specific destination"""
        try:
            if not self._check_client():
                return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

            response = (
                self.client.table("chat_history")
                .select("*")
                .eq("user_id", user_id)
                .eq("destination_id", destination_id)
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )

            if response.data:
                messages = [ChatMessage(**item) for item in response.data]
                logger.info(
                    f"✅ Retrieved {len(messages)} messages for user {user_id} "
                    f"about destination {destination_id}"
                )
                return ChatHistoryResponse(
                    messages=messages,
                    user_id=user_id,
                    total=len(messages)
                )

            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

        except APIError as e:
            logger.error(f"❌ API Error fetching chat history: {str(e)}")
            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)
        except Exception as e:
            logger.error(f"❌ Error fetching chat history: {str(e)}")
            return ChatHistoryResponse(messages=[], user_id=user_id, total=0)

    async def delete_chat_history(self, user_id: str) -> bool:
        """Delete all chat history for a user"""
        try:
            if not self._check_client():
                return False

            response = (
                self.client.table("chat_history")
                .delete()
                .eq("user_id", user_id)
                .execute()
            )

            logger.info(f"✅ Deleted chat history for user: {user_id}")
            return True

        except APIError as e:
            logger.error(f"❌ API Error deleting chat history: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Error deleting chat history: {str(e)}")
            return False


# Create a singleton instance
_supabase_service: Optional[SupabaseService] = None


def get_supabase_service() -> SupabaseService:
    """Get or create the Supabase service singleton"""
    global _supabase_service
    if _supabase_service is None:
        _supabase_service = SupabaseService()
    return _supabase_service
