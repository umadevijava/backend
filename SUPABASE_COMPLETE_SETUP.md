# 🌍 Supabase Integration for Tourism Guide Chatbot

## Overview

This implementation provides complete Supabase integration for the Tourism Guide Chatbot backend using FastAPI and supabase-py. It includes:

- ✅ **Complete database schema** with 4 main tables (destinations, hotels, restaurants, attractions)
- ✅ **Service layer** for all database operations with full error handling
- ✅ **API endpoints** for destinations, hotels, restaurants, attractions, and chat history
- ✅ **Type-safe models** using Pydantic
- ✅ **Comprehensive documentation** and examples
- ✅ **Test suite** with pytest
- ✅ **Sample tourism data** (10 major Indian destinations)

---

## 📁 Files Created/Modified

### Core Files

| File | Purpose |
|------|---------|
| [app/services/supabase_service.py](app/services/supabase_service.py) | Main Supabase service class with all database operations |
| [app/models/supabase_models.py](app/models/supabase_models.py) | Pydantic models for type safety |
| [app/routes/destinations.py](app/routes/destinations.py) | API endpoints for destinations and related entities |
| [app/routes/chat_history.py](app/routes/chat_history.py) | API endpoints for chat history management |

### Database

| File | Purpose |
|------|---------|
| [supabase_schema.sql](supabase_schema.sql) | Complete database schema with sample data (10 destinations) |
| [chat_history_schema.sql](chat_history_schema.sql) | Chat history table (add to main schema or run separately) |

### Configuration & Setup

| File | Purpose |
|------|---------|
| [requirements.txt](requirements.txt) | Updated with supabase and python-dateutil |
| [app/config.py](app/config.py) | Updated with Supabase configuration settings |
| [main.py](main.py) | Updated to include new routes |
| [.env.example](.env.example) | Environment variables template |

### Documentation

| File | Purpose |
|------|---------|
| [SUPABASE_INTEGRATION_GUIDE.md](SUPABASE_INTEGRATION_GUIDE.md) | **Detailed setup and usage guide** |
| [SUPABASE_QUICK_START.txt](SUPABASE_QUICK_START.txt) | Quick reference guide |
| [supabase_examples.py](supabase_examples.py) | Runnable examples of all features |

### Testing

| File | Purpose |
|------|---------|
| [tests/test_supabase.py](tests/test_supabase.py) | Complete test suite |

---

## 🚀 Quick Start (5 Minutes)

### 1. Create Supabase Project
```bash
# Visit https://supabase.com
# Create new project and wait for setup
```

### 2. Run Database Schema
```sql
-- In Supabase SQL Editor, run the contents of:
-- supabase_schema.sql
-- This creates all tables with sample data
```

### 3. Configure Backend
```bash
# Create .env file with:
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-public-key
```

### 4. Install & Run
```bash
pip install -r requirements.txt
python main.py
```

### 5. Test API
Visit: http://localhost:8000/docs

---

## 📊 Database Schema

### Tables Created

#### destinations
```
id (UUID), name, state, description, image_url, 
best_season, entry_fee, rating, created_at, updated_at
```

#### hotels
```
id (UUID), destination_id (FK), name, price_range, 
rating, amenities (array), created_at, updated_at
```

#### restaurants
```
id (UUID), destination_id (FK), name, cuisine_type, 
price_range, rating, created_at, updated_at
```

#### attractions
```
id (UUID), destination_id (FK), name, type, timings, 
entry_fee, created_at, updated_at
```

#### chat_history
```
id (UUID), user_id, message, response, destination_id (FK), 
created_at
```

### Sample Data Included
- 10 major Indian tourism destinations
- 20 hotels across destinations
- 20 restaurants with cuisine types
- 17 attractions with timings and fees

---

## 🔌 API Endpoints

### Destinations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/destinations` | Get all destinations |
| GET | `/api/v1/destinations/search?query=...` | Search by name/state |
| GET | `/api/v1/destinations/state/{state}` | Get by state |
| GET | `/api/v1/destinations/{id}` | Get single destination |
| GET | `/api/v1/destinations/{id}/details` | Get with hotels/restaurants/attractions |

### Hotels
| GET | `/api/v1/destinations/{id}/hotels` | Get destination hotels |
| GET | `/api/v1/destinations/hotels/{id}` | Get single hotel |

### Restaurants
| GET | `/api/v1/destinations/{id}/restaurants` | Get destination restaurants |
| GET | `/api/v1/destinations/restaurants/{id}` | Get single restaurant |

### Attractions
| GET | `/api/v1/destinations/{id}/attractions` | Get destination attractions |

### Chat History
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat-history/save` | Save chat message |
| GET | `/api/v1/chat-history/{user_id}` | Get user chat history |
| GET | `/api/v1/chat-history/{user_id}/destination/{id}` | Get destination-specific history |
| DELETE | `/api/v1/chat-history/{user_id}` | Delete user history |

---

## 💻 Code Examples

### Python/Backend

```python
from app.services.supabase_service import get_supabase_service
import asyncio

async def main():
    supabase = get_supabase_service()
    
    # Get all destinations
    destinations = await supabase.get_all_destinations()
    
    # Search
    results = await supabase.search_destinations("Jaipur")
    
    # Get with details
    full = await supabase.get_destination_with_details(dest_id)
    
    # Save chat
    msg = await supabase.save_chat_message(
        user_id="user123",
        message="Tell me about Goa",
        response="Goa has beautiful beaches..."
    )
    
    # Get history
    history = await supabase.get_chat_history("user123")

asyncio.run(main())
```

### JavaScript/Frontend

```javascript
// Get all destinations
const dests = await fetch('/api/v1/destinations')
  .then(r => r.json());

// Search
const results = await fetch(
  '/api/v1/destinations/search?query=Jaipur'
).then(r => r.json());

// Get full destination
const full = await fetch(
  `/api/v1/destinations/${id}/details`
).then(r => r.json());

// Save chat
await fetch('/api/v1/chat-history/save', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: 'user123',
    message: 'Best hotels?',
    response: 'Here are the best...'
  })
});

// Get history
const history = await fetch(
  '/api/v1/chat-history/user123?limit=50'
).then(r => r.json());
```

### cURL

```bash
# Get all destinations
curl http://localhost:8000/api/v1/destinations

# Search
curl "http://localhost:8000/api/v1/destinations/search?query=Goa"

# Get with details
curl http://localhost:8000/api/v1/destinations/{id}/details

# Save chat
curl -X POST http://localhost:8000/api/v1/chat-history/save \
  -H "Content-Type: application/json" \
  -d '{"user_id":"u1","message":"Hi","response":"Hello"}'
```

---

## 🛡️ Error Handling

All operations include comprehensive error handling:

- **API Errors**: Caught from Supabase with detailed messages
- **Validation**: Pydantic models validate all data
- **Graceful Degradation**: Returns appropriate responses (None, empty lists)
- **Logging**: All operations logged at INFO/WARNING/ERROR levels
- **HTTP Status Codes**: Proper HTTP responses (200, 400, 404, 500)

---

## 🔐 Security Features

- ✅ Row Level Security (RLS) configuration in SQL
- ✅ Supabase anon key for public API
- ✅ CORS configuration for frontend access
- ✅ Environment variables for credentials
- ✅ Input validation with Pydantic
- ✅ SQL injection protection via ORM

---

## 📋 Configuration

### Environment Variables

```env
# Supabase (Required)
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Optional Settings
DEBUG=True
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
ALLOWED_ORIGINS=["http://localhost:5173"]

# Other APIs (if using)
GROQ_API_KEY=gsk_...
OPENWEATHER_API_KEY=...
```

---

## 🧪 Testing

Run the test suite:

```bash
pytest tests/test_supabase.py -v

# Or run specific test
pytest tests/test_supabase.py::TestSupabaseService::test_search_destinations_empty_query -v
```

Tests include:
- Destination operations
- Search functionality
- Hotel/Restaurant/Attraction queries
- Chat history operations
- Error handling
- Model validation
- Integration tests

---

## 📚 Documentation

For detailed information, see:

1. **[SUPABASE_INTEGRATION_GUIDE.md](SUPABASE_INTEGRATION_GUIDE.md)** - Complete setup and API reference
2. **[SUPABASE_QUICK_START.txt](SUPABASE_QUICK_START.txt)** - Quick reference guide
3. **[supabase_examples.py](supabase_examples.py)** - Runnable code examples

---

## ✅ Features Implemented

### Database Operations
- [x] Fetch all destinations
- [x] Search by name
- [x] Search by state
- [x] Search across fields
- [x] Get destination by ID
- [x] Get full destination details
- [x] Get hotels by destination
- [x] Get restaurants by destination
- [x] Get attractions by destination
- [x] Save chat messages
- [x] Retrieve chat history
- [x] Query history by destination
- [x] Delete chat history

### API Features
- [x] OpenAPI/Swagger documentation
- [x] ReDoc documentation
- [x] Type-safe request/response models
- [x] Error handling with proper HTTP status
- [x] Query parameter validation
- [x] Request body validation
- [x] CORS support

### Code Quality
- [x] Comprehensive logging
- [x] Type hints throughout
- [x] Docstrings for all functions
- [x] Error handling and validation
- [x] Test coverage
- [x] Singleton pattern for service
- [x] Async/await throughout

---

## 🚦 Troubleshooting

### Issue: "No module named 'supabase'"
```bash
pip install supabase==2.4.3
```

### Issue: Supabase not configured
Ensure `.env` file has:
```
SUPABASE_URL=your_url
SUPABASE_KEY=your_key
```

### Issue: Chat history table not found
Run `chat_history_schema.sql` in Supabase SQL Editor

### Issue: CORS errors
Update `ALLOWED_ORIGINS` in `.env` with your frontend URL

---

## 🎯 Next Steps

1. ✅ Set up Supabase project (5 min)
2. ✅ Create database schema (1 min)
3. ✅ Configure .env (2 min)
4. ✅ Start backend (1 min)
5. Test API endpoints at `/docs`
6. Integrate with React frontend
7. Add chat UI components
8. Deploy to production

---

## 📞 Support

For help:
- Check [SUPABASE_INTEGRATION_GUIDE.md](SUPABASE_INTEGRATION_GUIDE.md)
- Run [supabase_examples.py](supabase_examples.py)
- Review [tests/test_supabase.py](tests/test_supabase.py)
- Check backend logs for errors
- Visit [Supabase Docs](https://supabase.com/docs)

---

## 📝 Summary

This integration provides a **production-ready** Supabase backend for the Tourism Guide Chatbot with:

- Complete CRUD operations
- Search functionality
- Chat history management
- Full API documentation
- Type safety
- Error handling
- Test coverage
- Sample data for 10 destinations

Everything is ready to connect your React frontend! 🎉
