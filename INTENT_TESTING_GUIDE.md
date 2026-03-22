# Intent Detection & Routing - Testing Guide

## Quick Start Testing

### Method 1: Run the Test Suite (Recommended)

```bash
# From backend directory
cd backend

# Ensure backend is running in another terminal
python main.py

# Run test suite in a new terminal
python test_intent_system.py
```

**Expected Output:**
- Intent detection accuracy across 18 test queries
- Entity extraction success rate
- Sample data fetching from Supabase
- LLaMA 3 response formatting
- Full pipeline test with multiple queries

---

## Method 2: Manual API Testing

### Using cURL

#### Test 1: Destination Information

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Tell me about Taj Mahal",
    "session_id": "test-session-1"
  }'
```

**Expected Response:**
```json
{
  "response": "The Taj Mahal is an iconic...",
  "status": "success",
  "session_id": "test-session-1",
  "message_count": 1,
  "intent": "destination_info",
  "confidence": 0.92
}
```

#### Test 2: Hotel Search

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Best hotels in Jaipur",
    "session_id": "test-session-1"
  }'
```

**Expected Confidence:** 0.85-0.92

#### Test 3: Restaurant Search

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Where can I eat in Goa?",
    "session_id": "test-session-1"
  }'
```

**Expected Confidence:** 0.80-0.88

#### Test 4: Weather Query

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "What is the weather in Kerala?",
    "session_id": "test-session-1"
  }'
```

**Expected Confidence:** 0.88-0.96

#### Test 5: Itinerary Planning

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Plan a 3-day trip to Darjeeling",
    "session_id": "test-session-1"
  }'
```

**Expected Confidence:** 0.75-0.88

#### Test 6: Transport Information

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "How to reach Mumbai from Delhi?",
    "session_id": "test-session-1"
  }'
```

**Expected Confidence:** 0.80-0.92

#### Test 7: General Query (Fallback)

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Tell me a joke about travel",
    "session_id": "test-session-1"
  }'
```

**Expected Intent:** general
**Expected Confidence:** 0.0-0.3

### Test Intent Detection Only

```bash
curl -X POST http://localhost:8000/api/v1/chat/detect-intent \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Best restaurants in Chennai"
  }'
```

**Response:**
```json
{
  "intent": "restaurant",
  "confidence": 0.88,
  "entity": "Chennai",
  "raw_query": "Best restaurants in Chennai"
}
```

### View Conversation History

```bash
curl http://localhost:8000/api/v1/chat/session/test-session-1/history
```

### Clear Conversation

```bash
curl -X DELETE http://localhost:8000/api/v1/chat/session/test-session-1
```

### Check System Health

```bash
curl http://localhost:8000/api/v1/chat/health
```

**Expected Response:**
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

## Method 3: Python Direct Testing

### Test Intent Detector

```python
from app.services.intent_detector import get_intent_detector, IntentType

detector = get_intent_detector()

# Test single intent
intent = detector.detect_intent("Tell me about Goa")
print(f"Intent: {intent.intent.value}")
print(f"Confidence: {intent.confidence:.2%}")
print(f"Entity: {intent.entity}")

# Test entity extraction
intent = detector.detect_intent("Hotels in Jaipur")
print(f"Extracted location: {intent.entity}")

# Get similar intents
similar = detector.get_similar_intents("Best restaurants in Delhi", top_n=3)
for intent_type, score in similar:
    print(f"  {intent_type.value}: {score:.2%}")
```

### Test Full Pipeline

```python
import asyncio
from app.services.chatbot import get_chatbot

async def test_chatbot():
    chatbot = get_chatbot()
    
    queries = [
        "Tell me about Taj Mahal",
        "Best hotels in Jaipur",
        "Restaurants in Goa",
        "Weather in Kerala",
        "Plan a trip for Darjeeling"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        response = await chatbot.process_message(query)
        print(f"Response: {response[:200]}...")

asyncio.run(test_chatbot())
```

### Test Intent Detection + Routing

```python
import asyncio
from app.services.intent_detector import get_intent_detector
from app.services.tourism_router import get_tourism_router

async def test_routing():
    detector = get_intent_detector()
    router = get_tourism_router()
    
    query = "What hotels available in Jaipur?"
    intent = detector.detect_intent(query)
    
    print(f"Query: {query}")
    print(f"Detected Intent: {intent.intent.value}")
    print(f"Confidence: {intent.confidence:.2%}")
    
    # Fetch data
    data = await router.route_and_fetch(intent)
    
    if data and data.data:
        print(f"Data Sources: {', '.join(data.sources)}")
        print(f"Data Keys: {', '.join(data.data.keys())}")
        print(f"Hotel Count: {len(data.data.get('hotels', []))}")

asyncio.run(test_routing())
```

---

## Expected Test Results

### Intent Detection Accuracy
| Category | Expected Accuracy |
|----------|------------------|
| Destination | 95%+ |
| Hotel | 90%+ |
| Restaurant | 88%+ |
| Weather | 95%+ |
| Itinerary | 85%+ |
| Transport | 90%+ |
| **Overall** | **90%+** |

### Response Time Targets
| Step | Time |
|------|------|
| Intent Detection | <100ms |
| Supabase Query | 100-300ms |
| Groq API Call | 1-3 seconds |
| **Total** | **1.2-3.4 seconds** |

### Confidence Score Ranges
| Intent | Min | Max |
|--------|-----|-----|
| Destination | 0.85 | 0.95 |
| Hotel | 0.80 | 0.92 |
| Restaurant | 0.82 | 0.90 |
| Weather | 0.88 | 0.96 |
| Itinerary | 0.75 | 0.88 |
| Transport | 0.80 | 0.92 |
| General | 0.0 | 0.3 |

---

## Troubleshooting Tests

### Issue: IntentDetector not initialized

**Error:** `Module 'app.services.intent_detector' not found`

**Solution:**
```bash
cd backend
pip install -r requirements.txt
python main.py  # In another terminal
```

### Issue: Supabase connection fails

**Error:** `Supabase API not reachable`

**Check:**
```bash
# Verify environment variables
echo $SUPABASE_URL
echo $SUPABASE_KEY

# Test Supabase directly
curl -H "Authorization: Bearer YOUR_KEY" \
  https://YOUR_PROJECT.supabase.co/rest/v1/destinations?select=*&limit=1
```

### Issue: Groq API not responding

**Error:** `Groq API request failed`

**Check:**
```bash
# Verify Groq key
echo $GROQ_API_KEY

# Test Groq availability
curl -X POST https://api.groq.com/openai/v1/chat/completions \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"llama3-8b","messages":[{"role":"user","content":"test"}]}'
```

### Issue: No data returned from router

**Solution:** Check if destinations table has data:
```bash
# View database status
curl http://localhost:8000/api/v1/chat/destinations
```

### Issue: Response takes too long

**Optimization:**
1. Check Groq API status
2. Monitor Supabase query performance
3. Cache frequently accessed destinations
4. Reduce max_tokens in ResponseFormatter

---

## Test Suite Output Description

### Test 1: Intent Detection
Shows basic intent detection for a single query with confidence score and extracted entity.

### Test 2: Tourism Data Routing
Demonstrates data fetching from Supabase based on detected intent. Shows what tables are queried.

### Test 3: Response Formatting
Shows LLaMA 3 formatting of raw database data into natural language response.

### Test 4: Full Chatbot Pipeline
End-to-end test with 4 different queries across different intents.

### Test 5: Intent Accuracy
Validates intent detection accuracy across 18 diverse test queries. Shows per-category accuracy.

### Test 6: Entity Extraction
Tests automatic extraction of location names from queries (e.g., "Delhi" from "Tell me about Delhi").

---

## Performance Benchmarking

### Quick Benchmark

```python
import asyncio
import time
from app.services.chatbot import get_chatbot

async def benchmark():
    chatbot = get_chatbot()
    
    query = "Tell me about Taj Mahal"
    
    start = time.time()
    response = await chatbot.process_message(query)
    elapsed = time.time() - start
    
    print(f"Total time: {elapsed:.2f}s")
    print(f"Response: {response[:100]}...")

asyncio.run(benchmark())
```

### Expected Breakdown
- Query processing → 50ms
- Intent detection → 50-100ms
- Supabase fetch → 100-300ms
- Groq API → 1-3s
- Response formatting → 50ms
- **Total: 1.2-3.4s**

---

## Validation Checklist

Before considering the system production-ready:

- [ ] Intent detection accuracy > 90%
- [ ] All 6 intent types working (destination, hotel, restaurant, weather, itinerary, transport)
- [ ] Entity extraction works for location names
- [ ] Response time < 4 seconds (including Groq API)
- [ ] Supabase queries return correct data
- [ ] Groq responses are natural and context-aware
- [ ] Fallback to general response works when no intent matches
- [ ] Health check endpoint reports all features operational
- [ ] Chat history saving/retrieval working
- [ ] Error handling graceful (no crashes)

---

## Next Steps

After tests pass:

1. **Frontend Integration** - Connect React frontend to `/api/v1/chat/message`
2. **Intent Display** - Show detected intent and confidence in UI
3. **Caching** - Implement response caching for performance
4. **Analytics** - Track which intents are most common
5. **Improvements** - Tune patterns based on user queries
6. **Weather API** - Integrate real weather data (currently placeholder)
7. **Transport** - Add route optimization

