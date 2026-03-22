# Weather API Testing Guide

## Pre-Testing Checklist

- [ ] Backend installed: `pip install -r requirements.txt`
- [ ] OpenWeatherMap API key obtained from https://openweathermap.org/api
- [ ] `.env` file contains: `OPENWEATHER_API_KEY=your_key`
- [ ] Backend started: `python main.py`
- [ ] Backend running on: http://localhost:8000

---

## Test 1: Health Check

Verify the weather service is configured and ready.

### Command
```bash
curl -X GET "http://localhost:8000/api/v1/weather/health"
```

### Expected Output
```json
{
  "status": "healthy",
  "service": "weather",
  "api_configured": true,
  "message": "Weather API is ready"
}
```

### What This Tests
- ✓ Service is running
- ✓ API key is configured in `.env`
- ✓ OpenWeatherMap API is accessible

### If It Fails

**Error:** `"api_configured": false`
```json
{
  "status": "unconfigured",
  "api_configured": false,
  "message": "OpenWeatherMap API key not configured"
}
```

**Solution:** 
1. Add `OPENWEATHER_API_KEY=your_key` to `backend/.env`
2. Restart backend: `python main.py`

---

## Test 2: Get Current Weather (Structured)

Fetch current weather and 3-day forecast in JSON format.

### Command
```bash
curl -X GET "http://localhost:8000/api/v1/weather/current/Paris" \
  -H "Content-Type: application/json"
```

### Expected Output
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
  "status": "success",
  "error": null
}
```

### What This Tests
- ✓ API calls OpenWeatherMap successfully
- ✓ Current weather data is formatted correctly
- ✓ 3-day forecast is included (limited to 3 days, not 5)
- ✓ All fields are present and in correct format

### Validation Points

**Current Section:**
- Temperature: Should be reasonable (-50 to +50°C)
- Feels like: Should be close to temperature
- Humidity: Should be 0-100
- Condition: One word (Sunny, Cloudy, Rainy, etc.)
- Description: Full description (Clear Sky, Overcast Clouds, etc.)
- Wind speed: In m/s (0-30 typical)
- Pressure: In hPa (950-1050 typical)

**Forecast Section:**
- Should have exactly 3 days
- Dates should be sequential
- Max temp > min temp for each day
- Precipitation chance: 0-100
- All fields match current section format

### If It Fails

**Error: City Not Found**
```json
{
  "detail": "City 'InvalidCity' not found. Please check the spelling."
}
```

**Solution:** Use correct spelling:
- ✓ Use English names (Paris, not Français)
- ✓ Check spelling carefully
- ✓ Try major cities first (London, Tokyo, New York)

**Error: API Key Invalid**
```json
{
  "detail": "Invalid OpenWeatherMap API key."
}
```

**Solution:**
1. Verify your API key at https://openweathermap.org/api
2. Make sure you copied the entire key
3. Update `.env` file
4. Restart backend

**Error: Request Timeout**
```
Connection timeout or refused
```

**Solution:**
1. Verify backend is running: `python main.py`
2. Check URL is correct
3. Check internet connection
4. Try a different city

---

## Test 3: Search Weather (Chatbot Format)

Get weather formatted nicely for displaying in the chatbot.

### Command
```bash
curl -X GET "http://localhost:8000/api/v1/weather/search?city=London" \
  -H "Content-Type: application/json"
```

### Expected Output
```json
{
  "city": "London",
  "country": "GB",
  "message": "🌍 **Weather in London, GB**\n\n📊 **Current Conditions:**\n• Temperature: 12.3°C (feels like 11.0°C)\n• Condition: Rainy - Light Rain\n• Humidity: 82%\n• Wind Speed: 4.2 m/s\n• Pressure: 1010 hPa\n\n📅 **3-Day Forecast:**\n\nDay 1 (2025-03-02):\n  • High: 14.5°C / Low: 10.2°C\n  • Condition: Rainy - Light Rain\n  • Humidity: 80% | Precipitation chance: 70%\n\nDay 2 (2025-03-03):\n  • High: 16.0°C / Low: 11.5°C\n  • Condition: Cloudy - Overcast Clouds\n  • Humidity: 75% | Precipitation chance: 35%\n\nDay 3 (2025-03-04):\n  • High: 17.5°C / Low: 12.0°C\n  • Condition: Sunny - Clear Sky\n  • Humidity: 65% | Precipitation chance: 10%",
  "current": { /* same structure as Test 2 */ },
  "forecast": [ /* same structure as Test 2 */ ],
  "status": "success"
}
```

### What This Tests
- ✓ Formatted message includes emoji
- ✓ Text is markdown compatible
- ✓ Message includes all weather info
- ✓ Structured data is still available

### Display the Message in Terminal

```bash
# Extract just the message field
curl -s "http://localhost:8000/api/v1/weather/search?city=Paris" \
  | python -c "import sys, json; print(json.load(sys.stdin)['message'])"

# Output includes proper formatting with emoji
```

### If It Fails

See **Test 2** troubleshooting - same causes and solutions.

---

## Test 4: Multiple Cities

Test fetching weather for different cities to verify robustness.

### Commands
```bash
# European cities
curl "http://localhost:8000/api/v1/weather/current/London"
curl "http://localhost:8000/api/v1/weather/current/Paris"
curl "http://localhost:8000/api/v1/weather/current/Madrid"
curl "http://localhost:8000/api/v1/weather/current/Rome"
curl "http://localhost:8000/api/v1/weather/current/Berlin"

# Asian cities
curl "http://localhost:8000/api/v1/weather/current/Tokyo"
curl "http://localhost:8000/api/v1/weather/current/Bangkok"
curl "http://localhost:8000/api/v1/weather/current/Dubai"

# American cities
curl "http://localhost:8000/api/v1/weather/current/NewYork"
curl "http://localhost:8000/api/v1/weather/current/LosAngeles"
curl "http://localhost:8000/api/v1/weather/current/Toronto"
```

### Verification

All should return valid JSON with:
- ✓ City name populated correctly
- ✓ Country code present (FR, GB, JP, etc.)
- ✓ Current weather with all fields
- ✓ Exactly 3 forecast days
- ✓ Status: "success"

---

## Test 5: Error Handling

Test how the API handles errors gracefully.

### Test 5a: Invalid City

```bash
curl "http://localhost:8000/api/v1/weather/current/XyzInvalidCity123"
```

**Expected:**
```json
{
  "detail": "City 'XyzInvalidCity123' not found. Please check the spelling."
}
```

**HTTP Status:** 400 Bad Request

---

### Test 5b: Special Characters in City

```bash
curl "http://localhost:8000/api/v1/weather/current/M%FCnchen"  # München properly encoded
```

**Expected:**
```json
{
  "detail": "City 'München' not found. Please check the spelling."
}
```

**Note:** Use English city names: "Munich" instead of "München"

---

### Test 5c: Empty City Name

```bash
curl "http://localhost:8000/api/v1/weather/current/ "
```

**Expected:**
- 404 error (path not valid)

---

## Test 6: Response Time

Measure how fast the API responds.

### Command
```bash
for i in {1..5}; do
  echo "Request $i:"
  time curl -s "http://localhost:8000/api/v1/weather/current/Paris" > /dev/null
  echo ""
done
```

### Expected Times

On typical internet connection:
- First request: 1-2 seconds
- Subsequent requests: 800ms - 1.5 seconds
- Response size: ~2KB JSON

### Benchmark Results

| Metric | Value |
|--------|-------|
| Avg Response Time | 1-1.5s |
| Fastest | 800ms |
| Slowest | 2.5s |
| Data Size | ~2KB |
| API Calls | 2 (current + forecast) |

---

## Test 7: Browser Testing

Test the API directly from a browser.

### Test 7a: Try in Browser Address Bar

**Health Check:**
```
http://localhost:8000/api/v1/weather/health
```

**Get Weather:**
```
http://localhost:8000/api/v1/weather/current/Paris
```

**Search Weather:**
```
http://localhost:8000/api/v1/weather/search?city=Tokyo
```

### Expected Behavior
- Browser displays JSON response
- JSON is formatted and readable
- Status should be 200 OK

---

## Test 8: Swagger UI Testing

Test using the automatically generated Swagger documentation.

### Access Swagger UI
```
http://localhost:8000/docs
```

### Steps
1. Open http://localhost:8000/docs in browser
2. Find "weather" section
3. Expand `/api/v1/weather/current/{city}`
4. Click "Try it out"
5. Enter city name in `{city}` field
6. Click "Execute"
7. View response below

### Benefits
- Visual interface for testing
- Automatic request formatting
- Easy response inspection
- No command line needed

---

## Test 9: Python Testing Script

Create `test_weather.py` to automate testing:

```python
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1/weather"

def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data['api_configured'] == True
    print("✓ Health check passed")

def test_current_weather(city):
    """Test current weather endpoint."""
    print(f"\nTesting current weather for {city}...")
    response = requests.get(f"{BASE_URL}/current/{city}")
    assert response.status_code == 200
    data = response.json()
    
    # Validate structure
    assert 'city' in data
    assert 'country' in data
    assert 'current' in data
    assert 'forecast' in data
    assert len(data['forecast']) == 3
    
    # Validate current weather
    current = data['current']
    assert isinstance(current['temperature'], (int, float))
    assert 0 <= current['humidity'] <= 100
    assert isinstance(current['condition'], str)
    
    # Validate forecast
    for day in data['forecast']:
        assert 'date' in day
        assert day['max_temp'] >= day['min_temp']
        assert 0 <= day['precipitation_chance'] <= 100
    
    print(f"✓ {city}: {current['temperature']}°C {current['condition']}")

def test_search(city):
    """Test search endpoint."""
    print(f"\nTesting search for {city}...")
    response = requests.get(f"{BASE_URL}/search", params={'city': city})
    assert response.status_code == 200
    data = response.json()
    
    assert 'message' in data
    assert city.lower() in data['message'].lower() or data['city'].lower() == city.lower()
    assert '°C' in data['message']  # Should have temperature
    
    print(f"✓ Search message length: {len(data['message'])} chars")

def test_error_handling():
    """Test error handling."""
    print("\nTesting error handling...")
    response = requests.get(f"{BASE_URL}/current/InvalidCity123")
    assert response.status_code == 400
    data = response.json()
    assert 'detail' in data
    assert 'not found' in data['detail'].lower()
    print("✓ Error handling works correctly")

if __name__ == "__main__":
    try:
        print("="*50)
        print("Weather API Test Suite")
        print("="*50)
        
        test_health()
        
        cities = ['Paris', 'London', 'Tokyo', 'NewYork', 'Sydney']
        for city in cities:
            test_current_weather(city)
            test_search(city)
        
        test_error_handling()
        
        print("\n" + "="*50)
        print("✓ All tests passed!")
        print("="*50)
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
```

### Run Tests

```bash
# Install requests if needed
pip install requests

# Run test suite
python test_weather.py
```

### Expected Output

```
==================================================
Weather API Test Suite
==================================================
Testing health endpoint...
✓ Health check passed

Testing current weather for Paris...
✓ Paris: 15.5°C Cloudy
Testing search for Paris...
✓ Search message length: 520 chars
...
==================================================
✓ All tests passed!
==================================================
```

---

## Test 10: Rate Limiting Test

Test how many requests you can make per minute.

### Command
```bash
#!/bin/bash

# Make 65 requests in quick succession (exceeds 60/min limit)
echo "Testing rate limit (60 req/min)..."

for i in {1..65}; do
  response=$(curl -s -o /dev/null -w "%{http_code}" \
    "http://localhost:8000/api/v1/weather/current/Paris")
  
  if [ "$response" != "200" ]; then
    echo "Request $i: Rate limited (HTTP $response)"
  else
    echo "Request $i: OK"
  fi
  
  # Small delay to spread requests
  sleep 0.05
done
```

### Expected Behavior
- First 60 requests: HTTP 200
- Requests 61-65: HTTP 429 (Too Many Requests)
- After 1 minute: HTTP 200 again

### Note
Free tier has 60 requests/minute limit from OpenWeatherMap.

---

## Full Test Checklist

- [ ] Test 1: Health check passes
- [ ] Test 2: Current weather returns valid JSON
- [ ] Test 3: Forecast has exactly 3 days
- [ ] Test 4: Search endpoint returns formatted string
- [ ] Test 5: Invalid city returns error
- [ ] Test 6: Response time < 2 seconds
- [ ] Test 7: Browser displays JSON correctly
- [ ] Test 8: Swagger UI shows all endpoints
- [ ] Test 9: Python test script passes all tests
- [ ] Test 10: Rate limiting works (429 on excess)

---

## Common Test Issues & Solutions

| Issue | Solution |
|-------|----------|
| Connection refused | Start backend: `python main.py` |
| Invalid API key | Get key from https://openweathermap.org/api |
| City not found | Use English name, check spelling |
| Response timeout | Check internet, try different city |
| Slow response | Normal (1-2s), depends on network |
| 429 Too Many | Wait 1 minute, reduce request frequency |

---

## Next: Integration Testing

Once all unit tests pass:

1. ✅ **Backend Tests:** All above tests passing
2. → **Frontend Integration:** React component fetches weather
3. → **Chat Integration:** Weather queries in chatbot
4. → **End-to-End:** User asks for weather, sees result

---

**All tests passing means the Weather API is production-ready! 🎉**
