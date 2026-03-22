# Weather API Quick Reference

## Installation (2 minutes)

```bash
# 1. Get API key from https://openweathermap.org/api
# 2. Add to backend/.env
OPENWEATHER_API_KEY=your_key_here

# 3. Install dependencies
cd backend
pip install requests==2.31.0

# 4. Start backend
python main.py
```

---

## Endpoints Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/weather/current/{city}` | GET | Get current weather + 3-day forecast (JSON) |
| `/api/v1/weather/search?city={city}` | GET | Get weather formatted for chatbot display |
| `/api/v1/weather/health` | GET | Check if weather API is ready |

---

## Usage Examples

### cURL

```bash
# Get weather for Paris
curl "http://localhost:8000/api/v1/weather/current/Paris"

# Search weather with formatting
curl "http://localhost:8000/api/v1/weather/search?city=Tokyo"

# Health check
curl "http://localhost:8000/api/v1/weather/health"
```

### Python

```python
import requests

# Current weather + forecast
response = requests.get("http://localhost:8000/api/v1/weather/current/London")
data = response.json()

print(f"City: {data['city']}")
print(f"Temp: {data['current']['temperature']}°C")
print(f"Condition: {data['current']['condition']}")

# 3-day forecast
for day in data['forecast']:
    print(f"{day['date']}: {day['max_temp']}°C / {day['min_temp']}°C")
```

### JavaScript/React

```javascript
// Fetch weather
async function getWeather(city) {
  const response = await fetch(
    `http://localhost:8000/api/v1/weather/current/${city}`
  );
  return await response.json();
}

// Use in React
const [weather, setWeather] = useState(null);

useEffect(() => {
  getWeather('Paris').then(setWeather);
}, []);

// Display
{weather && (
  <div>
    <h2>{weather.city}</h2>
    <p>{weather.current.temperature}°C</p>
    <p>{weather.current.condition}</p>
  </div>
)}
```

---

## Response Data Structure

### Current Weather Object
```json
{
  "temperature": 15.5,        // °C
  "feels_like": 14.2,         // °C
  "humidity": 72,             // % (0-100)
  "condition": "Cloudy",      // Main condition
  "description": "Overcast Clouds",  // Detailed
  "wind_speed": 3.5,          // m/s
  "pressure": 1013            // hPa
}
```

### Forecast Day Object
```json
{
  "date": "2025-03-02",
  "avg_temp": 16.0,           // °C
  "max_temp": 18.5,           // °C
  "min_temp": 13.2,           // °C
  "condition": "Cloudy",
  "description": "Overcast Clouds",
  "precipitation_chance": 20, // % (0-100)
  "humidity": 70              // % (0-100)
}
```

---

## Common Weather Conditions

| Type | Examples |
|------|----------|
| Clear | Sunny, Clear |
| Clouds | Cloudy, Overcast |
| Rain | Rainy, Light Rain, Heavy Rain, Drizzle |
| Snow | Snowy, Sleet |
| Storm | Thunderstorm |
| Other | Foggy, Mist, Haze |

---

## Error Codes

| Error | Cause | Solution |
|-------|-------|----------|
| City not found | Invalid city name | Check spelling, use English |
| API key invalid | Wrong/incomplete key | Verify at openweathermap.org |
| API not configured | Missing .env key | Add OPENWEATHER_API_KEY to .env |
| Too many requests | Rate limit exceeded | Wait or reduce frequency |

---

## Files Modified/Created

| File | Status | Change |
|------|--------|--------|
| `app/routes/weather.py` | ✨ NEW | Weather endpoints (3 endpoints) |
| `app/config.py` | ✏️ MODIFIED | Added `openweather_api_key` setting |
| `main.py` | ✏️ MODIFIED | Import and register weather router |
| `app/routes/__init__.py` | ✏️ MODIFIED | Export weather router |
| `requirements.txt` | ✏️ MODIFIED | Added `requests==2.31.0` |
| `.env.example` | ✏️ MODIFIED | Added OPENWEATHER_API_KEY example |
| `WEATHER_API_GUIDE.md` | ✨ NEW | Complete documentation |
| `WEATHER_API_QUICK_REFERENCE.md` | ✨ NEW | This file |

---

## Testing Commands

```bash
# 1. Check configuration
curl "http://localhost:8000/api/v1/weather/health"

# 2. Test with major city
curl "http://localhost:8000/api/v1/weather/current/London"

# 3. Test search format
curl "http://localhost:8000/api/v1/weather/search?city=Paris"

# 4. Test invalid city (error handling)
curl "http://localhost:8000/api/v1/weather/current/InvalidCity"

# 5. Check response time
time curl "http://localhost:8000/api/v1/weather/current/Tokyo"
```

---

## Integration with Chatbot

### Option 1: Call weather endpoint when user asks
```javascript
if (message.includes('weather') || message.includes('forecast')) {
  const city = extractCity(message);
  const weatherData = await fetch(`/api/v1/weather/search?city=${city}`);
  displayWeatherInChat(weatherData);
}
```

### Option 2: Include weather in Groq system prompt
```python
SYSTEM_PROMPT = """
You are a travel assistant. When asked about weather:
1. Use the weather API to get current conditions
2. Provide helpful travel recommendations
3. Suggest packing based on weather
"""
```

### Option 3: Show weather alongside destination cards
```javascript
// When user views a destination
const weather = await fetch(`/api/v1/weather/current/${destination.city}`);
displayWeatherWithDestination(destination, weather.data);
```

---

## API Rate Limits

**Free Tier:** 60 requests/minute, 1,000/day

**Optimization Tips:**
- Cache responses for 10 minutes
- Batch requests for multiple cities
- Avoid repeated calls for same city

---

## Documentation

- **Full Guide:** See `WEATHER_API_GUIDE.md` for complete documentation
- **This File:** Quick reference for developers
- **Endpoints:** Browse `/api/v1/docs` in browser or `/api/v1/redoc`

---

## Next Steps

1. ✅ Weather backend implemented
2. ✅ API endpoints ready
3. → Test with your OpenWeatherMap API key
4. → Integrate into React components
5. → Connect to chat interface
6. → Add weather-based recommendations

---

**Get your API key:** https://openweathermap.org/api
