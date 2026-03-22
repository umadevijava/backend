# 🚀 QUICK START - FIXED BACKEND

## 📍 THE ISSUE (FIXED)

```
❌ WRONG:  http://0.0.0.0:8000  ← Server listens on this internally
✅ CORRECT: http://localhost:8000 ← Use this in your browser!
```

---

## ⚡ QUICK SETUP (5 minutes)

### Terminal 1: Backend
```bash
cd backend

# Fresh environment (recommended)
deactivate  # if already activated
rmdir venv
python -m venv venv
venv\Scripts\activate

# Install fixed dependencies
pip install -r requirements.txt

# Run backend
python main.py
```

**Expected output:**
```
============================================================
🚀 Tourism Guide Chatbot Backend Starting...
============================================================
📍 API will be available at: http://localhost:8000
📚 API Docs (Swagger): http://localhost:8000/docs
============================================================
```

✅ **Backend is ready!** Access at: **http://localhost:8000**

---

### Terminal 2: Frontend
```bash
cd frontend
npm install  # or npm i
npm run dev
```

**You'll see:**
```
  Local:   http://localhost:5173/
```

✅ **Frontend is ready!** Visit: **http://localhost:5173**

---

## ✨ Test it!

1. **Backend Health Check**  
   Visit: http://localhost:8000  
   You should see: Welcome message with API version

2. **API Documentation**  
   Visit: http://localhost:8000/docs  
   You can test endpoints here

3. **Chat UI**  
   Visit: http://localhost:5173  
   Start chatting! (if backend is running)

---

## 📋 What Was Fixed

| Issue | Fix |
|-------|-----|
| `0.0.0.0:8000` doesn't work | Changed to `localhost:8000` |
| Dependency conflicts | Updated all to compatible versions |
| Unclear instructions | Added startup banner with helpful info |

---

## 🔗 Both Running?

**Backend**: http://localhost:8000/docs  
**Frontend**: http://localhost:5173  

Both should be running in separate terminals!

---

## ❓ Still Getting Errors?

### "Port 8000 already in use"
```bash
# Kill it (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or just pick different port
python -c "import uvicorn; uvicorn.run('main:app', host='127.0.0.1', port=8001)"
```

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt --upgrade
```

### "404 errors from frontend"
1. Check backend is running: http://localhost:8000 (should work)
2. Check browser console: F12 → Network tab
3. Verify API path: `/api/v1/chat/message`

---

## 📚 Documentation

- **Main Guide**: `../README.md`
- **Backend Fix**: `SETUP_FIX.md`
- **Complete Setup**: `../README.md`

---

## 🎉 You're all set!

```bash
# Terminal 1
cd backend && venv\Scripts\activate && python main.py

# Terminal 2 (in new terminal)
cd frontend && npm run dev
```

Then open: **http://localhost:5173** 🌍✈️
