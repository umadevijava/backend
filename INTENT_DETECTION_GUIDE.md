# Intent Detection & Intelligent Routing System

## Overview

This system enhances the chatbot with intelligent intent detection and routing:

1. **Intent Detection** - Identifies what the user is asking about
2. **Intelligent Routing** - Fetches relevant data from Supabase
3. **Response Formatting** - Uses Groq LLaMA 3 to create natural responses
4. **Fallback** - General LLM response for unclear intents

---

## Supported Intents

| Intent | Keywords | Data Source | Example |
|--------|----------|-------------|---------|
| **Destination** | info, about, describe, attractions, history | destinations, hotels, attractions | "Tell me about Taj Mahal" |
| **Hotel** | hotel, accommodation, stay, resort | hotels | "Where should I stay in Jaipur?" |
| **Restaurant** | food, restaurants, dining, cuisine | restaurants | "What are good restaurants in Goa?" |
| **Weather** | weather, climate, temperature, best time | destination metadata | "What's the weather like in Kerala?" |
| **Itinerary** | plan, itinerary, schedule, day trip | attractions, hotels, restaurants | "Create a 3-day plan for Goa" |
| **Transport** | travel, transport, train, bus, flight | destinations | "How to reach Darjeeling from Kolkata?" |
| **General** | Any unclear query | LLM only | Fallback to general response |

---

## Implementation Details

### Files Structure

```
app/services/
├── intent_detector.py          # Intent detection logic
├── tourism_router.py           # Routes to Supabase tables
├── response_formatter.py        # Formats responses with Groq
└── chatbot.py                  # Main chatbot orchestrator

app/routes/
└── chat.py                     # API endpoints
```

### Intent Detection Flow

```
User Input
    ↓
IntentDetector.detect_intent()
    ├─ Match keywords
    ├─ Extract entity (location name, etc.)
    ├─ Calculate confidence score
    └─ Return DetectedIntent

Output: DetectedIntent(intent, confidence, entity)
```

### Intent → Router Flow

```
DetectedIntent
    ↓
TourismRouter.route_and_fetch()
    ├─ DESTINATION → Fetch destinations + hotels + attractions
    ├─ HOTEL → Fetch hotels by destination
    ├─ RESTAURANT → Fetch restaurants by destination
    ├─ WEATHER → Fetch seasonal info + weather data
    ├─ ITINERARY → Fetch attractions + restaurants + hotels
    ├─ TRANSPORT → Fetch destinations + travel info
    └─ GENERAL → Return None (use pure LLM)

Output: TourismData(intent, query, entity, data, sources)
```

### Response Formatting Flow

```
TourismData + UserQuery
    ↓
ResponseFormatter.format_response()
    ├─ Create system prompt (intent-specific)
    ├─ Format data as context
    ├─ Call Groq API with context
    └─ Return formatted response

OR

No TourismData (General Query)
    ↓
ResponseFormatter._get_general_response()
    └─ Call Groq with just user query

Output: Natural language response string
```

---

## API Endpoints

### 1. Send Message with Intent Detection

```http
POST /api/v1/chat/message
Content-Type: application/json

{
  "text": "Tell me about Taj Mahal",
  "session_id": "optional-session-uuid"
}
```

**Response:**
```json
{
  "response": "The Taj Mahal is an iconic...",
  "status": "success",
  "session_id": "abc123",
  "message_count": 2,
  "intent": "destination_info",
  "confidence": 0.95
}
```

### 2. Detect Intent Only

```http
POST /api/v1/chat/detect-intent
Content-Type: application/json

{
  "text": "What hotels are in Jaipur?"
}
```

**Response:**
```json
{
  "intent": "hotel",
  "confidence": 0.89,
  "entity": "Jaipur",
  "raw_query": "What hotels are in Jaipur?"
}
```

### 3. Get Conversation History

```http
GET /api/v1/chat/session/{session_id}/history
```

### 4. Clear Session

```http
DELETE /api/v1/chat/session/{session_id}
```

### 5. Health Check

```http
GET /api/v1/chat/health
```

**Response:**
```json
{
  "status": "healthy",
  "groq_api_configured": true,
  "supabase_configured": true,
  "features": {
    "intent_detection": true,
    "tourism_routing": true,
    "llama3_formatting": true
  }
}
```

---

## Code Examples

### Python Backend Usage

```python
from app.services.chatbot import get_chatbot
import asyncio

async def example():
    chatbot = get_chatbot()
    
    # Single message processing
    response = await chatbot.process_message(
        "Tell me about Goa beaches"
    )
    print(response)

asyncio.run(example())
```

### Intent Detection Only

```python
from app.services.intent_detector import get_intent_detector

detector = get_intent_detector()

# Detect intent
intent = detector.detect_intent("What hotels in Jaipur?")
print(f"Intent: {intent.intent.value}")
print(f"Confidence: {intent.confidence:.2f}")
print(f"Entity: {intent.entity}")

# Get similar intents
similar = detector.get_similar_intents("Best restaurants in Goa", top_n=3)
for intent_type, score in similar:
    print(f"  {intent_type.value}: {score:.2f}")
```

### Manual Routing

```python
from app.services.intent_detector import get_intent_detector, IntentType
from app.services.tourism_router import get_tourism_router
from app.services.response_formatter import get_response_formatter
import asyncio

async def manual_routing():
    detector = get_intent_detector()
    router = get_tourism_router()
    formatter = get_response_formatter()
    
    # 1. Detect intent
    intent = detector.detect_intent("Best time to visit Kerala?")
    
    # 2. Fetch data
    tourism_data = await router.route_and_fetch(intent)
    
    # 3. Format response
    response = await formatter.format_response(
        tourism_data,
        "Best time to visit Kerala?"
    )
    
    print(response)

asyncio.run(manual_routing())
```

### JavaScript/Frontend Usage

```javascript
// Send message with intent detection
const response = await fetch('http://localhost:8000/api/v1/chat/message', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'Tell me about Taj Mahal',
    session_id: 'user-session-123'
  })
});

const data = await response.json();
console.log('Response:', data.response);
console.log('Intent:', data.intent);
console.log('Confidence:', data.confidence);

// Detect intent without getting full response
const intentResponse = await fetch('http://localhost:8000/api/v1/chat/detect-intent', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'What are the best restaurants in Goa?'
  })
});

const intent = await intentResponse.json();
console.log('Detected Intent:', intent.intent);
console.log('Entity:', intent.entity);
```

---

## cURL Examples

### Send Message
```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "What is the weather in Goa?",
    "session_id": "session123"
  }'
```

### Detect Intent
```bash
curl -X POST http://localhost:8000/api/v1/chat/detect-intent \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Best hotels in Jaipur"
  }'
```

### Get History
```bash
curl http://localhost:8000/api/v1/chat/session/session123/history
```

### Check Health
```bash
curl http://localhost:8000/api/v1/chat/health
```

---

## Intent Detection Keywords

### Destination
- tell me about, what is, describe
- attractions, sightseeing, landmarks
- history, heritage, architecture
- visit, visiting, destination

### Hotel
- hotel, accommodation, stay
- resort, inn, motel, hostel
- room, booking, reserve
- amenities, wifi, pool, spa

### Restaurant
- restaurant, food, dining, eat
- cuisine, dish, meal
- vegetarian, seafood, spicy
- cafe, bakery, dessert

### Weather
- weather, climate, temperature
- rain, forecast, season
- best time, when to visit
- degrees, celsius, humid

### Itinerary
- itinerary, plan, schedule
- trip, tour, vacation
- activities, things to do
- day trip, week long

### Transport
- transport, travel, transfer
- train, bus, car, flight
- driving, route, distance
- travel time, hours, km

---

## Confidence Scoring

Confidence is calculated based on keyword matches:
- **0.0 - 0.3**: Low confidence → GENERAL intent
- **0.3 - 0.6**: Medium confidence → Use with caution
- **0.6 - 0.8**: Good confidence → Recommended
- **0.8 - 1.0**: High confidence → Reliable

---

## Error Handling

All services gracefully handle errors:

```python
# Intent detection always returns something
intent = detector.detect_intent(user_input)
# Returns IntentType.GENERAL if unclear

# Routing returns None if no data found
tourism_data = await router.route_and_fetch(intent)
# Returns None → formatter falls back to general response

# Formatting always returns a response
response = await formatter.format_response(tourism_data, query)
# Returns Groq response, raw format, or fallback text
```

---

## Testing Examples

```bash
# Test 1: Destination Information
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Tell me about Jaipur"}'

# Test 2: Hotel Information
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Best hotels in Goa"}'

# Test 3: Restaurant Information
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Where can I eat in Varanasi?"}'

# Test 4: Weather Information
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "What is the weather in Kerala?"}'

# Test 5: Itinerary Planning
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Plan a 2-day trip to Darjeeling"}'

# Test 6: General Query (Fallback)
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Tell me a joke about traveling"}'
```

---

## Performance Considerations

- **Intent Detection**: ~100ms (pure regex matching)
- **Data Fetching**: 200-500ms (depends on Supabase)
- **LLM Formatting**: 1-3 seconds (depends on Groq API)
- **Total Response**: 1.5-4 seconds typical

### Optimization Tips

1. Cache frequently accessed destinations
2. Use Supabase indexes on commonly searched fields
3. Implement response caching for identical queries
4. Consider streaming responses for long outputs

---

## Troubleshooting

### Intent Detection Issues

**Problem**: Always returning GENERAL intent
- **Check**: Keywords in `IntentType` class match your queries
- **Solution**: Add more keywords or adjust threshold (0.3)

### No Data Returned

**Problem**: Router returns None even when should have data
- **Check**: Supabase is configured and database schema exists
- **Solution**: Ensure `SUPABASE_URL` and `SUPABASE_KEY` are set

### Slow Responses

**Problem**: Responses taking >5 seconds
- **Check**: Groq API latency or network issues
- **Solution**: Implement caching or reduce max_tokens in formatter

### Wrong Intent Detected

**Problem**: Detecting HOTEL for restaurant query
- **Check**: Overlapping keywords between intents
- **Solution**: Add negation patterns or increase confidence threshold

---

## Future Enhancements

- [ ] Multi-language support for intent detection
- [ ] Machine learning-based intent classification
- [ ] User preference learning
- [ ] Context-aware multi-turn conversations
- [ ] Real-time weather API integration
- [ ] User feedback for intent accuracy improvement

