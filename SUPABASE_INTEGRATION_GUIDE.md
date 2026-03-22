# Supabase Integration Guide for Tourism Guide Chatbot

## Overview

This guide explains how to integrate Supabase with your FastAPI backend to manage tourism data and chat history.

## Table of Contents

1. [Setup](#setup)
2. [API Endpoints](#api-endpoints)
3. [Environment Configuration](#environment-configuration)
4. [Database Schema](#database-schema)
5. [Error Handling](#error-handling)
6. [Usage Examples](#usage-examples)

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or individually:

```bash
pip install supabase==2.4.3 python-dateutil==2.8.2
```

### 2. Create Supabase Project

1. Visit [Supabase](https://supabase.com/)
2. Click "New Project"
3. Fill in project details and select your region
4. Wait for the project to be created

### 3. Run Database Schema

Once your Supabase project is ready:

1. Go to **SQL Editor** in your Supabase dashboard
2. Click **New Query**
3. Copy the entire contents of `supabase_schema.sql`
4. Paste it into the SQL editor
5. Click **Run**

This will create all tables with sample data.

### 4. Get API Credentials

1. Navigate to **Project Settings > API** in Supabase
2. Copy your **Project URL**
3. Find the **API keys** section and copy the **anon/public** key
4. Add these to your `.env` file:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-public-key
```

### 5. Install Requirements and Run Backend

```bash
pip install -r requirements.txt
python main.py
```

The API will start at `http://localhost:8000`

---

## API Endpoints

### Destinations

#### Get All Destinations
```http
GET /api/v1/destinations
```

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Taj Mahal",
    "state": "Uttar Pradesh",
    "description": "...",
    "image_url": "https://...",
    "best_season": "October to March",
    "entry_fee": 250.00,
    "rating": 4.8,
    "created_at": "2024-03-03T10:00:00Z",
    "updated_at": "2024-03-03T10:00:00Z"
  }
]
```

#### Search Destinations
```http
GET /api/v1/destinations/search?query=Jaipur&search_type=all
```

**Query Parameters:**
- `query` (required): Search string (min 2 characters)
- `search_type` (optional): "name", "state", or "all" (default: "all")

**Response:**
```json
{
  "destinations": [
    {
      "id": "uuid",
      "name": "Jaipur City Palace & Old City",
      "state": "Rajasthan",
      ...
    }
  ],
  "total": 5,
  "query": "Jaipur"
}
```

#### Get Destinations by State
```http
GET /api/v1/destinations/state/Rajasthan
```

#### Get Destination by ID
```http
GET /api/v1/destinations/{destination_id}
```

#### Get Destination with Full Details
```http
GET /api/v1/destinations/{destination_id}/details
```

**Response includes:**
- All destination info
- Related hotels
- Related restaurants
- Related attractions

```json
{
  "id": "uuid",
  "name": "Taj Mahal",
  ...,
  "hotels": [
    {
      "id": "uuid",
      "destination_id": "uuid",
      "name": "The Oberoi Amarvilas, Agra",
      "price_range": "Luxury",
      "rating": 4.8,
      "amenities": ["WiFi", "Swimming Pool", "Spa"]
    }
  ],
  "restaurants": [...],
  "attractions": [...]
}
```

### Hotels

#### Get Hotels by Destination
```http
GET /api/v1/destinations/{destination_id}/hotels
```

#### Get Hotel by ID
```http
GET /api/v1/destinations/hotels/{hotel_id}
```

### Restaurants

#### Get Restaurants by Destination
```http
GET /api/v1/destinations/{destination_id}/restaurants
```

#### Get Restaurant by ID
```http
GET /api/v1/destinations/restaurants/{restaurant_id}
```

### Attractions

#### Get Attractions by Destination
```http
GET /api/v1/destinations/{destination_id}/attractions
```

### Chat History

#### Save Chat Message
```http
POST /api/v1/chat-history/save
Content-Type: application/json

{
  "user_id": "user123",
  "message": "Tell me about the best beaches in Goa",
  "response": "Here are the best beaches in Goa...",
  "destination_id": "destination-uuid" (optional)
}
```

**Response:**
```json
{
  "id": "uuid",
  "user_id": "user123",
  "message": "Tell me about the best beaches in Goa",
  "response": "Here are the best beaches in Goa...",
  "destination_id": "destination-uuid",
  "created_at": "2024-03-03T10:30:00Z"
}
```

#### Get Chat History
```http
GET /api/v1/chat-history/{user_id}?limit=50
```

**Query Parameters:**
- `limit` (optional): Number of messages (1-500, default: 50)

#### Get Chat History for Specific Destination
```http
GET /api/v1/chat-history/{user_id}/destination/{destination_id}?limit=20
```

#### Delete Chat History
```http
DELETE /api/v1/chat-history/{user_id}
```

---

## Environment Configuration

### Required Variables

```env
# Supabase
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Groq (for AI chat)
GROQ_API_KEY=gsk_xxxxxxxxxxxxx
GROQ_MODEL=llama-3-70b-versatile

# OpenWeather (for weather data)
OPENWEATHER_API_KEY=xxxxxxxxxxxxx
```

### Optional Variables

```env
DEBUG=True
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
ALLOWED_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
```

---

## Database Schema

### Tables

#### destinations
- `id` (UUID, PK)
- `name` (VARCHAR)
- `state` (VARCHAR)
- `description` (TEXT)
- `image_url` (TEXT)
- `best_season` (VARCHAR)
- `entry_fee` (NUMERIC)
- `rating` (NUMERIC, 0-5)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

#### hotels
- `id` (UUID, PK)
- `destination_id` (UUID, FK)
- `name` (VARCHAR)
- `price_range` (VARCHAR)
- `rating` (NUMERIC, 0-5)
- `amenities` (TEXT[])
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

#### restaurants
- `id` (UUID, PK)
- `destination_id` (UUID, FK)
- `name` (VARCHAR)
- `cuisine_type` (VARCHAR)
- `price_range` (VARCHAR)
- `rating` (NUMERIC, 0-5)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

#### attractions
- `id` (UUID, PK)
- `destination_id` (UUID, FK)
- `name` (VARCHAR)
- `type` (VARCHAR)
- `timings` (VARCHAR)
- `entry_fee` (NUMERIC)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

#### chat_history
- `id` (UUID, PK)
- `user_id` (VARCHAR)
- `message` (TEXT)
- `response` (TEXT)
- `destination_id` (UUID, FK, nullable)
- `created_at` (TIMESTAMP)

---

## Error Handling

### Common Error Responses

#### 404 Not Found
```json
{
  "detail": "Destination xyz not found"
}
```

#### 400 Bad Request
```json
{
  "detail": "Search query must be at least 2 characters"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Failed to fetch destinations: <error message>"
}
```

### Error Scenarios

1. **Supabase not configured**: Returns empty lists with warning logs
2. **Invalid query parameter**: Returns 400 with validation error
3. **Database connection fails**: Returns 500 with error details
4. **Chat history table missing**: Returns warning and attempts to save anyway

---

## Usage Examples

### Python Backend Integration

```python
from app.services.supabase_service import get_supabase_service

# Get the service instance
supabase = get_supabase_service()

# Fetch all destinations
destinations = await supabase.get_all_destinations()

# Search destinations
results = await supabase.search_destinations("Jaipur", search_type="name")

# Get destination with details
destination = await supabase.get_destination_with_details(destination_id)

# Save chat message
chat_msg = await supabase.save_chat_message(
    user_id="user123",
    message="Tell me about Taj Mahal",
    response="The Taj Mahal is...",
    destination_id=destination_id
)

# Get chat history
history = await supabase.get_chat_history("user123", limit=50)
```

### cURL Examples

#### Get All Destinations
```bash
curl -X GET "http://localhost:8000/api/v1/destinations" \
  -H "Accept: application/json"
```

#### Search Destinations
```bash
curl -X GET "http://localhost:8000/api/v1/destinations/search?query=Goa&search_type=name" \
  -H "Accept: application/json"
```

#### Get Destination with Details
```bash
curl -X GET "http://localhost:8000/api/v1/destinations/{destination_id}/details" \
  -H "Accept: application/json"
```

#### Save Chat Message
```bash
curl -X POST "http://localhost:8000/api/v1/chat-history/save" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "message": "Tell me about Goa beaches",
    "response": "Goa has beautiful beaches...",
    "destination_id": "destination-uuid"
  }'
```

#### Get Chat History
```bash
curl -X GET "http://localhost:8000/api/v1/chat-history/user123?limit=20" \
  -H "Accept: application/json"
```

### JavaScript/Frontend Integration

```javascript
// Fetch all destinations
const response = await fetch('http://localhost:8000/api/v1/destinations');
const destinations = await response.json();

// Search destinations
const searchResponse = await fetch(
  'http://localhost:8000/api/v1/destinations/search?query=Jaipur&search_type=all'
);
const results = await searchResponse.json();

// Get destination with details
const detailsResponse = await fetch(
  `http://localhost:8000/api/v1/destinations/${destinationId}/details`
);
const details = await detailsResponse.json();

// Save chat message
const saveResponse = await fetch(
  'http://localhost:8000/api/v1/chat-history/save',
  {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: 'user123',
      message: 'Tell me about Taj Mahal',
      response: 'The Taj Mahal is...',
      destination_id: destinationId
    })
  }
);
const savedMessage = await saveResponse.json();

// Get chat history
const historyResponse = await fetch(
  'http://localhost:8000/api/v1/chat-history/user123?limit=50'
);
const history = await historyResponse.json();
```

---

## Troubleshooting

### Issue: "No module named 'supabase'"

**Solution:**
```bash
pip install supabase==2.4.3
```

### Issue: Supabase credentials not configured

**Solution:**
1. Ensure `.env` file exists in the backend directory
2. Add `SUPABASE_URL` and `SUPABASE_KEY`
3. Restart the backend server

### Issue: Chat history table not found

**Solution:**
1. Run the `supabase_schema.sql` file in Supabase SQL Editor
2. This creates the `chat_history` table automatically

### Issue: CORS errors in frontend

**Solution:**
Update `ALLOWED_ORIGINS` in `.env`:
```env
ALLOWED_ORIGINS=["http://localhost:5173", "http://localhost:3000", "your-frontend-url"]
```

---

## Logging

All Supabase operations are logged with appropriate levels:

- **INFO**: Successful operations
- **WARNING**: Non-critical issues (e.g., missing data)
- **ERROR**: Failed operations with error details

Check the backend console output for detailed logs.

---

## Next Steps

1. ✅ Set up Supabase project
2. ✅ Configure environment variables
3. ✅ Run database schema
4. ✅ Start the backend server
5. Test the API endpoints using Swagger UI at `/docs`
6. Integrate with frontend

---

## Support

For issues with:
- **Supabase**: Visit [Supabase Docs](https://supabase.com/docs)
- **FastAPI**: Visit [FastAPI Docs](https://fastapi.tiangolo.com/)
- **Chat/Weather**: Check GROQ and OpenWeather configuration
