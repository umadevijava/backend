"""
Pytest configuration and fixtures for the Tourism Guide Chatbot backend tests.
This module provides:
- FastAPI TestClient
- Mocked services (Supabase, Groq, OpenWeatherMap)
- Sample test data fixtures
"""

import pytest
from unittest.mock import Mock, MagicMock, patch, AsyncMock
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import json

from main import app
from app.schemas.chat import MessageResponse, IntentResponse
from app.schemas.destinations import Destination, SearchResponse
from app.schemas.weather import WeatherResponse, WeatherCondition, ForecastDay
from app.schemas.itinerary import (
    ItineraryResponse,
    DayPlan,
    Activity,
    TravelStyleInfo,
)


# ==================== FastAPI TestClient ====================
@pytest.fixture
def client():
    """Provides FastAPI TestClient for API testing."""
    return TestClient(app)


# ==================== Sample Test Data ====================
@pytest.fixture
def sample_destinations():
    """Sample destination data for testing."""
    return [
        Destination(
            id="1",
            name="Jaipur",
            state="Rajasthan",
            country="India",
            description="The Pink City, known for palaces and forts",
            must_do=[
                "Visit Hawa Mahal",
                "Explore City Palace",
                "Visit Jantar Mantar",
            ],
            best_time="Oct-Mar",
            cuisine=["Rajasthani", "Mughlai"],
            weather_type="Hot Desert",
            approximate_cost="₹30,000-50,000 for 3 days",
            famous_for=["Hawa Mahal", "Palaces", "Markets"],
        ),
        Destination(
            id="2",
            name="Goa",
            state="Goa",
            country="India",
            description="Beach paradise with Portuguese architecture",
            must_do=["Beach hopping", "Water sports", "Visit old churches"],
            best_time="Nov-Feb",
            cuisine=["Konkani", "Seafood"],
            weather_type="Tropical",
            approximate_cost="₹25,000-40,000 for 3 days",
            famous_for=["Beaches", "Nightlife", "Churches"],
        ),
        Destination(
            id="3",
            name="Kerala",
            state="Kerala",
            country="India",
            description="God's own country with backwaters and beaches",
            must_do=["Houseboat ride", "Visit beaches", "Explore spice markets"],
            best_time="Oct-May",
            cuisine=["Kerala", "Seafood"],
            weather_type="Tropical",
            approximate_cost="₹35,000-55,000 for 3 days",
            famous_for=["Backwaters", "Spices", "Beaches"],
        ),
    ]


@pytest.fixture
def sample_weather():
    """Sample weather data for testing."""
    today = datetime.now()
    return {
        "current": {
            "temperature": 28.5,
            "feels_like": 27.2,
            "humidity": 65,
            "condition": "Clear",
            "description": "Clear sky",
            "wind_speed": 5.5,
            "pressure": 1013,
        },
        "forecast": [
            {
                "date": (today + timedelta(days=1)).strftime("%Y-%m-%d"),
                "avg_temp": 26.5,
                "max_temp": 30.0,
                "min_temp": 23.0,
                "condition": "Partly Cloudy",
                "description": "Partly cloudy sky",
                "precipitation_chance": 20,
                "humidity": 60,
            },
            {
                "date": (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                "avg_temp": 27.0,
                "max_temp": 31.0,
                "min_temp": 24.0,
                "condition": "Sunny",
                "description": "Sunny day",
                "precipitation_chance": 10,
                "humidity": 55,
            },
        ],
    }


@pytest.fixture
def sample_itinerary():
    """Sample itinerary data for testing."""
    return {
        "destination": "Jaipur",
        "days": 3,
        "travel_style": "standard",
        "budget_per_day": "₹5000-10000",
        "interests": ["history", "culture"],
        "group_type": "family",
        "itinerary": [
            {
                "day": 1,
                "date": "2024-01-15",
                "theme": "Historical Monuments",
                "morning": {"time": "6:00 AM", "activity": "Visit Hawa Mahal"},
                "afternoon": {
                    "time": "1:00 PM",
                    "activity": "City Palace exploration",
                },
                "evening": {"time": "5:00 PM", "activity": "Jantar Mantar visit"},
                "meals": {
                    "breakfast": "Local hotel",
                    "lunch": "Restaurant on Nehru Bazaar",
                    "dinner": "Hotel restaurant",
                },
                "cost_estimate": "₹8000",
                "tips": "Book tickets in advance",
            },
        ],
    }


@pytest.fixture
def sample_groq_response():
    """Sample Groq API response for testing."""
    return {
        "choices": [
            {
                "message": {
                    "content": "The top attractions in Jaipur include Hawa Mahal, City Palace, and Jantar Mantar. I recommend visiting these sites during the cool morning hours."
                }
            }
        ]
    }


@pytest.fixture
def sample_intent_detection():
    """Sample intent detection response."""
    return {
        "intent": "destination",
        "confidence": 0.95,
        "entities": {"destination": "Jaipur"},
    }


# ==================== Mocked Services ====================
@pytest.fixture
def mock_supabase_service():
    """Mock Supabase service for database operations."""
    mock_service = AsyncMock()

    # Mock get_all_destinations
    async def mock_get_all_destinations():
        return [
            {
                "id": "1",
                "name": "Jaipur",
                "state": "Rajasthan",
                "country": "India",
                "description": "The Pink City",
                "must_do": ["Hawa Mahal"],
                "best_time": "Oct-Mar",
                "cuisine": ["Rajasthani"],
                "weather_type": "Hot Desert",
                "approximate_cost": "₹30,000-50,000",
                "famous_for": ["Hawa Mahal"],
            }
        ]

    # Mock search_destinations
    async def mock_search_destinations(query, search_type="all"):
        if query.lower() == "jaipur":
            return [
                {
                    "id": "1",
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "country": "India",
                    "description": "The Pink City",
                }
            ]
        return []

    # Mock get_hotels
    async def mock_get_hotels(destination_id):
        return [
            {
                "id": "h1",
                "name": "Taj Hotel",
                "destination_id": destination_id,
                "rating": 4.5,
                "price_range": "₹5000-10000",
            }
        ]

    # Mock get_restaurants
    async def mock_get_restaurants(destination_id):
        return [
            {
                "id": "r1",
                "name": "Local Kitchen",
                "destination_id": destination_id,
                "cuisine": "Rajasthani",
                "rating": 4.2,
            }
        ]

    # Mock get_attractions
    async def mock_get_attractions(destination_id):
        return [
            {
                "id": "a1",
                "name": "Hawa Mahal",
                "destination_id": destination_id,
                "description": "Famous pink structure",
                "best_time": "Morning",
            }
        ]

    mock_service.get_all_destinations = mock_get_all_destinations
    mock_service.search_destinations = mock_search_destinations
    mock_service.get_hotels = mock_get_hotels
    mock_service.get_restaurants = mock_get_restaurants
    mock_service.get_attractions = mock_get_attractions

    return mock_service


@pytest.fixture
def mock_groq_client():
    """Mock Groq API client."""
    mock_client = MagicMock()

    # Mock completion endpoint
    mock_completion = MagicMock()
    mock_completion.choices = [
        MagicMock(
            message=MagicMock(
                content="Jaipur is a beautiful destination known for its palaces and forts."
            )
        )
    ]

    mock_client.chat.completions.create = MagicMock(return_value=mock_completion)

    return mock_client


@pytest.fixture
def mock_chatbot():
    """Mock chatbot service."""
    mock_bot = AsyncMock()

    async def mock_get_response(question, context=None):
        return {
            "response": "Jaipur is a beautiful destination with rich history.",
            "citations": ["Rajasthan Tourism"],
        }

    mock_bot.get_response = mock_get_response
    return mock_bot


@pytest.fixture
def mock_intent_detector():
    """Mock intent detector service."""
    mock_detector = AsyncMock()

    async def mock_detect_intent(text):
        if "jaipur" in text.lower():
            return IntentResponse(
                intent="destination",
                confidence=0.95,
                entities={"destination": "Jaipur"},
            )
        elif "weather" in text.lower():
            return IntentResponse(
                intent="weather", confidence=0.90, entities={"city": "Jaipur"}
            )
        else:
            return IntentResponse(
                intent="general", confidence=0.70, entities={}
            )

    mock_detector.detect_intent = mock_detect_intent
    return mock_detector


@pytest.fixture
def mock_itinerary_generator():
    """Mock itinerary generator service."""
    mock_generator = AsyncMock()

    async def mock_generate_itinerary(request):
        day_plan = DayPlan(
            day=1,
            date="2024-01-15",
            theme="Historical Monuments",
            morning=Activity(
                time="6:00 AM", activity="Visit Hawa Mahal", tips="Arrive early"
            ),
            afternoon=Activity(
                time="1:00 PM",
                activity="City Palace exploration",
                tips="Book guided tour",
            ),
            evening=Activity(
                time="5:00 PM", activity="Jantar Mantar visit", tips="See sunset"
            ),
            meals={
                "breakfast": "Local hotel",
                "lunch": "Restaurant",
                "dinner": "Hotel restaurant",
            },
            cost_estimate="₹8000",
            packing_tips=["Cotton clothes", "Sunscreen"],
            important_notes=["Carry water bottle"],
        )

        return ItineraryResponse(
            destination=request.destination,
            days=request.days,
            travel_style=request.travel_style,
            budget_per_day=request.budget_per_day,
            interests=request.interests,
            group_type=request.group_type,
            itinerary=[day_plan],
            total_cost_estimate="₹24000",
            tips=["Book in advance"],
        )

    mock_generator.generate_itinerary = mock_generate_itinerary
    return mock_generator


@pytest.fixture
def mock_session_manager():
    """Mock session manager."""
    mock_manager = MagicMock()
    mock_manager.get_or_create_session = MagicMock(return_value="session-123")
    mock_manager.get_session = MagicMock(return_value={"session_id": "session-123"})
    mock_manager.add_message = MagicMock()
    return mock_manager


@pytest.fixture
def mock_settings():
    """Mock application settings."""
    mock_config = MagicMock()
    mock_config.GROQ_API_KEY = "test-groq-key"
    mock_config.OPENWEATHER_API_KEY = "test-weather-key"
    mock_config.SUPABASE_URL = "https://test.supabase.co"
    mock_config.SUPABASE_KEY = "test-supabase-key"
    mock_config.ALLOWED_ORIGINS = ["http://localhost:3000"]
    return mock_config


# ==================== Patched Services ====================
@pytest.fixture
def patch_supabase_service(mock_supabase_service):
    """Patch the Supabase service in the application."""
    with patch(
        "app.services.supabase_service.get_supabase_service",
        return_value=mock_supabase_service,
    ):
        yield mock_supabase_service


@pytest.fixture
def patch_groq_client(mock_groq_client):
    """Patch the Groq client."""
    with patch(
        "app.services.chatbot.Groq", return_value=mock_groq_client
    ):
        yield mock_groq_client


@pytest.fixture
def patch_chatbot_service(mock_chatbot):
    """Patch the chatbot service."""
    with patch(
        "app.services.chatbot.get_chatbot",
        return_value=mock_chatbot,
    ):
        yield mock_chatbot


@pytest.fixture
def patch_intent_detector(mock_intent_detector):
    """Patch the intent detector service."""
    with patch(
        "app.services.intent_detector.get_intent_detector",
        return_value=mock_intent_detector,
    ):
        yield mock_intent_detector


@pytest.fixture
def patch_itinerary_generator(mock_itinerary_generator):
    """Patch the itinerary generator service."""
    with patch(
        "app.services.itinerary_generator.get_itinerary_generator",
        return_value=mock_itinerary_generator,
    ):
        yield mock_itinerary_generator


@pytest.fixture
def patch_session_manager(mock_session_manager):
    """Patch the session manager."""
    with patch(
        "app.session_manager.session_manager",
        mock_session_manager,
    ):
        yield mock_session_manager


@pytest.fixture
def patch_settings(mock_settings):
    """Patch the settings."""
    with patch(
        "app.config.get_settings",
        return_value=mock_settings,
    ):
        yield mock_settings


@pytest.fixture
def patch_all_services(
    patch_supabase_service,
    patch_chatbot_service,
    patch_intent_detector,
    patch_session_manager,
    patch_settings,
):
    """Patch all services at once for convenient testing."""
    return {
        "supabase": patch_supabase_service,
        "chatbot": patch_chatbot_service,
        "intent_detector": patch_intent_detector,
        "session_manager": patch_session_manager,
        "settings": patch_settings,
    }


# ==================== Mock OpenWeatherMap API ====================
@pytest.fixture
def mock_openweather_response():
    """Mock OpenWeatherMap API response."""
    return {
        "name": "Jaipur",
        "country": "IN",
        "main": {
            "temp": 28.5,
            "feels_like": 27.2,
            "humidity": 65,
            "pressure": 1013,
        },
        "weather": [{"main": "Clear", "description": "clear sky"}],
        "wind": {"speed": 5.5},
        "list": [
            {
                "dt": 1705276800,
                "main": {
                    "temp": 26.5,
                    "temp_max": 30.0,
                    "temp_min": 23.0,
                    "humidity": 60,
                },
                "weather": [
                    {"main": "Partly Cloudy", "description": "partly cloudy sky"}
                ],
                "pop": 0.2,
            }
        ],
    }


@pytest.fixture
def patch_openweather_request(mock_openweather_response):
    """Patch requests.get for OpenWeatherMap API."""
    with patch("requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.json.return_value = mock_openweather_response
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        yield mock_get


# ==================== Combined Patches ====================
@pytest.fixture
def full_test_setup(client, patch_all_services, patch_openweather_request):
    """Complete test setup with all patches applied."""
    return {
        "client": client,
        "services": patch_all_services,
        "mock_weather": patch_openweather_request,
    }
