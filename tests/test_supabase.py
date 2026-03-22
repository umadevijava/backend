"""
Test suite for Supabase integration
Run: pytest tests/test_supabase.py -v
"""

import pytest
import asyncio
from typing import Optional
from unittest.mock import Mock, AsyncMock, patch

from app.services.supabase_service import SupabaseService, get_supabase_service
from app.models.supabase_models import (
    Destination,
    Hotel,
    Restaurant,
    Attraction,
    ChatMessage,
)


class TestSupabaseService:
    """Test suite for SupabaseService"""

    @pytest.fixture
    def supabase_service(self):
        """Create a Supabase service instance for testing"""
        service = SupabaseService()
        return service

    # ============================================================
    # Destination Tests
    # ============================================================

    @pytest.mark.asyncio
    async def test_get_all_destinations(self, supabase_service):
        """Test fetching all destinations"""
        # This test requires Supabase to be configured
        # If not configured, it should return empty list gracefully
        destinations = await supabase_service.get_all_destinations()
        assert isinstance(destinations, list)

    @pytest.mark.asyncio
    async def test_search_destinations_empty_query(self, supabase_service):
        """Test search with empty query"""
        result = await supabase_service.search_destinations("")
        assert result.destinations == []
        assert result.total == 0

    @pytest.mark.asyncio
    async def test_search_destinations_short_query(self, supabase_service):
        """Test search with query shorter than 2 chars"""
        result = await supabase_service.search_destinations("a")
        assert result.destinations == []
        assert result.total == 0

    @pytest.mark.asyncio
    async def test_get_destination_by_id(self, supabase_service):
        """Test fetching a specific destination"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        destination = await supabase_service.get_destination_by_id(fake_id)
        # Should return None gracefully if not found
        assert destination is None

    # ============================================================
    # Hotel Tests
    # ============================================================

    @pytest.mark.asyncio
    async def test_get_hotels_by_destination(self, supabase_service):
        """Test fetching hotels for a destination"""
        fake_dest_id = "00000000-0000-0000-0000-000000000000"
        hotels = await supabase_service.get_hotels_by_destination(fake_dest_id)
        assert isinstance(hotels, list)

    @pytest.mark.asyncio
    async def test_get_hotel_by_id(self, supabase_service):
        """Test fetching a specific hotel"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        hotel = await supabase_service.get_hotel_by_id(fake_id)
        assert hotel is None

    # ============================================================
    # Restaurant Tests
    # ============================================================

    @pytest.mark.asyncio
    async def test_get_restaurants_by_destination(self, supabase_service):
        """Test fetching restaurants for a destination"""
        fake_dest_id = "00000000-0000-0000-0000-000000000000"
        restaurants = await supabase_service.get_restaurants_by_destination(fake_dest_id)
        assert isinstance(restaurants, list)

    @pytest.mark.asyncio
    async def test_get_restaurant_by_id(self, supabase_service):
        """Test fetching a specific restaurant"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        restaurant = await supabase_service.get_restaurant_by_id(fake_id)
        assert restaurant is None

    # ============================================================
    # Attraction Tests
    # ============================================================

    @pytest.mark.asyncio
    async def test_get_attractions_by_destination(self, supabase_service):
        """Test fetching attractions for a destination"""
        fake_dest_id = "00000000-0000-0000-0000-000000000000"
        attractions = await supabase_service.get_attractions_by_destination(fake_dest_id)
        assert isinstance(attractions, list)

    # ============================================================
    # Chat History Tests
    # ============================================================

    @pytest.mark.asyncio
    async def test_save_chat_message_invalid_user(self, supabase_service):
        """Test saving chat with empty user_id"""
        result = await supabase_service.save_chat_message(
            user_id="",
            message="Hello",
            response="Hi there"
        )
        # Should handle gracefully
        assert result is None or isinstance(result, ChatMessage)

    @pytest.mark.asyncio
    async def test_get_chat_history(self, supabase_service):
        """Test fetching chat history"""
        history = await supabase_service.get_chat_history("test_user", limit=10)
        assert history.user_id == "test_user"
        assert isinstance(history.messages, list)

    @pytest.mark.asyncio
    async def test_get_chat_history_for_destination(self, supabase_service):
        """Test fetching chat history for specific destination"""
        history = await supabase_service.get_chat_history_for_destination(
            "test_user",
            "dest_id",
            limit=10
        )
        assert history.user_id == "test_user"
        assert isinstance(history.messages, list)

    @pytest.mark.asyncio
    async def test_delete_chat_history(self, supabase_service):
        """Test deleting chat history"""
        # Should return False gracefully if no history found
        result = await supabase_service.delete_chat_history("test_user")
        assert isinstance(result, bool)


class TestModels:
    """Test Pydantic models"""

    def test_destination_model(self):
        """Test Destination model"""
        dest = Destination(
            id="123",
            name="Test Destination",
            state="Test State",
            description="Test Description",
            rating=4.5
        )
        assert dest.name == "Test Destination"
        assert dest.rating == 4.5

    def test_hotel_model(self):
        """Test Hotel model"""
        hotel = Hotel(
            id="456",
            destination_id="123",
            name="Test Hotel",
            price_range="Luxury",
            rating=4.8,
            amenities=["WiFi", "Pool"]
        )
        assert hotel.name == "Test Hotel"
        assert "WiFi" in hotel.amenities

    def test_chat_message_model(self):
        """Test ChatMessage model"""
        message = ChatMessage(
            id="789",
            user_id="user1",
            message="Hello",
            response="Hi there"
        )
        assert message.user_id == "user1"


class TestServiceIntegration:
    """Integration tests"""

    def test_get_supabase_service_singleton(self):
        """Test that get_supabase_service returns singleton"""
        service1 = get_supabase_service()
        service2 = get_supabase_service()
        assert service1 is service2

    def test_supabase_service_client_check(self):
        """Test client check method"""
        service = SupabaseService()
        # Should complete without error even if client is None
        is_initialized = service._check_client()
        assert isinstance(is_initialized, bool)


class TestErrorHandling:
    """Test error handling"""

    @pytest.mark.asyncio
    async def test_search_with_special_characters(self):
        """Test search with special characters"""
        service = SupabaseService()
        # Should handle without raising exceptions
        try:
            result = await service.search_destinations("'; DROP TABLE--")
            assert result.destinations == [] or isinstance(result.destinations, list)
        except Exception as e:
            pytest.fail(f"Should handle special characters: {str(e)}")

    @pytest.mark.asyncio
    async def test_large_limit_parameter(self):
        """Test with large limit parameter"""
        service = SupabaseService()
        history = await service.get_chat_history("user", limit=10000)
        assert isinstance(history.messages, list)


# ============================================================
# Run with: pytest tests/test_supabase.py -v
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
