# Weather API Integration Guide

## Overview

The Tourism Guide Chatbot now includes a **Weather API** that provides real-time weather data and 3-day forecasts for any city worldwide. This feature integrates with the free **OpenWeatherMap API** to deliver accurate weather information perfect for travel planning.

---

## Quick Start (5 minutes)

### Step 1: Get OpenWeatherMap API Key

1. Visit [https://openweathermap.org/api](https://openweathermap.org/api)
2. Click **"Sign Up"** and create a free account
3. After signing up, go to **Account → API Keys**
4. Copy your **API Key** (starting with letters, ~32 characters)

### Step 2: Configure .env File

Edit `backend/.env` and add your API key:

```bash
# OpenWeatherMap API Configuration
OPENWEATHER_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual OpenWeatherMap API key.

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

The `requests==2.31.0` library has been added for API calls.

### Step 4: Start the Backend

```bash
python main.py
```

If running on Windows, you can also use:
```bash
py main.py
```

### Step 5: Test the Weather Endpoint

#### Using cURL:

```bash
curl "http://localhost:8000/api/v1/weather/current/Paris"
```

#### Using Python:

```python
import requests

response = requests.get("http://localhost:8000/api/v1/weather/current/Paris")
print(response.json())
```

#### Using JavaScript/Frontend:

```javascript
const city = "Paris";
const response = await fetch(`http://localhost:8000/api/v1/weather/current/${city}`);
const data = await response.json();
console.log(data);
```

---

## API Endpoints

### 1. Get Current Weather + 3-Day Forecast

**Endpoint:** `GET /api/v1/weather/current/{city}`

**Parameters:**
- `city` (path): City name (e.g., "Paris", "New York", "Tokyo")

**Response Example:**

```json
{
  "city": "Paris",
  "country": "FR",
  "current": {
    "temperature": 15.5,
    "feels_like": 14.2,
    "humidity": 72,
    "condition": "Cloudy",
    "description": "Overcast Clouds",
    "wind_speed": 3.5,
    "pressure": 1013
  },
  "forecast": [
    {
      "date": "2025-03-02",
      "avg_temp": 16.0,
      "max_temp": 18.5,
      "min_temp": 13.2,
      "condition": "Cloudy",
      "description": "Overcast Clouds",
      "precipitation_chance": 20,
      "humidity": 70
    },
    {
      "date": "2025-03-03",
      "avg_temp": 14.5,
      "max_temp": 16.8,
      "min_temp": 12.1,
      "condition": "Rainy",
      "description": "Light Rain",
      "precipitation_chance": 65,
      "humidity": 85
    },
    {
      "date": "2025-03-04",
      "avg_temp": 17.2,
      "max_temp": 19.5,
      "min_temp": 15.0,
      "condition": "Sunny",
      "description": "Clear Sky",
      "precipitation_chance": 5,
      "humidity": 60
    }
  ],
  "status": "success"
}
```

**Using the Current Endpoint:**
- Returns structured JSON ideal for frontend applications
- Perfect for displaying weather cards and graphs
- Includes all meteorological data (wind, pressure, etc.)

---

### 2. Search Weather (Chatbot-Friendly Format)

**Endpoint:** `GET /api/v1/weather/search?city={city}`

**Parameters:**
- `city` (query): City name to search for

**Response Example:**

```json
{
  "city": "Paris",
  "country": "FR",
  "message": "🌍 **Weather in Paris, FR**\n\n📊 **Current Conditions:**\n• Temperature: 15.5°C (feels like 14.2°C)\n• Condition: Cloudy - Overcast Clouds\n• Humidity: 72%\n• Wind Speed: 3.5 m/s\n• Pressure: 1013 hPa\n\n📅 **3-Day Forecast:**\n\nDay 1 (2025-03-02):\n  • High: 18.5°C / Low: 13.2°C\n  • Condition: Cloudy - Overcast Clouds\n  • Humidity: 70% | Precipitation chance: 20%\n\nDay 2 (2025-03-03):\n  • High: 16.8°C / Low: 12.1°C\n  • Condition: Rainy - Light Rain\n  • Humidity: 85% | Precipitation chance: 65%\n\nDay 3 (2025-03-04):\n  • High: 19.5°C / Low: 15.0°C\n  • Condition: Sunny - Clear Sky\n  • Humidity: 60% | Precipitation chance: 5%",
  "current": {
    "temperature": 15.5,
    "feels_like": 14.2,
    "humidity": 72,
    "condition": "Cloudy",
    "description": "Overcast Clouds",
    "wind_speed": 3.5,
    "pressure": 1013
  },
  "forecast": [...],
  "status": "success"
}
```

**Using the Search Endpoint:**
- Returns pre-formatted message perfect for chatbot display
- Includes emoji and markdown formatting
- Great for directly sending to users via chat interface
- Also includes structured data for programmatic use

---

### 3. Health Check

**Endpoint:** `GET /api/v1/weather/health`

**Response:**

```json
{
  "status": "healthy",
  "service": "weather",
  "api_configured": true,
  "message": "Weather API is ready"
}
```

**Use Case:** Check if the weather API is properly configured and ready to use.

---

## Error Handling

The API handles common errors gracefully:

### City Not Found (404)

**Request:**
```bash
curl "http://localhost:8000/api/v1/weather/current/InvalidCity123"
```

**Response:**
```json
{
  "detail": "City 'InvalidCity123' not found. Please check the spelling."
}
```

### Missing API Key

**Response:**
```json
{
  "detail": "OpenWeatherMap API key not configured. Set OPENWEATHER_API_KEY in .env"
}
```

**Solution:** Add your API key to the `.env` file and restart the backend.

### API Key Invalid (401)

**Response:**
```json
{
  "detail": "Invalid OpenWeatherMap API key."
}
```

**Solution:** Verify your API key at [https://openweathermap.org/api](https://openweathermap.org/api).

### Network Error

**Response:**
```json
{
  "detail": "Failed to fetch weather data. Please try again later."
}
```

**Solution:** Check your internet connection and try again.

---

## Frontend Integration Examples

### React Component Example

```javascript
import React, { useState, useEffect } from 'react';
import axios from 'axios';

function WeatherWidget({ initialCity = 'Paris' }) {
  const [weather, setWeather] = useState(null);
  const [city, setCity] = useState(initialCity);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchWeather = async (cityName) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(
        `http://localhost:8000/api/v1/weather/search?city=${cityName}`
      );
      setWeather(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch weather');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWeather(city);
  }, []);

  return (
    <div className="weather-widget">
      <input 
        type="text" 
        value={city} 
        onChange={(e) => setCity(e.target.value)}
        placeholder="Enter city name"
      />
      <button onClick={() => fetchWeather(city)}>Search</button>

      {loading && <p>Loading weather...</p>}
      {error && <p className="error">{error}</p>}
      {weather && (
        <div>
          <h2>{weather.city}, {weather.country}</h2>
          <p>{weather.current.temperature}°C - {weather.current.condition}</p>
          <div className="forecast">
            {weather.forecast.map((day) => (
              <div key={day.date} className="forecast-day">
                <h4>{day.date}</h4>
                <p>{day.max_temp}°C / {day.min_temp}°C</p>
                <p>{day.condition}</p>
                <p>💧 {day.precipitation_chance}%</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default WeatherWidget;
```

### Display in Chat Messages

```javascript
// In your chat component
async function handleWeatherQuery(city) {
  try {
    const response = await axios.get(
      `http://localhost:8000/api/v1/weather/search?city=${city}`
    );
    
    // Send the formatted message to chat
    const weatherMessage = response.data.message;
    
    // Add to messages
    setMessages([
      ...messages,
      {
        id: Date.now(),
        text: weatherMessage,
        sender: 'assistant',
        timestamp: new Date()
      }
    ]);
  } catch (error) {
    console.error('Weather fetch failed:', error);
  }
}
```

---

## Integrating Weather into the Chatbot

### Method 1: Direct API Calls

Modify your chat handler to detect weather queries:

```javascript
if (userMessage.includes('weather') || userMessage.includes('forecast')) {
  const cityMatch = userMessage.match(/(?:in|for)\s+(\w+)/i);
  if (cityMatch) {
    const city = cityMatch[1];
    const weatherResponse = await fetch(
      `http://localhost:8000/api/v1/weather/search?city=${city}`
    );
    const weatherData = await weatherResponse.json();
    displayChatMessage(weatherData.message, 'assistant');
  }
}
```

### Method 2: Let the Groq Chatbot Handle It

The Groq LLaMA 3 system prompt mentions "Weather and climate information". You can enhance it to include weather data:

```python
# In the chatbot's system prompt, add:
system_prompt = """
When a user asks about weather:
1. Ask for the city name if not provided
2. Provide current conditions and a 3-day forecast
3. Give travel recommendations based on weather
"""
```

---

## Data Format Details

### Temperature Values
- **Format:** Celsius (default)
- **Range:** -50 to +50°C typical
- **Precision:** 1 decimal place

### Humidity
- **Format:** Percentage (0-100)
- **Meaning:** Higher = more moisture in air

### Wind Speed
- **Format:** Meters per second (m/s)
- **Conversion:** m/s × 3.6 = km/h

### Precipitation Chance
- **Format:** Percentage (0-100)
- **Meaning:** Probability of rain in next 3 hours (for forecast)

### Weather Conditions
Common values:
- `Sunny`, `Clear`
- `Cloudy`, `Overcast`
- `Rainy`, `Light Rain`, `Heavy Rain`
- `Snowy`, `Thunderstorm`
- `Foggy`, `Drizzle`

---

## Testing Checklist

- [ ] Created OpenWeatherMap account
- [ ] Copied API key to `.env` file
- [ ] Installed dependencies: `pip install -r requirements.txt`
- [ ] Backend started without errors
- [ ] Health check passes: `curl http://localhost:8000/api/v1/weather/health`
- [ ] Current endpoint works: `curl http://localhost:8000/api/v1/weather/current/Paris`
- [ ] Search endpoint works: `curl "http://localhost:8000/api/v1/weather/search?city=London"`
- [ ] Frontend fetches weather data successfully
- [ ] Weather messages display correctly in chat

---

## Troubleshooting

### Issue: "API key not configured"

**Solution:** Add your OpenWeatherMap API key to `.env`:
```bash
OPENWEATHER_API_KEY=your_actual_key_here
```

Then restart the backend.

---

### Issue: "City not found"

**Possible Causes:**
- Misspelled city name
- Using non-English city name
- City doesn't exist

**Solutions:**
- Check spelling carefully
- Use English names (e.g., "Munich" not "München")
- Try the city code (e.g., "CDG" for Paris airports)

---

### Issue: 429 "Too Many Requests"

**Cause:** Exceeded free tier rate limit (60 calls/minute)

**Solutions:**
- Reduce request frequency
- Implement caching for repeated cities
- Upgrade to a paid plan

---

### Issue: "Failed to fetch weather data"

**Possible Causes:**
- Internet connection issue
- OpenWeatherMap API down
- CORS issue from frontend

**Solutions:**
- Check internet connection
- Try again after a few seconds
- Ensure backend CORS is configured correctly

---

## Performance Optimization

### Implement Caching

Store weather data temporarily to avoid repeated API calls:

```python
from datetime import datetime, timedelta

weather_cache = {}

async def get_cached_weather(city):
    """Get weather from cache if fresh, otherwise fetch from API."""
    if city in weather_cache:
        cache_entry = weather_cache[city]
        if datetime.now() - cache_entry['timestamp'] < timedelta(minutes=10):
            return cache_entry['data']
    
    # Fetch fresh data
    data = get_weather_from_api(city)
    weather_cache[city] = {
        'data': data,
        'timestamp': datetime.now()
    }
    return data
```

### Batch Requests

If showing weather for multiple cities:

```python
async def get_multiple_weather(cities: List[str]):
    """Fetch weather for multiple cities."""
    import asyncio
    tasks = [get_weather_from_api(city) for city in cities]
    results = await asyncio.gather(*tasks)
    return results
```

---

## API Limits & Rate Limiting

**Free Tier Limits:**
- 60 calls per minute
- 1,000 calls per day
- Data update frequency: Every 10 minutes

**Paid Tiers:** Available at [openweathermap.org/pricing](https://openweathermap.org/pricing)

---

## Next Steps

1. ✅ Add weather API to backend
2. ✅ Configure OpenWeatherMap API key
3. → **Integrate weather into React frontend**
4. → **Add weather-aware chatbot responses**
5. → **Create weather-based trip recommendations**
6. → **Add location-based weather for itinerary**

---

## Reference Links

- **OpenWeatherMap API Docs:** https://openweathermap.org/api
- **API Cities:** https://openweathermap.org/find
- **Weather Codes:** https://openweathermap.org/weather-conditions
- **Sign Up:** https://openweathermap.org/users/register

---

## Support

For issues:
1. Check the **Troubleshooting** section above
2. Verify your API key is valid
3. Check backend logs for detailed errors
4. Test endpoint with cURL first before frontend

---

**Happy traveling! 🌍🌞**
