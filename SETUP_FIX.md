# 🔧 Backend Setup Fix Guide

## ✅ Issue Fixed

The backend was running on `0.0.0.0:8000`, but that address cannot be accessed directly in a browser. The solution is to use `localhost:8000` instead.

---

## 📋 What Was Fixed

### 1. ✅ Updated requirements.txt
**Fixed dependency conflicts** by updating to compatible versions:
- FastAPI: 0.104.1 → 0.109.0
- Uvicorn: 0.24.0 → 0.27.0 (with standard extras)
- Pydantic: uncommented and set to 2.5.0
- Other packages updated for compatibility
- Added colorama for better terminal colors

### 2. ✅ Updated main.py
**Better server configuration and helpful logging**:
- Changed host from `0.0.0.0` to `127.0.0.1` (localhost)
- Added colorful startup banner with helpful information
- Clear instructions about which URL to use
- Auto-reload enabled for development

### 3. ✅ CORS Already Configured
The backend has proper CORS settings for frontend development:
```python
allowed_origins: ["http://localhost:5173", "http://localhost:3000"]
```

---

## 🚀 How to Setup & Run Now

### Step 1: Clean Install Dependencies
```bash
cd backend

# Deactivate current virtual environment
deactivate

# Remove old venv if it has conflicts
rmdir venv  # or rm -rf venv on macOS/Linux

# Create fresh virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # macOS/Linux

# Install fresh dependencies
pip install -r requirements.txt
```

### Step 2: Run the Backend
```bash
python main.py
```

### Expected Output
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

INFO:     Will watch for changes in these directories: ['D:\\TOURISM_GUIDE_CHATBOT\\backend']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### Step 3: Access the API

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | API home page ✅ |
| http://localhost:8000/docs | Swagger UI documentation ✅ |
| http://localhost:8000/redoc | ReDoc documentation ✅ |
| ❌ http://0.0.0.0:8000 | DON'T USE THIS - it won't work |

---

## ✅ Testing the Backend

### Test 1: Check Health
```bash
# In a new terminal
curl http://localhost:8000/
```

Expected response:
```json
{
  "message": "Welcome to Tourism Guide Chatbot API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

### Test 2: Try Chat Endpoint
```bash
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Tell me about Paris"}'
```

Expected response:
```json
{
  "response": "You asked: Tell me about Paris...",
  "status": "success"
}
```

### Test 3: Get Destinations
```bash
curl http://localhost:8000/api/v1/chat/destinations
```

---

## 🔗 Connecting Front & Backend

### Frontend (Terminal 1)
```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

### Backend (Terminal 2)
```bash
cd backend
venv\Scripts\activate
python main.py
# Runs on http://localhost:8000
```

### Frontend Auto-Proxy
The frontend's `vite.config.js` automatically proxies API calls:
- Frontend request: `/api/v1/chat/message`
- Proxies to: `http://localhost:8000/api/v1/chat/message`

---

## 🐛 Troubleshooting

### Error: "Module not found" or "ImportError"
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade --force-reinstall
```

### Error: "Port 8000 already in use"
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Error: "404 Not Found" in Frontend
1. Check backend is running on http://localhost:8000
2. Verify CORS is enabled (should be automatic)
3. Check browser console (F12) for actual error
4. Verify API endpoint path is correct

### Pydantic Import Error
```bash
# Make sure you're using the fixed requirements.txt
pip uninstall pydantic pydantic-settings -y
pip install -r requirements.txt
```

---

## 💡 Key Points

✅ **Use `http://localhost:8000`** in browser (not 0.0.0.0)  
✅ **0.0.0.0 is for server binding** (listening on all interfaces)  
✅ **Dependencies are now compatible** (no conflicts)  
✅ **CORS is configured** for frontend development  
✅ **Auto-reload enabled** for development  

---

## 📚 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | Health check/welcome |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc |
| POST | `/api/v1/chat/message` | Send message to chatbot |
| GET | `/api/v1/chat/destinations` | List destinations |
| GET | `/api/v1/chat/destination/{id}` | Get destination details |

---

## ✨ Next Steps

1. **Clean install** with new requirements.txt
2. **Run** `python main.py`
3. **Visit** http://localhost:8000 in browser
4. **Check** /docs for API documentation
5. **Run frontend** alongside backend
6. **Test the full UI** at http://localhost:5173

---

## 📝 Summary of Changes

| File | Change | Why |
|------|--------|-----|
| requirements.txt | Updated to compatible versions | Fix dependency conflicts |
| main.py | Changed host to 127.0.0.1 + logging | Easier localhost access + clear instructions |
| app/config.py | No changes (already correct) | CORS already configured properly |

---

**Everything should work now!** 🎉

Run these commands:
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate
python main.py

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Then visit: **http://localhost:5173** 🌍✈️
