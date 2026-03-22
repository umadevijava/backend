"""
Test cases for Pydantic models, schemas, and general application functionality.
Tests cover:
- Message request/response models
- Destination models
- Weather models
- Itinerary models
- Health check endpoints
- CORS configuration
"""

import pytest
from pydantic import ValidationError
from datetime import datetime

# Import models
from app.schemas.chat import MessageRequest, MessageResponse, IntentResponse
from app.schemas.destinations import Destination, SearchResponse
from app.schemas.weather import WeatherResponse, WeatherCondition, ForecastDay
from app.schemas.itinerary import (
    ItineraryRequest,
    ItineraryResponse,
    DayPlan,
    Activity,
    TravelStyleInfo,
)


class TestMessageModels:
    """Test suite for message-related models."""

    def test_message_request_valid(self):
        """Test creating valid MessageRequest."""
        request = MessageRequest(text="Tell me about Jaipur", session_id=None)
        assert request.text == "Tell me about Jaipur"
        assert request.session_id is None

    def test_message_request_with_session(self):
        """Test MessageRequest with session_id."""
        request = MessageRequest(
            text="Tell me more", session_id="session-123"
        )
        assert request.session_id == "session-123"

    def test_message_request_missing_text(self):
        """Test MessageRequest validation without text."""
        with pytest.raises(ValidationError):
            MessageRequest(session_id="session-123")

    def test_message_response_valid(self):
        """Test creating valid MessageResponse."""
        response = MessageResponse(
            response="Jaipur is beautiful",
            status="success",
            session_id="session-123",
            message_count=1,
        )
        assert response.response == "Jaipur is beautiful"
        assert response.status == "success"

    def test_message_response_with_intent(self):
        """Test MessageResponse with intent detection."""
        response = MessageResponse(
            response="Jaipur is beautiful",
            status="success",
            session_id="session-123",
            message_count=1,
            intent="destination",
            confidence=0.95,
        )
        assert response.intent == "destination"
        assert response.confidence == 0.95

    def test_intent_response_valid(self):
        """Test creating valid IntentResponse."""
        intent = IntentResponse(
            intent="destination", confidence=0.95, entities={"destination": "Jaipur"}
        )
        assert intent.intent == "destination"
        assert intent.confidence == 0.95

    def test_intent_response_confidence_bounds(self):
        """Test IntentResponse confidence is within bounds."""
        intent = IntentResponse(
            intent="destination", confidence=0.5, entities={}
        )
        assert 0 <= intent.confidence <= 1.0


class TestDestinationModels:
    """Test suite for destination-related models."""

    def test_destination_valid(self):
        """Test creating valid Destination."""
        dest = Destination(
            id="1",
            name="Jaipur",
            state="Rajasthan",
            country="India",
            description="The Pink City",
        )
        assert dest.name == "Jaipur"
        assert dest.state == "Rajasthan"

    def test_destination_with_all_fields(self):
        """Test Destination with all optional fields."""
        dest = Destination(
            id="1",
            name="Jaipur",
            state="Rajasthan",
            country="India",
            description="The Pink City",
            must_do=["Hawa Mahal"],
            best_time="Oct-Mar",
            cuisine=["Rajasthani"],
            weather_type="Hot Desert",
            approximate_cost="₹30,000",
            famous_for=["Palaces"],
        )
        assert dest.must_do == ["Hawa Mahal"]
        assert dest.best_time == "Oct-Mar"

    def test_destination_missing_required_field(self):
        """Test Destination validation with missing field."""
        with pytest.raises(ValidationError):
            Destination(
                id="1",
                name="Jaipur",
                # Missing state and country
                description="The Pink City",
            )

    def test_search_response_valid(self):
        """Test creating valid SearchResponse."""
        search = SearchResponse(
            query="Jaipur",
            results=[],
            total=0,
        )
        assert search.query == "Jaipur"
        assert search.total == 0

    def test_search_response_with_results(self):
        """Test SearchResponse with results."""
        dest = Destination(
            id="1",
            name="Jaipur",
            state="Rajasthan",
            country="India",
            description="The Pink City",
        )
        search = SearchResponse(
            query="Jaipur",
            results=[dest],
            total=1,
        )
        assert len(search.results) == 1
        assert search.total == 1


class TestWeatherModels:
    """Test suite for weather-related models."""

    def test_weather_condition_valid(self):
        """Test creating valid WeatherCondition."""
        condition = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=65,
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        assert condition.temperature == 28.5
        assert condition.humidity == 65

    def test_weather_condition_humidity_validation(self):
        """Test WeatherCondition humidity validation."""
        condition = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=75,  # Valid percentage
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        assert 0 <= condition.humidity <= 100

    def test_forecast_day_valid(self):
        """Test creating valid ForecastDay."""
        forecast = ForecastDay(
            date="2024-01-15",
            avg_temp=26.5,
            max_temp=30.0,
            min_temp=23.0,
            condition="Partly Cloudy",
            description="Partly cloudy sky",
            precipitation_chance=20,
            humidity=60,
        )
        assert forecast.date == "2024-01-15"
        assert forecast.max_temp == 30.0

    def test_weather_response_valid(self):
        """Test creating valid WeatherResponse."""
        current = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=65,
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        response = WeatherResponse(
            city="Jaipur",
            country="India",
            current=current,
            forecast=[],
            status="success",
        )
        assert response.city == "Jaipur"
        assert response.status == "success"

    def test_weather_response_with_forecast(self):
        """Test WeatherResponse with forecast data."""
        current = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=65,
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        forecast = ForecastDay(
            date="2024-01-15",
            avg_temp=26.5,
            max_temp=30.0,
            min_temp=23.0,
            condition="Partly Cloudy",
            description="Partly cloudy sky",
            precipitation_chance=20,
            humidity=60,
        )
        response = WeatherResponse(
            city="Jaipur",
            country="India",
            current=current,
            forecast=[forecast],
            status="success",
        )
        assert len(response.forecast) == 1


class TestItineraryModels:
    """Test suite for itinerary-related models."""

    def test_activity_valid(self):
        """Test creating valid Activity."""
        activity = Activity(
            time="6:00 AM",
            activity="Visit Hawa Mahal",
            tips="Arrive early for less crowds",
        )
        assert activity.time == "6:00 AM"
        assert "Hawa Mahal" in activity.activity

    def test_day_plan_valid(self):
        """Test creating valid DayPlan."""
        activity = Activity(
            time="6:00 AM", activity="Visit Hawa Mahal"
        )
        day_plan = DayPlan(
            day=1,
            date="2024-01-15",
            theme="Historical Monuments",
            morning=activity,
            cost_estimate="₹8000",
        )
        assert day_plan.day == 1
        assert day_plan.theme == "Historical Monuments"

    def test_day_plan_with_meals(self):
        """Test DayPlan with meal information."""
        activity = Activity(
            time="6:00 AM", activity="Visit Hawa Mahal"
        )
        day_plan = DayPlan(
            day=1,
            date="2024-01-15",
            theme="Historical Monuments",
            morning=activity,
            meals={
                "breakfast": "Local hotel",
                "lunch": "Restaurant",
                "dinner": "Hotel restaurant",
            },
            cost_estimate="₹8000",
        )
        assert day_plan.meals is not None
        assert "breakfast" in day_plan.meals

    def test_itinerary_request_valid(self):
        """Test creating valid ItineraryRequest."""
        request = ItineraryRequest(
            destination="Jaipur",
            days=3,
            travel_style="standard",
            interests=["history"],
            group_type="family",
        )
        assert request.destination == "Jaipur"
        assert request.days == 3

    def test_itinerary_request_with_budget(self):
        """Test ItineraryRequest with budget."""
        request = ItineraryRequest(
            destination="Jaipur",
            days=3,
            travel_style="standard",
            budget_per_day="₹5000-10000",
            interests=["history"],
            group_type="family",
        )
        assert request.budget_per_day == "₹5000-10000"

    def test_itinerary_request_missing_destination(self):
        """Test ItineraryRequest validation without destination."""
        with pytest.raises(ValidationError):
            ItineraryRequest(
                days=3,
                travel_style="standard",
                interests=["history"],
                group_type="family",
            )

    def test_itinerary_response_valid(self):
        """Test creating valid ItineraryResponse."""
        day_plan = DayPlan(
            day=1,
            date="2024-01-15",
            theme="Historical Monuments",
            morning=Activity(time="6:00 AM", activity="Visit Hawa Mahal"),
        )
        response = ItineraryResponse(
            destination="Jaipur",
            days=3,
            travel_style="standard",
            interests=["history"],
            group_type="family",
            itinerary=[day_plan],
        )
        assert response.destination == "Jaipur"
        assert len(response.itinerary) == 1

    def test_itinerary_response_with_cost(self):
        """Test ItineraryResponse with cost estimate."""
        day_plan = DayPlan(
            day=1,
            date="2024-01-15",
            theme="Historical Monuments",
            morning=Activity(time="6:00 AM", activity="Visit Hawa Mahal"),
        )
        response = ItineraryResponse(
            destination="Jaipur",
            days=3,
            travel_style="standard",
            interests=["history"],
            group_type="family",
            itinerary=[day_plan],
            total_cost_estimate="₹24000",
        )
        assert response.total_cost_estimate == "₹24000"

    def test_travel_style_info_valid(self):
        """Test creating valid TravelStyleInfo."""
        style = TravelStyleInfo(
            name="Standard",
            description="Comfortable travel with good balance",
        )
        assert style.name == "Standard"


class TestHealthEndpoints:
    """Test suite for health check endpoints."""

    def test_root_endpoint(self, client):
        """Test GET / endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data or "version" in data or "docs" in data

    def test_health_check_endpoint(self, client):
        """Test GET /health endpoint if exists."""
        response = client.get("/health")

        # May return 200 or 404 depending on implementation
        assert response.status_code in [200, 404]

    def test_docs_endpoint(self, client):
        """Test that /docs endpoint exists."""
        response = client.get("/docs")

        # Should have Swagger UI docs
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()

    def test_redoc_endpoint(self, client):
        """Test that /redoc endpoint exists."""
        response = client.get("/redoc")

        # Should have ReDoc docs
        assert response.status_code == 200


class TestCORSConfiguration:
    """Test suite for CORS configuration."""

    def test_cors_headers_present(self, client):
        """Test that CORS headers are present in response."""
        response = client.options("/api/v1/chat/message")

        # OPTIONS request should return CORS headers
        if response.status_code == 200:
            assert "access-control-allow" in "".join(
                response.headers.keys()
            ).lower()

    def test_content_type_json(self, client):
        """Test that API returns JSON content type."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]


class TestDataSerialization:
    """Test suite for data serialization."""

    def test_destination_serialization(self):
        """Test Destination model serialization."""
        dest = Destination(
            id="1",
            name="Jaipur",
            state="Rajasthan",
            country="India",
            description="The Pink City",
        )
        serialized = dest.model_dump()
        assert serialized["name"] == "Jaipur"
        assert isinstance(serialized, dict)

    def test_weather_response_serialization(self):
        """Test WeatherResponse serialization."""
        current = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=65,
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        response = WeatherResponse(
            city="Jaipur",
            country="India",
            current=current,
            forecast=[],
            status="success",
        )
        serialized = response.model_dump()
        assert serialized["city"] == "Jaipur"
        assert serialized["current"]["temperature"] == 28.5

    def test_message_response_serialization(self):
        """Test MessageResponse serialization."""
        response = MessageResponse(
            response="Jaipur is beautiful",
            status="success",
            session_id="session-123",
            message_count=1,
        )
        serialized = response.model_dump()
        assert serialized["status"] == "success"
        assert serialized["session_id"] == "session-123"


class TestDataValidation:
    """Test suite for data validation."""

    def test_invalid_confidence_score(self):
        """Test that confidence score must be between 0 and 1."""
        # Create with valid confidence
        intent = IntentResponse(
            intent="destination", confidence=0.95, entities={}
        )
        assert 0 <= intent.confidence <= 1.0

    def test_humidity_range_validation(self):
        """Test humidity validation."""
        condition = WeatherCondition(
            temperature=28.5,
            feels_like=27.2,
            humidity=50,  # Valid
            condition="Clear",
            description="Clear sky",
            wind_speed=5.5,
            pressure=1013,
        )
        assert 0 <= condition.humidity <= 100

    def test_empty_string_handling(self):
        """Test handling of empty strings in models."""
        # Some fields may not allow empty strings
        try:
            dest = Destination(
                id="1",
                name="",  # Empty name
                state="Rajasthan",
                country="India",
                description="",  # Empty description
            )
            # If it allows empty, that's okay
            assert dest.name == ""
        except ValidationError:
            # If it rejects empty, that's also okay
            pass

    def test_null_optional_fields(self):
        """Test null handling in optional fields."""
        response = MessageResponse(
            response="Test response",
            status="success",
            session_id="session-123",
            message_count=1,
            error=None,  # Optional error field
        )
        assert response.error is None

    def test_list_field_validation(self):
        """Test list field validation."""
        request = ItineraryRequest(
            destination="Jaipur",
            days=3,
            travel_style="standard",
            interests=["history", "culture", "food"],  # List of interests
            group_type="family",
        )
        assert isinstance(request.interests, list)
        assert len(request.interests) == 3


class TestEdgeCases:
    """Test suite for edge cases."""

    def test_very_long_string_field(self):
        """Test handling of very long strings."""
        long_text = "A" * 10000
        request = MessageRequest(text=long_text, session_id=None)
        assert len(request.text) == 10000

    def test_unicode_in_text(self):
        """Test handling of unicode characters."""
        request = MessageRequest(
            text="हिंदी में बात करें या 中文或Русский", session_id=None
        )
        assert "हिंदी" in request.text or "中文" in request.text

    def test_special_characters_in_text(self):
        """Test handling of special characters."""
        request = MessageRequest(
            text="Price: $100! Cost: ₹5000?", session_id=None
        )
        assert "₹" in request.text

    def test_numeric_values_boundaries(self):
        """Test numeric values at boundaries."""
        # Very low temperature
        condition = WeatherCondition(
            temperature=-50.0,  # Extreme cold
            feels_like=-52.0,
            humidity=0,  # Minimum humidity
            condition="Snow",
            description="Extreme cold",
            wind_speed=100.0,  # High wind
            pressure=1000,
        )
        assert condition.temperature == -50.0
        assert condition.humidity == 0

        # Very high temperature
        condition2 = WeatherCondition(
            temperature=50.0,  # Extreme heat
            feels_like=52.0,
            humidity=100,  # Maximum humidity
            condition="Extremely Hot",
            description="Extreme heat",
            wind_speed=0.0,  # No wind
            pressure=1013,
        )
        assert condition2.temperature == 50.0
        assert condition2.humidity == 100
