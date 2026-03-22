# ⚡ Groq Integration - Quick Setup Checklist

## ✅ 5-Minute Setup

Follow these exact steps to get Groq API working:

### Step 1: Get API Key (2 minutes)
- [ ] Visit https://console.groq.com
- [ ] Sign up or login
- [ ] Go to API Keys section
- [ ] Create new API key
- [ ] Copy the key (starts with `gsk_`)

### Step 2: Configure Backend (2 minutes)
```bash
cd backend
```

- [ ] Create `.env` file:
```bash
cp .env.example .env
```

- [ ] Edit `backend/.env`:
```
GROQ_API_KEY=gsk_YOUR_KEY_HERE
GROQ_MODEL=llama-3-70b-versatile
SERVER_HOST=127.0.0.1
SERVER_PORT=8000
DEBUG=True
```

### Step 3: Install & Start (1 minute)
```bash
# Install Groq SDK
pip install -r requirements.txt

# Start backend
python main.py
```

### Step 4: Test It Works (1 minute)
```bash
# In another terminal
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Tell me about Paris tourism"}'
```

✅ You should see a response from LLaMA 3!

---

## 📁 What Was Added

### New Files
```
backend/
├── app/session_manager.py       ← Conversation history
├── GROQ_INTEGRATION_GUIDE.md    ← Full guide (this file)
└── GROQ_SETUP_CHECKLIST.md      ← Quick steps
```

### Modified Files
```
backend/
├── requirements.txt             ← Added groq==0.4.2
├── app/config.py               ← Added GROQ_API_KEY setting
├── app/routes/chat.py          ← Complete rewrite with Groq
└── .env.example                ← Added GROQ_API_KEY example
```

---

## 🧪 Verification Steps

### 1. Check Installation
```bash
python -c "import groq; print('✓ Groq SDK installed')"
```

### 2. Check API Key
```bash
python -c "from app.config import get_settings; s = get_settings(); print(f'✓ API Key configured: {bool(s.groq_api_key)}')"
```

### 3. Check Backend Health
```bash
curl http://localhost:8000/api/v1/chat/health
```

Should return:
```json
{
  "status": "healthy",
  "groq_api_configured": true,
  "groq_model": "llama-3-70b-versatile",
  "active_sessions": 0,
  "max_sessions": 100
}
```

### 4. Send Test Message
```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, I am planning a trip"}'
```

Should return:
```json
{
  "response": "Great! I'd be happy to help...",
  "status": "success",
  "session_id": "...",
  "message_count": 2
}
```

---

## 🎯 Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/chat/message` | Send message & get response |
| GET | `/api/v1/chat/session/{id}/history` | View conversation |
| DELETE | `/api/v1/chat/session/{id}` | Clear history |
| POST | `/api/v1/chat/session/new` | Create new session |
| GET | `/api/v1/chat/health` | Check service status |

---

## 🔧 Common Issues

| Issue | Solution |
|-------|----------|
| "groq module not found" | Run `pip install groq==0.4.2` |
| "API key not configured" | Add `GROQ_API_KEY=...` to `.env` |
| "Connection timeout" | Check internet & Groq API status |
| "Rate limit exceeded" | Wait 30 seconds, try again |
| Empty response | Normal for Groq API (1-2 sec) |

---

## 📋 System Prompt

The bot uses this prompt for all responses:

```
You are an expert tourism guide assistant.
Help with: destinations, hotels, food, transport, weather, itineraries.
```

### Customize It

Edit `backend/app/routes/chat.py`, find `SYSTEM_PROMPT` variable and update it.

---

## 💡 Features

✅ **Conversation History** - Context-aware responses
✅ **Multiple Sessions** - Independent conversations
✅ **Error Handling** - Graceful failure messages
✅ **Structured Response** - JSON with metadata
✅ **Session Cleanup** - Auto-remove old sessions
✅ **Rate Limiting** - Groq's free tier limits apply

---

## 🎓 Example Usage

### Python
```python
import requests

# Send first message
r1 = requests.post('http://localhost:8000/api/v1/chat/message', 
                   json={'text': 'Tell me about Paris'})
session = r1.json()['session_id']

# Send follow-up (bot remembers context!)
r2 = requests.post('http://localhost:8000/api/v1/chat/message',
                   json={'text': 'How much money should I bring?',
                         'session_id': session})
print(r2.json()['response'])
```

### JavaScript/Frontend
```javascript
// Create session
const createSession = async () => {
  const res = await fetch('/api/v1/chat/session/new', {method: 'POST'});
  return (await res.json()).session_id;
};

// Send message
const sendMessage = async (text, sessionId) => {
  const res = await fetch('/api/v1/chat/message', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text, session_id: sessionId})
  });
  return await res.json();
};

// Usage
(async () => {
  const sid = await createSession();
  const resp = await sendMessage('Hello!', sid);
  console.log(resp.response);
})();
```

---

## 📊 Architecture

```
User Input (Frontend)
    ↓
/api/v1/chat/message (POST)
    ↓
chat.py:send_message()
    ↓
SessionManager (get history)
    ↓
call_groq_api()
    ↓
Groq LLaMA 3 API
    ↓
response → SessionManager (save)
    ↓
MessageResponse JSON
    ↓
Frontend displays
```

---

## 🚀 What's Next

1. **Test thoroughly** - Follow "Verification Steps" above
2. **Connect frontend** - Update React to send session_id
3. **Monitor performance** - Check response times
4. **Deploy backend** - Push to production with API key in secrets
5. **Scale as needed** - Groq handles 1000s of requests/day free

---

## 📚 Full Documentation

For complete details, see: `GROQ_INTEGRATION_GUIDE.md`

Quick reference above covers 90% of common use cases.

---

## ⚠️ Important Notes

1. **Never share your API key** - Keep it in .env, never in git
2. **Rate limits** - Free tier ~1 req/sec
3. **Session cleanup** - Max 100 concurrent sessions
4. **Context size** - Last 20 messages per session
5. **Restart required** - Change .env → restart `python main.py`

---

**Status: ✅ Ready to use!**

Start backend with `python main.py` and test with curl or your frontend.

Questions? See `GROQ_INTEGRATION_GUIDE.md` for detailed answers.
