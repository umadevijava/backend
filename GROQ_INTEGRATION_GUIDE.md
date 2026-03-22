# 🚀 Groq API Integration Guide

## Overview

The Tourism Guide Chatbot backend now integrates with **Groq API** (LLaMA 3) for intelligent, context-aware responses. This guide walks you through:

1. Getting a Groq API key
2. Installing dependencies
3. Configuring the backend
4. Testing the integration
5. Understanding the implementation

## 📋 Prerequisites

- Python 3.8+
- Groq API account (free)
- FastAPI backend running locally or deployed

## Step 1: Get Groq API Key

### 1.1 Create Groq Account

1. Visit [console.groq.com](https://console.groq.com)
2. Sign up for a free account
3. Verify your email

### 1.2 Generate API Key

1. Go to **API Keys** section
2. Click **Create New API Key**
3. Copy the API key (save it somewhere safe!)
4. You'll only see it once - don't lose it!

### 1.3 Model Available

- **Model:** `llama-3-70b-versatile`
- **Type:** Open source LLaMA 3 with 70 billion parameters
- **Speed:** Very fast (optimized for inference)
- **Cost:** Free tier with rate limits

## Step 2: Install Dependencies

### 2.1 Update Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This installs the Groq SDK (`groq==0.4.2`)

### 2.2 Verify Installation

```bash
python -c "import groq; print(groq.__version__)"
```

## Step 3: Configure Backend

### 3.1 Create .env File

Copy `.env.example` to `.env`:

```bash
cd backend
cp .env.example .env
```

### 3.2 Add Groq API Key

Edit `backend/.env`:

```env
# Groq API Configuration
GROQ_API_KEY=gsk_your_actual_key_here_replace_with_real_key
GROQ_MODEL=llama-3-70b-versatile

# Other settings...
DEBUG=True
SERVER_HOST=127.0.0.1
SERVER_PORT=8000
```

**IMPORTANT:** Replace `gsk_your_actual_key_here_replace_with_real_key` with your actual API key!

### 3.3 Verify Configuration

```bash
# Check if .env is loaded
python -c "from app.config import get_settings; s = get_settings(); print(f'API Key configured: {bool(s.groq_api_key)}')"
```

Should print: `API Key configured: True`

## Step 4: Start Backend

### 4.1 Run Development Server

```bash
cd backend
python main.py
```

You should see:

```
============================================================
🚀 Tourism Guide Chatbot Backend Starting...
============================================================
📍 API will be available at: http://localhost:8000
📚 API Docs (Swagger): http://localhost:8000/docs
📖 Alternative Docs (ReDoc): http://localhost:8000/redoc
============================================================
💡 Tip: Use http://localhost:8000 NOT http://0.0.0.0:8000
============================================================
```

### 4.2 Check Health Status

```bash
curl http://localhost:8000/api/v1/chat/health
```

Response:

```json
{
  "status": "healthy",
  "groq_api_configured": true,
  "groq_model": "llama-3-70b-versatile",
  "active_sessions": 0,
  "max_sessions": 100
}
```

## Step 5: Test Chat Endpoint

### 5.1 Test with cURL

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "What are the best months to visit Paris?"}'
```

### 5.2 Test with Python

```python
import requests
import json

url = "http://localhost:8000/api/v1/chat/message"
payload = {
    "text": "What are the best months to visit Paris?",
}

response = requests.post(url, json=payload)
print(json.dumps(response.json(), indent=2))
```

### 5.3 Expected Response

```json
{
  "response": "Paris is best visited during spring (April-June) and fall (September-October)...",
  "status": "success",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message_count": 2,
  "error": null
}
```

## Step 6: Test Conversation History

### 6.1 Send First Message

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "I want to visit Paris"}'
```

Note the `session_id` in the response.

### 6.2 Send Follow-up Message

Use the same `session_id` from the first response:

```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "text": "How much should I budget?",
    "session_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

The bot now knows you want to visit Paris and can answer contextually!

### 6.3 View Conversation History

```bash
curl http://localhost:8000/api/v1/chat/session/550e8400-e29b-41d4-a716-446655440000/history
```

Response shows entire conversation:

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message_count": 4,
  "history": [
    {
      "role": "user",
      "content": "I want to visit Paris"
    },
    {
      "role": "assistant",
      "content": "Paris is a wonderful choice..."
    },
    {
      "role": "user",
      "content": "How much should I budget?"
    },
    {
      "role": "assistant",
      "content": "For Paris, a typical budget..."
    }
  ],
  "status": "success"
}
```

## Architecture Overview

### New Components

```
backend/
├── app/
│   ├── routes/
│   │   └── chat.py              ✅ Updated with Groq integration
│   ├── config.py                ✅ Updated with GROQ_API_KEY
│   └── session_manager.py       ✅ NEW - Conversation history
├── requirements.txt             ✅ Updated - Added groq
├── .env.example                 ✅ Updated - Added GROQ_API_KEY
└── main.py
```

### How It Works

```
User Message
    ↓
Frontend sends JSON to /api/v1/chat/message
    ↓
FastAPI receives request (MessageRequest model)
    ↓
Get or create session (SessionManager)
    ↓
Call call_groq_api() function
    ↓
Retrieve conversation history from session
    ↓
Send to Groq API with:
  - System prompt (tourism guide)
  - Conversation history
  - User message
    ↓
Groq processes with LLaMA 3
    ↓
Return response
    ↓
Save user message + response to session history
    ↓
Return MessageResponse with:
  - Bot response
  - Session ID
  - Message count
  - Status
    ↓
Frontend displays conversation
```

## New Endpoints

### Send Message with Session

**POST** `/api/v1/chat/message`

Request:
```json
{
  "text": "Your question here",
  "session_id": "optional-session-id"  // Omit for new session
}
```

Response:
```json
{
  "response": "Assistant response",
  "status": "success",
  "session_id": "uuid-here",
  "message_count": 2,
  "error": null
}
```

### Get Conversation History

**GET** `/api/v1/chat/session/{session_id}/history`

Response:
```json
{
  "session_id": "uuid",
  "message_count": 4,
  "history": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "status": "success"
}
```

### Clear Session History

**DELETE** `/api/v1/chat/session/{session_id}`

Response:
```json
{
  "session_id": "uuid",
  "status": "success",
  "message": "Session history cleared"
}
```

### Create New Session

**POST** `/api/v1/chat/session/new`

Response:
```json
{
  "session_id": "uuid",
  "status": "success"
}
```

### Check Chat Health

**GET** `/api/v1/chat/health`

Response:
```json
{
  "status": "healthy",
  "groq_api_configured": true,
  "groq_model": "llama-3-70b-versatile",
  "active_sessions": 5,
  "max_sessions": 100
}
```

## Session Management

### How Sessions Work

1. **First Message**: No session_id provided
   - System creates new session
   - Returns session_id in response
   
2. **Follow-up Messages**: Provide session_id
   - System retrieves existing conversation
   - Adds new messages to history
   - Groq sees full context

3. **Auto-cleanup**: Max 100 sessions
   - Oldest inactive sessions removed
   - Max 20 messages per session
   - Prevents memory overflow

### Session Lifecycle

```
Create Session
    ↓
Add Message 1
    ↓
Add Message 2 (context = Message 1 + 2)
    ↓
Add Message 3 (context = Message 1 + 2 + 3)
    ↓
[Max 20 messages - older messages trimmed]
    ↓
Clear or Delete Session
```

## System Prompt

The bot uses this system prompt:

```
You are an expert tourism guide assistant. You help users with:
- Travel destinations and attractions
- Hotels and accommodations
- Food and restaurants
- Transportation and directions
- Weather and climate information
- Itinerary planning and recommendations

Provide helpful, accurate, and personalized travel advice. 
Be enthusiastic about helping travelers discover new places. 
If you don't know something specific, admit it honestly and 
suggest how the user can find that information.

Keep responses concise but informative. For destination 
recommendations, consider the user's interests and budget when mentioned.
```

To customize:
1. Edit `SYSTEM_PROMPT` in `backend/app/routes/chat.py`
2. Restart the server
3. New sessions will use updated prompt

## Error Handling

### No API Key

If `GROQ_API_KEY` not set:

Request:
```json
{"text": "Hello"}
```

Response (500 error):
```json
{
  "response": "An unexpected error occurred...",
  "status": "error",
  "session_id": "",
  "error": "Groq API key not configured..."
}
```

### API Rate Limit

If you exceed rate limits:

Response:
```json
{
  "response": "An unexpected error occurred...",
  "status": "error",
  "session_id": "uuid",
  "error": "Rate limit exceeded"
}
```

**Solution:** Wait a few seconds and retry

### Invalid Session

Request:
```bash
GET /api/v1/chat/session/invalid-uuid/history
```

Response (404 error):
```json
{
  "detail": "Session not found"
}
```

## Troubleshooting

### Issue: "Groq API key not configured"

**Solution:**
1. Check `.env` file exists and has `GROQ_API_KEY=...`
2. Restart backend server
3. Verify key format: `gsk_...` (start with gsk_)

### Issue: "Rate limit exceeded"

**Solution:**
1. Groq free tier has rate limits (~1 request/second)
2. Wait a few seconds between requests
3. Consider using lower `max_tokens` value

### Issue: "Module groq not found"

**Solution:**
```bash
pip install groq==0.4.2
```

### Issue: "Connection timeout"

**Solution:**
1. Check internet connection
2. Verify Groq API is accessible
3. Check your firewall/VPN settings

### Issue: Empty or short responses

**Solution:**
1. Check `max_tokens=1024` in chat.py (can reduce)
2. Verify conversation history is maintained
3. Try different questions to verify system works

## Frontend Integration

### Quick Test in Browser DevTools

```javascript
// Create session
const sessionRes = await fetch('http://localhost:8000/api/v1/chat/session/new', {
  method: 'POST'
});
const {session_id} = await sessionRes.json();
console.log('Session:', session_id);

// Send message
const msgRes = await fetch('http://localhost:8000/api/v1/chat/message', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    text: 'Tell me about Paris',
    session_id
  })
});
const result = await msgRes.json();
console.log('Response:', result.response);
```

### Update Frontend API Service

In your React/frontend code:

```javascript
const chatService = {
  async sendMessage(text, sessionId = null) {
    const response = await fetch('/api/v1/chat/message', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text, session_id: sessionId})
    });
    return response.json();
  },
  
  async getHistory(sessionId) {
    const response = await fetch(`/api/v1/chat/session/${sessionId}/history`);
    return response.json();
  }
};
```

## Performance Benchmarks

### Response Times (typical)

- First message: 2-3 seconds (includes API call)
- Follow-up messages: 2-3 seconds (with history)
- History retrieval: < 100ms

### Groq API Speed

- Model: LLaMA 3 70B (optimized)
- Average tokens/second: 40-80
- 1024 tokens: ~13-26 seconds max

## Limits & Quotas

### Free Tier

- Rate limit: ~1 request/second
- Max tokens per request: 4096
- Models available: llama-3-70b-versatile
- Cost: Free

### Session Manager

- Max concurrent sessions: 100
- Max messages per session: 20
- Auto-cleanup: Oldest inactive sessions
- Memory overhead: Minimal (~1KB per session)

## Testing Checklist

- [ ] `.env` file created with GROQ_API_KEY
- [ ] Backend installed dependencies: `pip install -r requirements.txt`
- [ ] Backend starts: `python main.py`
- [ ] Health check passes: `curl http://localhost:8000/api/v1/chat/health`
- [ ] Can send message and get response
- [ ] Session ID is returned
- [ ] Follow-up message includes history context
- [ ] Can retrieve conversation history
- [ ] Can clear session history
- [ ] Can create new session
- [ ] Frontend connects and sends messages
- [ ] Multiple conversations work independently

## Next Steps

1. **Test the backend** - Follow Step 5 above
2. **Connect frontend** - Update React components to use session_id
3. **Monitor logs** - Watch backend output for errors
4. **Scale up** - Deploy backend with proper API key security
5. **Fine-tune** - Adjust system prompt and parameters as needed

---

## Quick Reference

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env
cp .env.example .env
# Edit .env and add GROQ_API_KEY

# Start backend
python main.py

# Test endpoint
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello!"}'
```

---

Happy chatting with LLaMA 3! 🚀
