# Supabase Integration Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React)                         │
│  - UI Components                                            │
│  - Chat Interface                                           │
│  - Destination Display                                      │
│  - Hotel/Restaurant Search                                  │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ HTTP/REST API
                   │
┌──────────────────▼──────────────────────────────────────────┐
│            FASTAPI BACKEND (Python)                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Routes Layer                                       │   │
│  │  ├── /api/v1/destinations ──┐                       │   │
│  │  ├── /api/v1/chat-history ──┼──> HTTP Responses   │   │
│  │  └── /docs (Swagger UI) ────┘                       │   │
│  └────────────┬────────────────────────────────────────┘   │
│               │                                             │
│  ┌────────────▼────────────────────────────────────────┐   │
│  │  Service Layer                                      │   │
│  │  ┌────────────────────────────────────────────┐    │   │
│  │  │  SupabaseService                          │    │   │
│  │  ├── get_all_destinations()                  │    │   │
│  │  ├── search_destinations()                   │    │   │
│  │  ├── get_hotels_by_destination()             │    │   │
│  │  ├── get_restaurants_by_destination()        │    │   │
│  │  ├── get_attractions_by_destination()        │    │   │
│  │  ├── save_chat_message()                     │    │   │
│  │  ├── get_chat_history()                      │    │   │
│  │  └── delete_chat_history()                   │    │   │
│  │  └────────────────────────────────────────────┘    │   │
│  └────────────┬─────────────────────────────────────┘   │
│               │                                          │
│  ┌────────────▼─────────────────────────────────────┐   │
│  │  Models Layer (Pydantic)                        │   │
│  │  ├── Destination                               │   │
│  │  ├── Hotel                                      │   │
│  │  ├── Restaurant                                │   │
│  │  ├── Attraction                                │   │
│  │  └── ChatMessage                               │   │
│  └────────────────────────────────────────────────┘   │
└─────────────────────┬────────────────────────────────┘
                      │
                      │ Supabase SDK
                      │ (PostgreSQL + REST)
                      │
┌─────────────────────▼────────────────────────────────────────┐
│              SUPABASE (Cloud Database)                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  PostgreSQL Database                               │   │
│  │                                                      │   │
│  │  ┌──────────────┐  ┌──────────────┐                │   │
│  │  │ destinations │  │ hotels       │                │   │
│  │  ├── id (PK)    │  ├── id (PK)    │                │   │
│  │  ├── name       │  ├── dest_id(FK)│                │   │
│  │  ├── state      │  ├── name       │                │   │
│  │  ├── rating     │  └── rating     │                │   │
│  │  └── ...        │  └── ...        │                │   │
│  │  └──────────────┘  └──────────────┘                │   │
│  │                                                      │   │
│  │  ┌──────────────┐  ┌──────────────┐                │   │
│  │  │ restaurants  │  │ attractions  │                │   │
│  │  ├── id (PK)    │  ├── id (PK)    │                │   │
│  │  ├── dest_id(FK)│  ├── dest_id(FK)│                │   │
│  │  ├── name       │  ├── name       │                │   │
│  │  ├── cuisine    │  ├── type       │                │   │
│  │  └── ...        │  └── ...        │                │   │
│  │  └──────────────┘  └──────────────┘                │   │
│  │                                                      │   │
│  │  ┌──────────────────────────────┐                  │   │
│  │  │ chat_history                 │                  │   │
│  │  ├── id (PK)                    │                  │   │
│  │  ├── user_id                    │                  │   │
│  │  ├── message                    │                  │   │
│  │  ├── response                   │                  │   │
│  │  ├── destination_id (FK)        │                  │   │
│  │  └── created_at                 │                  │   │
│  │  └──────────────────────────────┘                  │   │
│  │                                                      │   │
│  │  Indexes:                                           │   │
│  │  ├── idx_destinations_state                        │   │
│  │  ├── idx_hotels_destination                        │   │
│  │  ├── idx_chat_history_user_id                      │   │
│  │  └── ... (8 more indexes)                          │   │
│  │                                                      │   │
│  │  Features:                                          │   │
│  │  ├── UUID primary keys                             │   │
│  │  ├── Foreign key relationships                      │   │
│  │  ├── Timestamps (created_at, updated_at)           │   │
│  │  ├── Constraints (ratings 0-5, etc.)               │   │
│  │  └── Row Level Security (RLS) ready                │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  Additional Features:                                   │
│  ├── Real-time subscriptions (available)                │
│  ├── Authentication hooks (available)                   │
│  ├── Audit logs (enabled)                               │
│  └── Backups (automated)                                │
└──────────────────────────────────────────────────────────┘
```

## Data Flow Example

### Get Destination with Details

```
User Request
    │
    ▼
GET /api/v1/destinations/{id}/details
    │
    ▼
FastAPI Router (destinations.py)
    │
    ▼
SupabaseService.get_destination_with_details()
    ├─► get_destination_by_id(id)
    │       │
    │       ▼
    │   Supabase: SELECT * FROM destinations WHERE id = {id}
    │       │
    │       ▼
    │   Returns: Destination object
    │
    ├─► get_hotels_by_destination(id)
    │       │
    │       ▼
    │   Supabase: SELECT * FROM hotels WHERE destination_id = {id}
    │       │
    │       ▼
    │   Returns: List[Hotel]
    │
    ├─► get_restaurants_by_destination(id)
    │       │
    │       ▼
    │   Supabase: SELECT * FROM restaurants WHERE destination_id = {id}
    │       │
    │       ▼
    │   Returns: List[Restaurant]
    │
    └─► get_attractions_by_destination(id)
            │
            ▼
        Supabase: SELECT * FROM attractions WHERE destination_id = {id}
            │
            ▼
        Returns: List[Attraction]
    │
    ▼
Combine Results
    │
    ▼
DestinationWithDetails(
    destination + hotels + restaurants + attractions
)
    │
    ▼
JSON Response (Pydantic serialization)
    │
    ▼
Frontend receives complete destination data
```

### Save Chat Message

```
User sends message
    │
    ▼
POST /api/v1/chat-history/save
{
  "user_id": "user123",
  "message": "Tell me about Goa",
  "response": "Goa is a beach destination..."
}
    │
    ▼
FastAPI Router (chat_history.py)
    │
    ├─► Validate request with SaveChatRequest model
    │       │
    │       ▼
    │   Pydantic validation
    │       │
    │       ▼
    │   Check: user_id not empty
    │   Check: message not empty
    │   Check: response not empty
    │
    ▼
SupabaseService.save_chat_message()
    │
    ▼
Insert into chat_history table
    │
    Supabase: INSERT INTO chat_history
             (user_id, message, response, destination_id, created_at)
             VALUES (...)
    │
    ▼
Database returns saved row with ID and timestamp
    │
    ▼
ChatMessage object created and returned
    │
    ▼
JSON Response sent to frontend
    │
    ▼
Frontend stores message in display
```

## Error Handling Flow

```
API Request
    │
    ▼
Try {
    ├─► Validate inputs
    │   
    ├─► Execute database operation
    │   ├─► Supabase API call
    │   │   ├─► Success? → Return data
    │   │   │
    │   │   └─► APIError?
    │   │       ├─► Log error
    │   │       └─► Catch and handle
    │   │
    │   └─► Network error?
    │       ├─► Log error
    │       └─► Return None/[]
    │
    └─► Handle exceptions
        ├─► Validation error → 400 Bad Request
        ├─► Not found → 404 Not Found
        ├─► Database error → 500 Internal Error
        └─► Log with details

} Catch {
    ├─► Log error details
    ├─► Return user-friendly message
    ├─► Preserve service state
    └─► Alert monitoring if critical
}
    │
    ▼
HTTP Response
    ├─► Success (200) with data
    ├─► Client error (400/404) with message
    └─► Server error (500) with details
```

## API Request Flow

```
Browser/Frontend
        │
        ▼
    HTTP Request
        │
        ├─► Headers: Content-Type, Authorization, etc.
        ├─► Path: /api/v1/destinations/search
        ├─► Query: ?query=Jaipur&search_type=name
        └─► Body: (optional) JSON data
        │
        ▼
FastAPI Application
        │
        ├─► CORS Middleware
        │   └─► Check allowed origins
        │
        ├─► Route Matching
        │   └─► Find correct router/endpoint
        │
        ├─► Request Validation
        │   ├─► Query parameter validation
        │   ├─► Path parameter validation
        │   └─► Body validation (if POST)
        │
        ├─► Dependency Injection
        │   └─► get_supabase_service() → SupabaseService
        │
        ├─► Handler Execution
        │   └─► async def search_destinations(...)
        │
        └─► Response Generation
            ├─► Pydantic model serialization
            └─► JSON response
        │
        ▼
HTTP Response (200/400/404/500)
        │
        ├─► Headers: Content-Type: application/json
        ├─► Body: JSON data or error message
        └─► Status code
        │
        ▼
Browser/Frontend
        │
        ▼
JavaScript fetch receives response
        │
        ▼
Application state updated
        │
        ▼
UI re-renders with new data
```

## File Organization

```
backend/
├── app/
│   ├── config.py ─────────────► Settings (including Supabase)
│   ├── models/
│   │   └── supabase_models.py ─► Pydantic models (type safety)
│   ├── services/
│   │   └── supabase_service.py ─► Main service class (all DB ops)
│   ├── routes/
│   │   ├── destinations.py ────► Destination endpoints
│   │   └── chat_history.py ────► Chat endpoints
│   └── __init__.py
├── main.py ────────────────────► App setup + route registration
├── requirements.txt ───────────► Dependencies (includes supabase)
├── supabase_schema.sql ────────► Database schema + sample data
├── chat_history_schema.sql ────► Chat history table (optional)
├── supabase_examples.py ───────► Runnable examples
└── SUPABASE_INTEGRATION_GUIDE.md ─► Complete documentation
```

## Technology Stack

```
Frontend:
  ├── React
  ├── Vite
  └── Tailwind CSS

Backend:
  ├── FastAPI (Python web framework)
  ├── Uvicorn (ASGI server)
  ├── Pydantic (validation)
  └── asyncio (async/await)

Database:
  ├── Supabase (managed PostgreSQL)
  └── PostgreSQL (relational database)

SDK/Libraries:
  ├── supabase-py (Supabase SDK)
  ├── postgrest (query builder)
  └── python-dateutil (datetime handling)

Tools:
  ├── Swagger/OpenAPI (API docs)
  ├── pytest (testing)
  └── Pydantic (type hints)
```

## Deployment Architecture

```
Development:
    Frontend (localhost:5173)
         │
         ▼
    Backend (localhost:8000)
         │
         ▼
    Supabase (Cloud)

Production:
    CDN/Static Hosting (Vercel/Netlify)
    Frontend
         │
         ▼
    API Gateway
         │
         ▼
    Cloud Functions/Containers
    Backend (FastAPI)
         │
         ▼
    Supabase (Cloud PostgreSQL)
         │
         ▼
    Database + Backups
```

## Data Relationships

```
destinations
    │
    ├──► hotels (1:N)
    │    - destination_id (FK)
    │
    ├──► restaurants (1:N)
    │    - destination_id (FK)
    │
    ├──► attractions (1:N)
    │    - destination_id (FK)
    │
    └──► chat_history (1:N)
         - destination_id (FK) [optional]

chat_history
    └──► destinations (N:1)
         - destination_id (FK)
```

## Security Layers

```
1. Environment Variables
   └─► Secrets in .env (not in code)

2. Supabase RLS
   └─► Row Level Security policies (optional)

3. CORS
   └─► Allowed origins in FastAPI

4. Input Validation
   └─► Pydantic models validate all inputs

5. Type Safety
   └─► Type hints prevent errors

6. Error Handling
   └─► No sensitive data in error messages

7. API Keys
   └─► Anon key (public, scoped)
```

This architecture provides a scalable, maintainable, and production-ready system for the Tourism Guide Chatbot!
