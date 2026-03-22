# Intent Detection & Routing - Quick Reference

## System Architecture

```
┌──────────────────────┐
│   User Input         │
│  "Tell me about Goa" │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────┐
│  IntentDetector              │
│  • Regex pattern matching    │
│  • Confidence scoring (0-1)  │
│  • Entity extraction         │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│  TourismRouter               │
│  • Destination lookups       │
│  • Hotel/Restaurant queries  │
│  • Weather info              │
│  • Itinerary planning        │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│  ResponseFormatter           │
│  • Groq LLaMA 3 API call    │
│  • Context formatting        │
│  • Natural language response │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────┐
│   API Response           │
│   {response, intent,     │
│    confidence, session}  │
└──────────────────────────┘
```

## API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/chat/message` | Send message + get response with intent |
| POST | `/api/v1/chat/detect-intent` | Detect intent only (no response) |
| GET | `/api/v1/chat/session/{session_id}/history` | Get conversation history |
| DELETE | `/api/v1/chat/session/{session_id}` | Clear conversation |
| GET | `/api/v1/chat/health` | Check system status |
| GET | `/api/v1/chat/destinations` | List all destinations |
| GET | `/api/v1/chat/destination/{id}` | Get destination details |

## Request/Response Examples

### POST /api/v1/chat/message

**Input:**
```json
{
  "text": "What are the attractions in Jaipur?",
  "session_id": "user-123"
}
```

**Output:**
```json
{
  "response": "Jaipur, famously known as the 'Pink City', offers several must-see attractions...",
  "status": "success",
  "session_id": "user-123",
  "message_count": 5,
  "intent": "destination_info",
  "confidence": 0.92
}
```

### POST /api/v1/chat/detect-intent

**Input:**
```json
{
  "text": "Best restaurants in Chennai"
}
```

**Output:**
```json
{
  "intent": "restaurant",
  "confidence": 0.88,
  "entity": "Chennai",
  "raw_query": "Best restaurants in Chennai"
}
```

## Intent Types & Confidence Thresholds

| Intent | Typical Confidence | Examples |
|--------|-------------------|----------|
| **destination_info** | 0.85-0.95 | "Tell me about Taj Mahal", "What to see in Kerala" |
| **hotel** | 0.80-0.92 | "Hotels in Jaipur", "Where to stay in Goa" |
| **restaurant** | 0.82-0.90 | "Food in Mumbai", "Best dining in Delhi" |
| **weather** | 0.88-0.96 | "Weather in Goa", "Best time to visit Kerala" |
| **itinerary** | 0.75-0.88 | "Plan my trip", "3-day itinerary for Jaipur" |
| **transport** | 0.80-0.92 | "How to reach Mumbai", "Travel by train" |
| **general** | 0.0-0.3 | "Tell me a joke", "Any random info" |

## Python Integration

```python
from app.services.chatbot import get_chatbot
import asyncio

async def main():
    chatbot = get_chatbot()
    
    # Process message with full pipeline
    response = await chatbot.process_message(
        "Where should I stay in Jaipur?"
    )
    # Returns: "The best hotels in Jaipur include..."
    
asyncio.run(main())
```

## JavaScript/React Integration

```javascript
// Using fetch API
async function chatWithIntent(message) {
  const response = await fetch('/api/v1/chat/message', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      text: message,
      session_id: localStorage.getItem('sessionId')
    })
  });
  
  const data = await response.json();
  
  return {
    message: data.response,
    intent: data.intent,
    confidence: data.confidence
  };
}

// Get intent without full response
async function getIntent(message) {
  const response = await fetch('/api/v1/chat/detect-intent', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: message })
  });
  
  return response.json();
}
```

## Service Layer Classes

### IntentDetector
```python
class IntentDetector:
    def detect_intent(user_input: str) -> DetectedIntent
    def get_similar_intents(user_input: str, top_n: int) -> List[Tuple]
    def _extract_entity(user_input: str) -> Optional[str]
```

**IntentType Enum:**
- DESTINATION
- HOTEL
- RESTAURANT
- WEATHER
- ITINERARY
- TRANSPORT
- GENERAL

### TourismRouter
```python
class TourismRouter:
    async def route_and_fetch(detected_intent: DetectedIntent) -> TourismData
    async def _fetch_destination_info() -> Dict
    async def _fetch_hotel_info() -> Dict
    async def _fetch_restaurant_info() -> Dict
    async def _fetch_weather_info() -> Dict
    async def _fetch_itinerary_info() -> Dict
    async def _fetch_transport_info() -> Dict
```

### ResponseFormatter
```python
class ResponseFormatter:
    async def format_response(
        tourism_data: TourismData,
        user_query: str
    ) -> str
    
    async def _get_general_response(user_query: str) -> str
    def _create_system_prompt(intent: IntentType) -> str
    def _format_data_as_context(data: Dict) -> str
```

## Common Test Queries

```bash
# Test destination info
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Tell me about Taj Mahal"}'

# Test hotel search
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Best hotels in Jaipur"}'

# Test restaurant search
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Where to eat in Goa?"}'

# Test weather query
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"What is the weather in Kerala?"}'

# Test itinerary planning
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Create a 3-day trip for Darjeeling"}'

# Test transport info
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"How to reach Mumbai from Delhi?"}'

# Test intent detection only
curl -X POST http://localhost:8000/api/v1/chat/detect-intent \
  -H "Content-Type: application/json" \
  -d '{"text":"Best restaurants in Chennai"}'
```

## Response Time Estimates

- **Intent Detection**: ~50-100ms
- **Supabase Query**: ~100-300ms
- **Groq API Call**: ~1-3 seconds
- **Total**: ~1.2-3.4 seconds

## Error Handling Strategy

```python
# Level 1: Intent always detected
intent = detector.detect_intent(input)  # Never fails

# Level 2: Route and fetch
data = await router.route_and_fetch(intent)  # May return None

# Level 3: Format response
response = await formatter.format_response(data, query)  
# Falls back to general response if data is None
```

## Key Differences from Phase 2

| Aspect | Phase 2 | Phase 3 |
|--------|---------|---------|
| **Response Type** | Same for all queries | Intent-specific |
| **Data Fetching** | Manual endpoint calls | Automatic routing |
| **Response Quality** | Basic Groq output | Context-aware + intent-specific prompts |
| **Response Time** | 2-4 seconds | 1.5-3.5 seconds |
| **Accuracy** | Generic responses | Targeted to query intent |
| **Confidence Score** | Not available | Available with every response |
| **Entity Extraction** | Not available | Extracts location names |

## Frontend Integration Checklist

- [ ] Add `/api/v1/chat/message` endpoint to API service
- [ ] Parse `intent` and `confidence` from response
- [ ] Display intent badge with confidence percentage
- [ ] Use `/api/v1/chat/detect-intent` for real-time intent detection
- [ ] Cache destination data locally when possible
- [ ] Handle `GENERAL` intent with fallback UI
- [ ] Show loading spinner during 1-3 second wait
- [ ] Store `session_id` in localStorage
- [ ] Load chat history from `/api/v1/chat/session/{session_id}/history`
- [ ] Add clear conversation button using `/api/v1/chat/session/{session_id}` DELETE

## Debugging Commands

```python
# Check if Groq API is configured
curl http://localhost:8000/api/v1/chat/health

# Check Supabase connectivity
curl http://localhost:8000/api/v1/chat/destinations

# Test intent detection directly
python -c "
from app.services.intent_detector import get_intent_detector
detector = get_intent_detector()
intent = detector.detect_intent('Tell me about Goa')
print(f'Intent: {intent.intent.value}, Confidence: {intent.confidence}')
"

# Test full pipeline
python -c "
import asyncio
from app.services.chatbot import get_chatbot

async def test():
    chatbot = get_chatbot()
    response = await chatbot.process_message('Hotels in Jaipur')
    print(response)

asyncio.run(test())
"
```

