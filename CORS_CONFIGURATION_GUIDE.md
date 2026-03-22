# Backend CORS Configuration for Vercel Frontend

This guide explains how to configure your FastAPI backend to accept requests from your Vercel frontend.

## 🔒 CORS (Cross-Origin Resource Sharing) Overview

When your Vercel frontend (e.g., `https://my-app.vercel.app`) makes requests to your backend (e.g., `https://my-backend.render.com`), the browser blocks the request unless the backend explicitly allows it.

**Error you'll see without proper CORS:**
```
Access to XMLHttpRequest at 'https://my-backend.render.com/api/v1/chat/message'
from origin 'https://my-app.vercel.app' has been blocked by CORS policy:
No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

## ✅ Solution: Update Backend CORS Configuration

### Current Configuration (from main.py)

Your backend likely has basic CORS setup:

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Current configuration - limited origins
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Updated Configuration for Production

Replace with this production-ready configuration:

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Get CORS origins from environment variable or use defaults
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
).split(",")

# Add your Vercel domain (can be set via environment variable)
VERCEL_FRONTEND_URL = os.getenv("VERCEL_FRONTEND_URL")
if VERCEL_FRONTEND_URL and VERCEL_FRONTEND_URL not in CORS_ORIGINS:
    CORS_ORIGINS.append(VERCEL_FRONTEND_URL)

# Clean up whitespace
CORS_ORIGINS = [origin.strip() for origin in CORS_ORIGINS if origin.strip()]

print(f"CORS Origins configured: {CORS_ORIGINS}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,  # Cache preflight requests for 1 hour
)
```

## 🔧 Configure on Render

If your backend is deployed on Render, set environment variables:

1. **Go to Render Dashboard**
2. **Select your service**
3. **Go to Settings**
4. **Find "Environment" section**
5. **Add/Update these variables:**

```
CORS_ORIGINS=http://localhost:5173,https://your-frontend.vercel.app
VERCEL_FRONTEND_URL=https://your-frontend.vercel.app
```

Example:
```
CORS_ORIGINS=http://localhost:5173,https://tourism-chatbot-xyz.vercel.app
VERCEL_FRONTEND_URL=https://tourism-chatbot-xyz.vercel.app
```

## 📋 Configuration Examples

### Option 1: Using Environment Variables (Recommended)

**backend/main.py:**
```python
import os
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configuration from environment
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
).split(",")

CORS_ORIGINS = [origin.strip() for origin in CORS_ORIGINS if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**On Render, set:**
```
CORS_ORIGINS=http://localhost:5173,https://your-app.vercel.app
```

### Option 2: Hard-coded for Production

**backend/main.py:**
```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

allowed_origins = [
    "http://localhost:3000",           # Local development
    "http://localhost:5173",           # Vite dev server
    "https://your-app.vercel.app",     # Your Vercel domain
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Option 3: Dynamic Based on Environment

**backend/main.py:**
```python
import os
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

ENV = os.getenv("ENVIRONMENT", "development")

if ENV == "development":
    allowed_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
elif ENV == "production":
    allowed_origins = [
        "https://your-app.vercel.app",
        "https://www.your-domain.com",
    ]
else:
    allowed_origins = ["*"]  # Allow all in testing

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🧪 Testing CORS Configuration

### Test from Browser Console

```javascript
// Test your backend CORS configuration
const backendURL = 'https://your-backend.render.com';

fetch(`${backendURL}/`, {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json'
  }
})
.then(response => {
  console.log('✅ CORS working!');
  console.log('Headers:', response.headers);
  return response.json();
})
.then(data => console.log('Response:', data))
.catch(error => {
  console.error('❌ CORS Error:', error);
  console.error('Error type:', error.name);
});
```

### Expected Success Response

```
✅ CORS working!
Headers: Headers { 
  access-control-allow-origin: "https://your-app.vercel.app",
  access-control-allow-credentials: "true",
  ...
}
```

### Common CORS Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `No 'Access-Control-Allow-Origin' header` | Backend doesn't allow your origin | Update CORS_ORIGINS |
| `Credentials mode is 'include'` | Missing `allow_credentials=True` | Set `allow_credentials=True` |
| `Method not allowed` | Wrong HTTP method in allow_methods | Ensure `["*"]` in allow_methods |
| `Preflight request failed` | OPTIONS method not allowed | Include OPTIONS in allow_methods |

## 🔄 Deployment Steps

### 1. Update Code Locally

**backend/main.py:**
```python
# Before
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]

# After
allowed_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
).split(",")
allowed_origins = [origin.strip() for origin in allowed_origins if origin.strip()]
```

### 2. Test Locally

```bash
cd backend

# Test with Vercel URL
export CORS_ORIGINS="http://localhost:5173,https://your-app.vercel.app"
python main.py

# Or test chat
curl -X POST http://localhost:8000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello","session_id":null}'
```

### 3. Push to GitHub

```bash
git add .
git commit -m "Configure CORS for Vercel deployment"
git push origin main
```

### 4. Update Render Environment

1. Go to Render Dashboard
2. Select your backend service
3. Settings → Environment
4. Add/Update:
   ```
   CORS_ORIGINS=http://localhost:5173,https://your-app.vercel.app
   ```
5. Click "Save"
6. Service will redeploy automatically

### 5. Verify in Vercel Frontend

1. Go to your Vercel frontend
2. Open browser DevTools (F12)
3. Go to Console tab
4. Try chat or any API action
5. Should see successful responses with no CORS errors

## 📊 CORS Headers Explained

The backend sends these headers:

```
Access-Control-Allow-Origin: https://your-app.vercel.app
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
Access-Control-Allow-Credentials: true
Access-Control-Max-Age: 3600
```

| Header | Purpose |
|--------|---------|
| `Allow-Origin` | Which domains can access the backend |
| `Allow-Methods` | Which HTTP methods are allowed |
| `Allow-Headers` | Which request headers are allowed |
| `Allow-Credentials` | Whether to include cookies/auth |
| `Max-Age` | How long to cache preflight requests |

## ⚠️ Security Notes

### Do NOT do this in production:
```python
# ❌ BAD - Allows ANY origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Don't do this!
)
```

### Do this instead:
```python
# ✅ GOOD - Only allow specific origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-app.vercel.app",
        "https://www.your-domain.com",
    ],
)
```

## 🔍 Debugging CORS Issues

### Check 1: Backend Middleware Order

Make sure CORS middleware is added before route handlers:

```python
# ✅ Correct
app.add_middleware(CORSMiddleware, ...)  # Add middleware first
app.include_router(chat.router)          # Then add routes

# ❌ Wrong
app.include_router(chat.router)
app.add_middleware(CORSMiddleware, ...)  # Too late!
```

### Check 2: Environment Variables Set

```bash
# On Render, verify variables are set
echo $CORS_ORIGINS  # Should show your origins
echo $VERCEL_FRONTEND_URL  # Should show your Vercel domain
```

### Check 3: Backend Redeployed

After changing CORS configuration:
1. Push code to GitHub
2. Wait for Render to automatically redeploy
3. Or manually trigger redeploy in Render Dashboard

### Check 4: Frontend Sends Correct URL

**frontend/.env:**
```
VITE_API_BASE_URL=https://your-backend.render.com  # Must match CORSOrigins
```

## 📞 Getting Your Vercel Domain

Your Vercel domain is displayed:
1. Vercel Dashboard → Your Project → Deployments
2. Top of the deployment card shows: `vercel-app-name-xyz.vercel.app`
3. Or find in Settings → Domains

## ✅ Verification Checklist

After configuring CORS:

- [ ] Backend code updated with environment variables
- [ ] `CORS_ORIGINS` environment variable set on Render
- [ ] Include your Vercel domain in CORS_ORIGINS
- [ ] Render service redeployed
- [ ] Frontend `.env` has correct backend URL
- [ ] Can open frontend in browser
- [ ] Can send chat messages without CORS errors
- [ ] Network tab shows successful API responses (200/201)
- [ ] No console errors about CORS

## 🎯 Quick Reference

### Environment Variables Needed

**On Render (Backend):**
```
CORS_ORIGINS=http://localhost:5173,https://tourism-chatbot-xyz.vercel.app
```

**On Vercel (Frontend):**
```
VITE_SUPABASE_URL=https://xxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGc...
VITE_API_BASE_URL=https://your-backend.render.com
```

### Code Changes Required

**backend/main.py** - Add to imports:
```python
import os
```

**Update CORS configuration to:**
```python
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

That's it! 🎉

---

**Need help? Check the troubleshooting section or review the code examples above.**
