"""
Weather routes for the Tourism Guide Chatbot.

Integrates with OpenWeatherMap API for real-time weather and forecast data.
Formats weather information for chatbot display.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import requests
import logging
from datetime import datetime

from app.config import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/weather", tags=["weather"])

# OpenWeatherMap API base URL
OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"

settings = get_settings()


class WeatherCondition(BaseModel):
    """Current weather condition."""
    temperature: float
    feels_like: float
    humidity: int
    condition: str
    description: str
    wind_speed: float
    pressure: int


class ForecastDay(BaseModel):
    """Forecast data for a single day."""
    date: str
    avg_temp: float
    max_temp: float
    min_temp: float
    condition: str
    description: str
    precipitation_chance: int
    humidity: int


class WeatherResponse(BaseModel):
    """Complete weather response including current and forecast."""
    city: str
    country: str
    current: WeatherCondition
    forecast: List[ForecastDay]
    status: str
    error: Optional[str] = None


def format_weather_for_display(data: Dict[str, Any]) -> WeatherCondition:
    """
    Format current weather data from OpenWeatherMap API.
    
    Args:
        data: Raw weather data from API
        
    Returns:
        WeatherCondition object with formatted data
    """
    main = data.get("main", {})
    weather = data.get("weather", [{}])[0]
    wind = data.get("wind", {})
    
    return WeatherCondition(
        temperature=round(main.get("temp", 0), 1),
        feels_like=round(main.get("feels_like", 0), 1),
        humidity=main.get("humidity", 0),
        condition=weather.get("main", "Unknown"),
        description=weather.get("description", "").title(),
        wind_speed=round(wind.get("speed", 0), 1),
        pressure=main.get("pressure", 0)
    )


def format_forecast_for_display(forecast_data: List[Dict[str, Any]]) -> List[ForecastDay]:
    """
    Format forecast data from OpenWeatherMap API (3 days).
    
    Groups hourly forecast data by day and returns the first 3 unique days.
    
    Args:
        forecast_data: Raw forecast data from API
        
    Returns:
        List of ForecastDay objects (max 3 days)
    """
    daily_forecasts = {}
    
    for entry in forecast_data:
        # Get date from timestamp
        dt = datetime.fromtimestamp(entry.get("dt", 0))
        date_key = dt.strftime("%Y-%m-%d")
        
        if date_key not in daily_forecasts:
            daily_forecasts[date_key] = {
                "temps": [],
                "humidity": [],
                "pop": [],
                "conditions": []
            }
        
        main = entry.get("main", {})
        weather = entry.get("weather", [{}])[0]
        
        daily_forecasts[date_key]["temps"].append(main.get("temp", 0))
        daily_forecasts[date_key]["humidity"].append(main.get("humidity", 0))
        daily_forecasts[date_key]["pop"].append(entry.get("pop", 0) * 100)  # probability of precipitation
        
        if not daily_forecasts[date_key]["conditions"]:
            daily_forecasts[date_key]["conditions"].append({
                "main": weather.get("main", "Unknown"),
                "description": weather.get("description", "").title()
            })
    
    # Format into ForecastDay objects (limit to 3 days)
    forecast_list = []
    for i, (date, data) in enumerate(sorted(daily_forecasts.items())[:3]):
        if data["temps"]:
            forecast_list.append(
                ForecastDay(
                    date=date,
                    avg_temp=round(sum(data["temps"]) / len(data["temps"]), 1),
                    max_temp=round(max(data["temps"]), 1),
                    min_temp=round(min(data["temps"]), 1),
                    condition=data["conditions"][0]["main"],
                    description=data["conditions"][0]["description"],
                    precipitation_chance=int(sum(data["pop"]) / len(data["pop"])),
                    humidity=int(sum(data["humidity"]) / len(data["humidity"]))
                )
            )
    
    return forecast_list


def get_weather_from_api(city: str) -> tuple[Dict[str, Any], Optional[str]]:
    """
    Fetch weather data from OpenWeatherMap API.
    
    Args:
        city: City name to fetch weather for
        
    Returns:
        Tuple of (weather_data, error_message). One will be None.
    """
    if not settings.openweather_api_key:
        return None, "OpenWeatherMap API key not configured. Set OPENWEATHER_API_KEY in .env"
    
    try:
        # Get current weather
        current_url = f"{OPENWEATHER_BASE_URL}/weather"
        current_params = {
            "q": city,
            "appid": settings.openweather_api_key,
            "units": "metric"  # Use Celsius
        }
        
        current_response = requests.get(current_url, params=current_params, timeout=5)
        current_response.raise_for_status()
        current_data = current_response.json()
        
        # Get forecast (5-day forecast, 3-hour intervals)
        forecast_url = f"{OPENWEATHER_BASE_URL}/forecast"
        forecast_params = {
            "q": city,
            "appid": settings.openweather_api_key,
            "units": "metric"
        }
        
        forecast_response = requests.get(forecast_url, params=forecast_params, timeout=5)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        
        return {
            "current": current_data,
            "forecast": forecast_data.get("list", [])
        }, None
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return None, f"City '{city}' not found. Please check the spelling."
        elif e.response.status_code == 401:
            return None, "Invalid OpenWeatherMap API key."
        else:
            return None, f"OpenWeatherMap API error: {e}"
    except requests.exceptions.RequestException as e:
        logger.error(f"Error calling OpenWeatherMap API: {e}")
        return None, "Failed to fetch weather data. Please try again later."
    except Exception as e:
        logger.error(f"Unexpected error in get_weather_from_api: {e}")
        return None, "An unexpected error occurred while fetching weather data."


@router.get("/current/{city}", response_model=WeatherResponse)
async def get_current_weather(city: str):
    """
    Get current weather for a city.
    
    Args:
        city: City name (e.g., "Paris", "New York", "Tokyo")
        
    Returns:
        WeatherResponse with current conditions and 3-day forecast
    """
    data, error = get_weather_from_api(city)
    
    if error:
        raise HTTPException(status_code=400, detail=error)
    
    try:
        current_data = data["current"]
        forecast_data = data["forecast"]
        
        current = format_weather_for_display(current_data)
        forecast = format_forecast_for_display(forecast_data)
        
        return WeatherResponse(
            city=current_data.get("name", "Unknown"),
            country=current_data.get("sys", {}).get("country", ""),
            current=current,
            forecast=forecast,
            status="success"
        )
    except Exception as e:
        logger.error(f"Error formatting weather data: {e}")
        raise HTTPException(status_code=500, detail="Error processing weather data")


@router.get("/search", response_model=Dict[str, Any])
async def search_weather(city: str):
    """
    Search for weather and return formatted string for chatbot.
    
    This endpoint returns weather data in a single formatted string,
    perfect for the chatbot to display to users.
    
    Args:
        city: City name to search for
        
    Returns:
        Formatted weather information as a dictionary with 'message' key
    """
    data, error = get_weather_from_api(city)
    
    if error:
        raise HTTPException(status_code=400, detail=error)
    
    try:
        current_data = data["current"]
        forecast_data = data["forecast"]
        
        current = format_weather_for_display(current_data)
        forecast = format_forecast_for_display(forecast_data)
        
        city_name = current_data.get("name", "Unknown")
        country = current_data.get("sys", {}).get("country", "")
        
        # Format message for chatbot display
        message = f"""
🌍 **Weather in {city_name}, {country}**

📊 **Current Conditions:**
• Temperature: {current.temperature}°C (feels like {current.feels_like}°C)
• Condition: {current.condition} - {current.description}
• Humidity: {current.humidity}%
• Wind Speed: {current.wind_speed} m/s
• Pressure: {current.pressure} hPa

📅 **3-Day Forecast:**
"""
        
        for i, day in enumerate(forecast, 1):
            message += f"""
Day {i} ({day.date}):
  • High: {day.max_temp}°C / Low: {day.min_temp}°C
  • Condition: {day.condition} - {day.description}
  • Humidity: {day.humidity}% | Precipitation chance: {day.precipitation_chance}%
"""
        
        return {
            "city": city_name,
            "country": country,
            "message": message.strip(),
            "current": current.dict(),
            "forecast": [day.dict() for day in forecast],
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Error formatting weather data: {e}")
        raise HTTPException(status_code=500, detail="Error processing weather data")


@router.get("/health")
async def weather_health():
    """Health check for weather service."""
    api_configured = bool(settings.openweather_api_key)
    return {
        "status": "healthy" if api_configured else "unconfigured",
        "service": "weather",
        "api_configured": api_configured,
        "message": "Weather API is ready" if api_configured else "OpenWeatherMap API key not configured"
    }
