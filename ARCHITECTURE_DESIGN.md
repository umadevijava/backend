# Intent Detection & Routing - Architecture & Design Document

## System Overview

The Intent Detection & Routing system adds intelligent query interpretation to the tourism chatbot. Instead of treating all user queries the same way, the system now:

1. **Understands intent** - What is the user asking about?
2. **Fetches relevant data** - Query appropriate database tables
3. **Formats naturally** - Transform raw data into conversational responses
4. **Reports confidence** - Include certainty score with each response

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer                               │
│  POST /api/v1/chat/message                                      │
│  POST /api/v1/chat/detect-intent                                │
│  GET /api/v1/chat/session/{session_id}/history                  │
└────────────────────┬────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────────┐
│                  ChatBot Orchestrator                           │
│  (app/services/chatbot.py)                                      │
│                                                                 │
│  Flow: Intent → Route → Format → Response                       │
└────┬──────────────┬──────────────┬────────────────────────────┘
     │              │              │
┌────▼──────────┐  ┌▼─────────────┐│  ┌──────────────────────┐
│   Intent      │  │  TourismData ││  │ ResponseFormatter    │
│   Detector    │  │  Router      ││  │ - Creates prompts    │
│               │  │              ││  │ - Calls Groq LLaMA 3 │
│ • 7 types     │  │ • Fetches    ││  │ - Formats output     │
│ • Confidence  │  │   Supabase   ││  │ - Fallback strategy  │
│ • Entity      │  │ • Aggregates ││  │                      │
│   extraction  │  │   data       ││  │ • Min/max tokens     │
│               │  │              ││  │ • Temperature        │
└───────────────┘  └──────────────┘│  │ • Error handling     │
                                   │  └──────────────────────┘
                                   │
                           ┌───────▼──────────┐
                           │  Supabase Client │
                           │  & PostgreSQL DB │
                           │                  │
                           │ • destinations   │
                           │ • hotels         │
                           │ • restaurants    │
                           │ • attractions    │
                           │ • chat_history   │
                           └──────────────────┘
```

---

## Component Details

### 1. Intent Detector (`app/services/intent_detector.py`)

**Purpose:** Identify what the user is asking about

**Key Features:**
- 7 intent types (enum-based)
- Regex pattern matching
- Confidence scoring (0.0-1.0)
- Entity extraction (destination names)
- Similarity ranking

**IntentType Enum:**
```python
class IntentType(Enum):
    DESTINATION = "destination_info"
    HOTEL = "hotel"
    RESTAURANT = "restaurant"
    WEATHER = "weather"
    ITINERARY = "itinerary"
    TRANSPORT = "transport"
    GENERAL = "general"
```

**Pattern Matching Examples:**
```
DESTINATION: ["about", "describe", "attractions", "monuments", "history"]
HOTEL: ["hotel", "accommodation", "stay", "resort", "amenities"]
RESTAURANT: ["restaurant", "food", "dining", "cuisine", "dishes"]
WEATHER: ["weather", "climate", "temperature", "season", "forecast"]
ITINERARY: ["itinerary", "plan", "schedule", "activities", "trip"]
TRANSPORT: ["transport", "travel", "train", "bus", "flight", "drive"]
```

**Methods:**
```python
def detect_intent(user_input: str) -> DetectedIntent
# Returns: (intent_type, confidence_0_to_1, extracted_entity)

def get_similar_intents(user_input: str, top_n: int = 3) -> List[Tuple]
# Returns ranked list of intent matches

def _extract_entity(user_input: str) -> Optional[str]
# Extracts destination name from query
```

**Scoring Algorithm:**
1. Count keyword matches in each intent
2. Normalize by total intent keywords
3. Weight by keyword importance
4. Return confidence score (0.0-1.0)
5. If score < 0.3, default to GENERAL

---

### 2. Tourism Router (`app/services/tourism_router.py`)

**Purpose:** Fetch relevant tourism data based on detected intent

**Key Features:**
- Intent-specific data fetching methods
- Async/await for non-blocking I/O
- Supabase integration
- External API placeholders (weather)
- Data aggregation

**Method Routing:**
```python
if intent == IntentType.DESTINATION:
    return await _fetch_destination_info()
elif intent == IntentType.HOTEL:
    return await _fetch_hotel_info()
elif intent == IntentType.RESTAURANT:
    return await _fetch_restaurant_info()
elif intent == IntentType.WEATHER:
    return await _fetch_weather_info()
elif intent == IntentType.ITINERARY:
    return await _fetch_itinerary_info()
elif intent == IntentType.TRANSPORT:
    return await _fetch_transport_info()
elif intent == IntentType.GENERAL:
    return None  # Skip data fetching
```

**Data Return Structure:**
```python
@dataclass
class TourismData:
    intent: IntentType
    query: str
    entity: Optional[str]  # Extracted location
    data: Optional[Dict]   # Fetched database results
    sources: List[str]     # Table names queried
```

**Example Destination Fetch:**
```python
async def _fetch_destination_info():
    # 1. Search for destination by name/state
    destination = await supabase.search_destinations(entity)
    
    # 2. Fetch related data
    hotels = await supabase.get_hotels_by_destination(dest_id)
    attractions = await supabase.get_attractions_by_destination(dest_id)
    restaurants = await supabase.get_restaurants_by_destination(dest_id)
    
    # 3. Aggregate
    return {
        "destination": destination,
        "hotels": hotels,
        "attractions": attractions,
        "restaurants": restaurants
    }
```

---

### 3. Response Formatter (`app/services/response_formatter.py`)

**Purpose:** Transform tourism data into natural conversational responses

**Key Features:**
- Groq LLaMA 3 integration
- Intent-aware prompt creation
- Context formatting
- Graceful fallbacks
- Error handling

**Formatting Pipeline:**
```
TourismData
    ↓
Create system prompt (intent-specific)
    ↓
Format raw data as readable context
    ↓
Call Groq API with context
    ↓
Parse and return response
    ↓
OR fallback to raw string formatting
```

**Intent-Specific System Prompts:**
```
DESTINATION:
  "You are a tourism expert. The user is asking about a destination.
   Provide information about attractions, history, and visiting tips."

HOTEL:
  "You are a hotel recommendation expert. Format hotel information
   including amenities, prices, and ratings in a helpful way."

RESTAURANT:
  "You are a food and dining expert. Describe restaurants, cuisines,
   famous dishes, and dining experiences."

...and so on for other intents
```

**Groq Configuration:**
```python
model = "llama-3.1-8b-instant"
temperature = 0.7  # Balanced creativity
max_tokens = 500   # Reasonable length
```

**Fallback Strategy:**
```
1. Try Groq API with context
2. If API fails, try without context
3. If still fails, format raw data as string
4. If no data, return general response
```

---

### 4. ChatBot Orchestrator (`app/services/chatbot.py`)

**Purpose:** Coordinate the entire pipeline

**Single responsibility:** Combine three services into one workflow

**Implementation:**
```python
class ChatBot:
    def __init__(self):
        self.intent_detector = get_intent_detector()
        self.tourism_router = get_tourism_router()
        self.response_formatter = get_response_formatter()
        self.supabase_service = get_supabase_service()
    
    async def process_message(self, user_input: str) -> str:
        try:
            # Step 1: Detect intent
            detected_intent = self.intent_detector.detect_intent(user_input)
            
            # Step 2: Route and fetch data
            tourism_data = await self.tourism_router.route_and_fetch(
                detected_intent
            )
            
            # Step 3: Format response
            response = await self.response_formatter.format_response(
                tourism_data,
                user_input
            )
            
            # Step 4: Save to history
            await self.supabase_service.save_chat_message(
                user_input,
                response,
                detected_intent.intent.value
            )
            
            return response
            
        except Exception as e:
            # Graceful error handling
            return "I apologize, but I'm having trouble processing your request..."
```

---

### 5. API Routes (`app/routes/chat.py`)

**Purpose:** Expose chatbot functionality as REST endpoints

**Key Endpoints:**

#### POST /api/v1/chat/message
```python
@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest):
    response = await chatbot.process_message(request.text)
    intent = chatbot.intent_detector.detect_intent(request.text)
    
    return MessageResponse(
        response=response,
        status="success",
        session_id=request.session_id,
        intent=intent.intent.value,
        confidence=intent.confidence
    )
```

#### POST /api/v1/chat/detect-intent
```python
@router.post("/detect-intent", response_model=IntentResponse)
async def detect_intent_only(request: MessageRequest):
    intent = chatbot.intent_detector.detect_intent(request.text)
    
    return IntentResponse(
        intent=intent.intent.value,
        confidence=intent.confidence,
        entity=intent.entity,
        raw_query=request.text
    )
```

#### GET /api/v1/chat/health
```python
@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "groq_api_configured": bool(os.getenv("GROQ_API_KEY")),
        "supabase_configured": bool(os.getenv("SUPABASE_URL")),
        "features": {
            "intent_detection": True,
            "tourism_routing": True,
            "llama3_formatting": True
        }
    }
```

---

## Data Flow Example

### Scenario: User asks "Best hotels in Jaipur"

```
1. API Receives Request
   Input: {"text": "Best hotels in Jaipur", "session_id": "user-123"}

2. Intent Detection
   ├─ Extract keywords: ["best", "hotels", "jaipur"]
   ├─ Match against HOTEL patterns
   ├─ Extract entity: "Jaipur"
   ├─ Calculate confidence: 0.89
   └─ Return: IntentType.HOTEL (confidence: 0.89, entity: "Jaipur")

3. Tourism Routing
   ├─ Intent type is HOTEL
   ├─ Execute _fetch_hotel_info()
   ├─ Query Supabase: SELECT * FROM hotels WHERE destination_id IN (jaipur)
   ├─ Return 12 hotels with details
   └─ Return: TourismData(hotels: [20 items], sources: ["hotels"])

4. Response Formatting
   ├─ Identify intent: HOTEL
   ├─ Create system prompt for hotel expert
   ├─ Format context:
   │   "Available hotels in Jaipur:
   │    1. Oberoi Ajmer House - 4.8⭐ - ₹5,000+
   │    2. Rambagh Palace - 4.9⭐ - ₹8,000+"
   ├─ Call Groq API with formatted context
   ├─ Groq returns natural response:
   │   "Jaipur offers excellent accommodation options ranging from
   │    luxury palaces to budget-friendly hotels. The Oberoi Ajmer
   │    House and Rambagh Palace are ideal for luxury seekers..."
   └─ Return formatted response

5. Save to History
   ├─ Save user message to chat_history table
   ├─ Save bot response
   ├─ Store detected intent
   └─ Store session_id

6. Return API Response
   {
     "response": "Jaipur offers excellent accommodation...",
     "status": "success",
     "session_id": "user-123",
     "message_count": 1,
     "intent": "hotel",
     "confidence": 0.89
   }

7. Response Time Breakdown
   ├─ Intent Detection: 50ms
   ├─ Supabase Query: 150ms
   ├─ Context Formatting: 100ms
   ├─ Groq API Call: 2000ms (1-3s typical)
   ├─ History Save: 100ms
   └─ Total: ~2.4 seconds
```

---

## Error Handling Strategy

### Level 1: Input Validation
```python
try:
    if not user_input.strip():
        return "Please provide a valid question."
except:
    return "Error processing your input."
```

### Level 2: Intent Detection
```python
# Always succeeds, worst case returns GENERAL intent
intent = detector.detect_intent(user_input)
# Will never raise an exception
```

### Level 3: Data Routing
```python
try:
    data = await router.route_and_fetch(intent)
except:
    # If Supabase fails, data will be None
    # Formatter will fall back to general response
    data = None
```

### Level 4: Response Formatting
```python
try:
    response = await formatter.format_response(data, query)
except:
    # If Groq fails, use fallback formatting
    response = formatter._format_raw_response(data)
```

### Level 5: Final Fallback
```python
if not response or len(response) < 10:
    response = "I apologize, but I couldn't generate a response. " \
               "Please try rephrasing your question."
```

---

## Performance Optimizations

### Implemented
- **Async/await**: Non-blocking I/O for Supabase queries
- **Lazy loading**: Only fetch data needed for intent
- **Regex patterns**: Fast intent detection (not ML-based)
- **Connection pooling**: Reuse Supabase connections

### Future Improvements
- **Caching**: Store frequently accessed destinations
- **Indexing**: Add DB indexes for common searches
- **Batch queries**: Group multiple Supabase calls
- **Response streaming**: Stream Groq responses for faster UX
- **ML-based intent**: Replace regex with trained model

---

## Testing Strategy

### Unit Testing
Each service tested independently:
- IntentDetector: Pattern matching accuracy
- TourismRouter: Supabase query correctness
- ResponseFormatter: Groq API integration

### Integration Testing
Full pipeline with sample queries:
- 18 test cases covering all intent types
- Accuracy metrics per intent category
- End-to-end timing measurements

### Load Testing (Future)
- Concurrent user requests
- Peak traffic handling
- Database connection pooling

---

## Deployment Checklist

- [ ] All services initialized in main.py
- [ ] Environment variables configured (.env)
- [ ] Supabase database schema created and populated
- [ ] Groq API key obtained and configured
- [ ] Test suite passes (>90% accuracy)
- [ ] Health check endpoint working
- [ ] Error handlers comprehensive
- [ ] Logging configured for debugging
- [ ] API documentation complete
- [ ] Frontend integration tested

---

## Configuration Reference

### Environment Variables
```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-key

# Groq API
GROQ_API_KEY=your-groq-key

# OpenWeather (optional, for real weather data)
OPENWEATHER_API_KEY=your-openweather-key

# Session
SESSION_TIMEOUT=1800  # seconds

# API Settings
API_TITLE=Tourism Guide Chatbot
API_VERSION=1.0.0
```

### Settings Class
```python
class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_KEY: str
    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    GROQ_TEMPERATURE: float = 0.7
    GROQ_MAX_TOKENS: int = 500
    SESSION_TIMEOUT: int = 1800
```

---

## Future Enhancements

### Short Term (1-2 weeks)
- [ ] Real weather API integration
- [ ] Response caching system
- [ ] User feedback for intent accuracy
- [ ] Multi-language intent detection

### Medium Term (1 month)
- [ ] ML-based intent classification (replace regex)
- [ ] Destination name fuzzy matching
- [ ] Context-aware multi-turn conversations
- [ ] User preference learning

### Long Term (2-3 months)
- [ ] Natural language generation (not just LLM formatting)
- [ ] Transport route optimization
- [ ] Personalized recommendations
- [ ] Real-time availability checking (hotels, restaurants)

---

## Monitoring & Debugging

### Logs to Check
```
app.services.intent_detector   - Intent matching decisions
app.services.tourism_router    - Supabase query details
app.services.response_formatter - Groq API calls
app.services.chatbot           - Pipeline flow
app.routes.chat                - Request/response logs
```

### Debug Endpoints
```python
# Check system status
GET /api/v1/chat/health

# List all destinations (debug Supabase)
GET /api/v1/chat/destinations

# Get full conversation history
GET /api/v1/chat/session/{session_id}/history

# Detect intent only (no response)
POST /api/v1/chat/detect-intent
```

### Common Issues & Solutions
| Issue | Cause | Solution |
|-------|-------|----------|
| Always GENERAL intent | Low confidence threshold | Adjust keyword patterns |
| No data returned | Supabase not configured | Check env vars and schema |
| Slow responses | Groq API latency | Add response caching |
| Wrong entity extraction | Limited regex patterns | Add destination gazetteer |
| Crashes on error | Incomplete error handling | Check error logs |

---

## Summary

The Intent Detection & Routing system transforms the chatbot from a generic responder to an intelligent assistant that:

1. **Listens actively** - Understands what user is asking
2. **Thinks strategically** - Routes to relevant data
3. **Responds naturally** - Formats using LLaMA 3
4. **Tracks progress** - Reports confidence in understanding

This creates a more useful, responsive, and trustworthy tourism guide chatbot.

