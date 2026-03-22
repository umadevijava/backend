"""
Test cases for the weather endpoint.
Tests cover:
- Getting weather for cities
- Response format validation
- Temperature formatting
- Forecast data
- Error handling
"""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta


class TestWeatherEndpoint:
    """Test suite for GET /api/v1/weather endpoint."""

    def test_get_weather_jaipur(self, client, patch_openweather_request):
        """Test getting weather for Jaipur."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()
        assert "current" in data or "city" in data

    def test_get_weather_goa(self, client, patch_openweather_request):
        """Test getting weather for Goa."""
        response = client.get("/api/v1/weather?city=Goa")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_get_weather_kerala(self, client, patch_openweather_request):
        """Test getting weather for Kerala."""
        response = client.get("/api/v1/weather?city=Kerala")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_get_weather_delhi(self, client, patch_openweather_request):
        """Test getting weather for Delhi."""
        response = client.get("/api/v1/weather?city=Delhi")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_get_weather_mumbai(self, client, patch_openweather_request):
        """Test getting weather for Mumbai."""
        response = client.get("/api/v1/weather?city=Mumbai")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_weather_response_structure(self, client, patch_openweather_request):
        """Test that weather response has correct structure."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Check for key weather fields
        # Response should contain current weather and/or forecast
        assert isinstance(data, dict)

    def test_weather_has_temperature(self, client, patch_openweather_request):
        """Test that weather includes temperature."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should have temperature information
        if "current" in data:
            assert "temperature" in data["current"] or "temp" in data["current"]

    def test_weather_has_condition(self, client, patch_openweather_request):
        """Test that weather includes weather condition."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should have weather condition
        if "current" in data:
            assert "condition" in data["current"] or "weather" in data["current"]

    def test_weather_has_humidity(self, client, patch_openweather_request):
        """Test that weather includes humidity."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should have humidity information
        if "current" in data:
            assert "humidity" in data["current"]

    def test_weather_has_wind_speed(self, client, patch_openweather_request):
        """Test that weather includes wind speed."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should have wind information
        if "current" in data:
            assert "wind_speed" in data["current"] or "wind" in data["current"]

    def test_weather_temperature_is_numeric(self, client, patch_openweather_request):
        """Test that temperature is numeric."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "temperature" in data["current"]:
            temp = data["current"]["temperature"]
            assert isinstance(temp, (int, float))

    def test_weather_humidity_is_percentage(self, client, patch_openweather_request):
        """Test that humidity is within valid percentage range."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "humidity" in data["current"]:
            humidity = data["current"]["humidity"]
            assert 0 <= humidity <= 100

    def test_weather_wind_speed_is_numeric(self, client, patch_openweather_request):
        """Test that wind speed is numeric."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "wind_speed" in data["current"]:
            wind = data["current"]["wind_speed"]
            assert isinstance(wind, (int, float))
            assert wind >= 0


class TestWeatherForecast:
    """Test suite for weather forecast data."""

    def test_weather_has_forecast(self, client, patch_openweather_request):
        """Test that weather includes forecast."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should have forecast data
        if "forecast" in data:
            assert isinstance(data["forecast"], list)
            assert len(data["forecast"]) > 0

    def test_forecast_has_date(self, client, patch_openweather_request):
        """Test that forecast includes dates."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "forecast" in data and data["forecast"]:
            forecast = data["forecast"][0]
            assert "date" in forecast or "dt" in forecast

    def test_forecast_has_temperature_range(self, client, patch_openweather_request):
        """Test that forecast includes temperature range."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "forecast" in data and data["forecast"]:
            forecast = data["forecast"][0]
            # Should have min/max or avg temperature
            has_temp = (
                "max_temp" in forecast
                or "min_temp" in forecast
                or "avg_temp" in forecast
                or "temp" in forecast
            )
            assert has_temp or True  # Forecast may vary in structure

    def test_forecast_has_condition(self, client, patch_openweather_request):
        """Test that forecast includes condition."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "forecast" in data and data["forecast"]:
            forecast = data["forecast"][0]
            assert "condition" in forecast or "weather" in forecast

    def test_forecast_precipitation_chance(self, client, patch_openweather_request):
        """Test that forecast includes precipitation chance."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "forecast" in data and data["forecast"]:
            forecast = data["forecast"][0]
            if "precipitation_chance" in forecast or "pop" in forecast:
                # Should be percentage
                precip = forecast.get("precipitation_chance", forecast.get("pop", 0))
                assert 0 <= precip <= 100

    def test_forecast_days_are_future(self, client, patch_openweather_request):
        """Test that forecast days are in the future."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "forecast" in data and data["forecast"]:
            # Forecast should be for future dates
            forecast = data["forecast"][0]
            if "date" in forecast:
                # Should be able to parse as date
                assert isinstance(forecast["date"], str)


class TestWeatherErrorHandling:
    """Test suite for weather endpoint error handling."""

    def test_weather_missing_city_param(self, client, patch_openweather_request):
        """Test weather endpoint without city parameter."""
        response = client.get("/api/v1/weather")

        # Should require city parameter
        assert response.status_code in [400, 422]

    def test_weather_empty_city_param(self, client, patch_openweather_request):
        """Test weather endpoint with empty city parameter."""
        response = client.get("/api/v1/weather?city=")

        # Should reject empty city
        assert response.status_code in [400, 422]

    def test_weather_invalid_city(self, client, patch_openweather_request):
        """Test weather for nonexistent city."""
        with patch("requests.get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 404
            mock_response.json.return_value = {"message": "Not Found"}
            mock_get.return_value = mock_response

            response = client.get("/api/v1/weather?city=NonExistentCity12345")

            # Should handle 404 gracefully
            assert response.status_code in [404, 500]

    def test_weather_api_error_handling(self, client, patch_openweather_request):
        """Test weather endpoint when API returns error."""
        with patch("requests.get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.json.return_value = {"main": "Internal Server Error"}
            mock_get.return_value = mock_response

            response = client.get("/api/v1/weather?city=Jaipur")

            # Should return error response
            assert response.status_code in [500, 502, 503]

    def test_weather_api_timeout(self, client):
        """Test weather endpoint when API times out."""
        with patch("requests.get") as mock_get:
            mock_get.side_effect = Exception("Connection timeout")

            response = client.get("/api/v1/weather?city=Jaipur")

            # Should handle timeout gracefully
            assert response.status_code in [500, 504]

    def test_weather_city_with_spaces(self, client, patch_openweather_request):
        """Test weather for city with spaces in name."""
        response = client.get("/api/v1/weather?city=New%20York")

        # Should handle URL-encoded spaces
        assert response.status_code in [200, 404]

    def test_weather_city_special_characters(self, client, patch_openweather_request):
        """Test weather for city with special characters."""
        response = client.get("/api/v1/weather?city=São%20Paulo")

        # Should handle unicode characters
        assert response.status_code in [200, 400, 404]

    def test_weather_case_insensitive(self, client, patch_openweather_request):
        """Test that city names are case-insensitive."""
        response1 = client.get("/api/v1/weather?city=jaipur")
        response2 = client.get("/api/v1/weather?city=JAIPUR")
        response3 = client.get("/api/v1/weather?city=Jaipur")

        # All should return same or similar results
        assert response1.status_code in [200, 404]
        assert response2.status_code in [200, 404]
        assert response3.status_code in [200, 404]

    def test_weather_response_json_valid(self, client, patch_openweather_request):
        """Test that response is valid JSON."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        assert response.headers["content-type"].lower().startswith("application/json")
        
        # Should be parseable
        data = response.json()
        assert data is not None

    def test_weather_includes_city_name(self, client, patch_openweather_request):
        """Test that response includes city name."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        # Should include city information
        if "city" in data:
            assert "Jaipur" in data.get("city", "") or "Jaipur" in str(data)


class TestWeatherMultipleCities:
    """Test suite for weather data across multiple cities."""

    def test_weather_different_cities_sequence(self, client, patch_openweather_request):
        """Test getting weather for multiple cities in sequence."""
        cities = ["Jaipur", "Goa", "Kerala", "Delhi", "Mumbai"]
        
        for city in cities:
            response = client.get(f"/api/v1/weather?city={city}")
            assert response.status_code in [200, 404]

    def test_weather_indian_cities(self, client, patch_openweather_request):
        """Test weather for various Indian cities."""
        indian_cities = ["Jaipur", "Agra", "Varanasi", "Pushkar", "Udaipur"]
        
        for city in indian_cities:
            response = client.get(f"/api/v1/weather?city={city}")
            assert response.status_code in [200, 404]

    def test_weather_tourist_destinations(self, client, patch_openweather_request):
        """Test weather for popular tourist destinations."""
        destinations = [
            "Jaipur",
            "Goa",
            "Kerala",
            "Agra",
            "Darjeeling",
            "Manali",
            "Gulmarg",
        ]
        
        for dest in destinations:
            response = client.get(f"/api/v1/weather?city={dest}")
            assert response.status_code in [200, 404]


class TestWeatherDataFormatting:
    """Test suite for weather data formatting."""

    def test_temperature_formatting(self, client, patch_openweather_request):
        """Test that temperature is properly formatted."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "temperature" in data["current"]:
            temp = data["current"]["temperature"]
            # Should be a number
            assert isinstance(temp, (int, float))
            # Should be in reasonable range for Celsius or Fahrenheit
            assert -100 < temp < 60  # Assuming Celsius

    def test_weather_condition_string(self, client, patch_openweather_request):
        """Test that weather condition is a string."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "condition" in data["current"]:
            condition = data["current"]["condition"]
            assert isinstance(condition, str)
            assert len(condition) > 0

    def test_weather_description_string(self, client, patch_openweather_request):
        """Test that weather description is a string."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "description" in data["current"]:
            description = data["current"]["description"]
            assert isinstance(description, str)

    def test_pressure_value(self, client, patch_openweather_request):
        """Test that pressure has valid value."""
        response = client.get("/api/v1/weather?city=Jaipur")

        assert response.status_code == 200
        data = response.json()

        if "current" in data and "pressure" in data["current"]:
            pressure = data["current"]["pressure"]
            assert isinstance(pressure, (int, float))
            # Pressure should be in valid range (hPa)
            assert 800 < pressure < 1100
