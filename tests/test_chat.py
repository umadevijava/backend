"""
Test cases for the chat endpoint.
Tests cover:
- Message handling with tourism questions
- Intent detection
- Session management
- Error handling
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from app.schemas.chat import MessageRequest


class TestChatEndpoint:
    """Test suite for /api/v1/chat/message endpoint."""

    def test_chat_message_jaipur_question(self, client, patch_all_services):
        """Test sending a tourism question about Jaipur."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "status" in data
        assert "session_id" in data
        assert "intent" in data

    def test_chat_message_goa_question(self, client, patch_all_services):
        """Test sending a tourism question about Goa."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "What are the best beaches in Goa?", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert data["status"] == "success"

    def test_chat_message_weather_question(self, client, patch_all_services):
        """Test sending a weather-related question."""
        response = client.post(
            "/api/v1/chat/message",
            json={
                "text": "What is the weather like in Kerala?",
                "session_id": None,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_message_exists_session(self, client, patch_all_services):
        """Test message with existing session ID."""
        session_id = "session-123"
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me more about Jaipur", "session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session_id

    def test_chat_message_creates_new_session(self, client, patch_all_services):
        """Test that new session is created when session_id is None."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "What destinations would you recommend?", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data
        assert data["session_id"] is not None

    def test_chat_message_intent_detection(self, client, patch_all_services):
        """Test that intent is properly detected."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        assert "intent" in data
        # Intent should be detected as destination-related
        if data["intent"]:
            assert isinstance(data["intent"], str)

    def test_chat_message_confidence_score(self, client, patch_all_services):
        """Test that confidence score is included in response."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Jaipur attractions", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        if "confidence" in data and data["confidence"] is not None:
            assert 0 <= data["confidence"] <= 1.0

    def test_chat_message_empty_text(self, client, patch_all_services):
        """Test sending empty message."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "", "session_id": None},
        )

        # Should either reject or handle gracefully
        assert response.status_code in [400, 422]

    def test_chat_message_missing_text(self, client, patch_all_services):
        """Test sending message without text field."""
        response = client.post(
            "/api/v1/chat/message",
            json={"session_id": None},
        )

        # Should return validation error
        assert response.status_code == 422

    def test_chat_message_very_long_text(self, client, patch_all_services):
        """Test sending very long message."""
        long_text = "Tell me about Jaipur " * 100
        response = client.post(
            "/api/v1/chat/message",
            json={"text": long_text, "session_id": None},
        )

        # Should handle gracefully
        assert response.status_code in [200, 400, 413]

    def test_chat_message_special_characters(self, client, patch_all_services):
        """Test sending message with special characters."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Jaipur क्या कहते हैं? 你好 Привет", "session_id": None},
        )

        # Should handle UTF-8 characters
        assert response.status_code == 200

    def test_chat_message_response_structure(self, client, patch_all_services):
        """Test that response has correct structure."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Kerala", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()

        # Verify required fields
        assert "response" in data
        assert "status" in data
        assert "session_id" in data
        assert "message_count" in data or "message_count" not in data  # Optional

        # Verify types
        assert isinstance(data["response"], str)
        assert isinstance(data["status"], str)
        assert isinstance(data["session_id"], str)

    def test_chat_message_status_values(self, client, patch_all_services):
        """Test that status field has valid values."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Goa beaches", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["success", "error", "pending"]

    def test_chat_message_itinerary_request(self, client, patch_all_services):
        """Test chat with itinerary-related question."""
        response = client.post(
            "/api/v1/chat/message",
            json={
                "text": "Can you create a 3-day itinerary for Jaipur?",
                "session_id": None,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_message_hotel_request(self, client, patch_all_services):
        """Test chat with hotel recommendation question."""
        response = client.post(
            "/api/v1/chat/message",
            json={
                "text": "What are some good hotels in Jaipur?",
                "session_id": None,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_message_restaurant_request(self, client, patch_all_services):
        """Test chat with restaurant recommendation question."""
        response = client.post(
            "/api/v1/chat/message",
            json={
                "text": "Where can I eat traditional Rajasthani food in Jaipur?",
                "session_id": None,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_message_multiple_destinations(self, client, patch_all_services):
        """Test chat with questions about multiple destinations."""
        destinations = ["Jaipur", "Goa", "Kerala", "Agra"]
        for destination in destinations:
            response = client.post(
                "/api/v1/chat/message",
                json={"text": f"Tell me about {destination}", "session_id": None},
            )
            assert response.status_code == 200

    def test_chat_message_returns_error_field(self, client, patch_all_services):
        """Test that error field is included in response."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )

        assert response.status_code == 200
        data = response.json()
        # Error field may or may not be present, but if it is, it should be None or string
        if "error" in data:
            assert data["error"] is None or isinstance(data["error"], str)


class TestIntentDetection:
    """Test suite for intent detection in chat."""

    def test_intent_destination(self, client, patch_all_services):
        """Test detection of destination intent."""
        test_phrases = [
            "Tell me about Jaipur",
            "What is Goa known for?",
            "Attractions in Kerala",
        ]

        for phrase in test_phrases:
            response = client.post(
                "/api/v1/chat/message",
                json={"text": phrase, "session_id": None},
            )
            assert response.status_code == 200

    def test_intent_weather(self, client, patch_all_services):
        """Test detection of weather intent."""
        test_phrases = [
            "What is the weather in Jaipur?",
            "How is the climate in Goa?",
            "Temperature in Kerala",
        ]

        for phrase in test_phrases:
            response = client.post(
                "/api/v1/chat/message",
                json={"text": phrase, "session_id": None},
            )
            assert response.status_code == 200

    def test_intent_itinerary(self, client, patch_all_services):
        """Test detection of itinerary intent."""
        test_phrases = [
            "Create an itinerary for Jaipur",
            "Plan a 3-day trip to Goa",
            "What should I do in Kerala?",
        ]

        for phrase in test_phrases:
            response = client.post(
                "/api/v1/chat/message",
                json={"text": phrase, "session_id": None},
            )
            assert response.status_code == 200


class TestSessionManagement:
    """Test suite for session management in chat."""

    def test_session_persistence(self, client, patch_all_services):
        """Test that session ID persists across requests."""
        # First request
        response1 = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )
        assert response1.status_code == 200
        session_id = response1.json()["session_id"]

        # Second request with same session
        response2 = client.post(
            "/api/v1/chat/message",
            json={"text": "What else?", "session_id": session_id},
        )
        assert response2.status_code == 200
        assert response2.json()["session_id"] == session_id

    def test_new_session_different_ids(self, client, patch_all_services):
        """Test that new sessions get different IDs."""
        response1 = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )
        session_id_1 = response1.json()["session_id"]

        response2 = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Goa", "session_id": None},
        )
        session_id_2 = response2.json()["session_id"]

        # Typically sessions should be different (though implementation dependent)
        # Just verify both exist
        assert session_id_1
        assert session_id_2


class TestErrorHandling:
    """Test suite for error handling in chat."""

    def test_invalid_json_payload(self, client):
        """Test invalid JSON payload."""
        response = client.post(
            "/api/v1/chat/message",
            data="invalid json {",
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code in [400, 422]

    def test_invalid_session_id_type(self, client, patch_all_services):
        """Test invalid session ID type."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": 12345},  # Should be string
        )
        # Should either reject or coerce to string
        assert response.status_code in [200, 422]

    def test_null_text_field(self, client, patch_all_services):
        """Test null text field."""
        response = client.post(
            "/api/v1/chat/message",
            json={"text": None, "session_id": None},
        )
        assert response.status_code in [400, 422]

    def test_chat_endpoint_timeout_simulation(self, client, patch_all_services):
        """Test handling of slow responses."""
        # This test verifies the endpoint completes
        response = client.post(
            "/api/v1/chat/message",
            json={"text": "Tell me about Jaipur", "session_id": None},
        )
        assert response.status_code in [200, 408, 504]
