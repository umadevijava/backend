# Backend CORS Configuration - Code Examples

This file shows the exact code changes needed in your FastAPI backend to support Vercel frontend.

## 📍 File: `backend/main.py`

### Current Code (Basic CORS)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Current basic CORS configuration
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

### Updated Code - Option 1: Environment Variables (Recommended)

Replace the CORS configuration section with:

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ===== CORS CONFIGURATION FOR PRODUCTION =====
# Get CORS origins from environment variable
# Format: "origin1,origin2,origin3" (comma-separated)
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
)

# Clean and split origins
allowed_origins = [
    origin.strip() 
    for origin in CORS_ORIGINS.split(",") 
    if origin.strip()
]

print(f"[CORS] Configured allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,        # Origins list from env
    allow_credentials=True,                # Allow cookies/auth headers
    allow_methods=["*"],                   # Allow all HTTP methods
    allow_headers=["*"],                   # Allow all headers
    expose_headers=["*"],                  # Expose all response headers
    max_age=3600,                          # Cache preflight for 1 hour
)
```

### Updated Code - Option 2: Environment + Vercel Domain

Add after the CORS configuration:

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ===== CORS CONFIGURATION FOR PRODUCTION =====
# Base origins from environment
CORS_ORIGINS_STR = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
)

allowed_origins = [
    origin.strip() 
    for origin in CORS_ORIGINS_STR.split(",") 
    if origin.strip()
]

# Add Vercel frontend domain if specified in environment
VERCEL_DOMAIN = os.getenv("VERCEL_FRONTEND_URL")
if VERCEL_DOMAIN and VERCEL_DOMAIN not in allowed_origins:
    allowed_origins.append(VERCEL_DOMAIN)
    print(f"[CORS] Added Vercel domain: {VERCEL_DOMAIN}")

# Add custom domains if specified
CUSTOM_DOMAIN = os.getenv("CUSTOM_DOMAIN")
if CUSTOM_DOMAIN and CUSTOM_DOMAIN not in allowed_origins:
    allowed_origins.append(CUSTOM_DOMAIN)
    print(f"[CORS] Added custom domain: {CUSTOM_DOMAIN}")

print(f"[CORS] Final allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
```

### Updated Code - Option 3: Environment-Based (Development vs Production)

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ===== ENVIRONMENT-BASED CORS CONFIGURATION =====
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

if ENVIRONMENT == "production":
    # Production: Only specific origins
    allowed_origins = [
        "https://tourism-chatbot-xyz.vercel.app",  # Vercel app
        "https://www.yourdomain.com",               # Custom domain
        os.getenv("VERCEL_FRONTEND_URL"),           # From env
    ]
    # Filter out None values
    allowed_origins = [o for o in allowed_origins if o]
    
elif ENVIRONMENT == "staging":
    # Staging: More permissive
    allowed_origins = [
        "https://staging.vercel.app",
        "http://localhost:3000",
        "http://localhost:5173",
    ]
    
else:  # development
    # Development: Local development origins
    allowed_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

print(f"[CORS] Environment: {ENVIRONMENT}")
print(f"[CORS] Allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
```

## 🔧 Where to Add This in main.py

Here's the full file structure showing where CORS middleware should go:

```python
"""
FastAPI backend for Tourism Guide Chatbot
"""

import logging
import os  # ← ADD THIS IMPORT
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # ← ADD THIS IMPORT
from fastapi.openapi.utils import get_openapi

from app.config import get_settings
from app.routes import chat, destinations, weather, itinerary

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Tourism Guide Chatbot API",
    version="1.0.0",
    description="API for tourism destination recommendations and itinerary generation"
)

# ===== CORS CONFIGURATION (ADD THIS SECTION) =====
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://localhost:5173"
)

allowed_origins = [
    origin.strip() 
    for origin in CORS_ORIGINS.split(",") 
    if origin.strip()
]

print(f"[CORS] Configured allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
# ===== END CORS CONFIGURATION =====

# Register routers
app.include_router(chat.router)
app.include_router(destinations.router)
app.include_router(weather.router)
app.include_router(itinerary.router)

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Tourism Guide Chatbot API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}
```

## 🚀 Deployment Configuration

### On Render Backend - Environment Variables

Set these on your Render service:

**Settings → Environment:**

```
CORS_ORIGINS=http://localhost:5173,https://tourism-chatbot-xyz.vercel.app
ENVIRONMENT=production
VERCEL_FRONTEND_URL=https://tourism-chatbot-xyz.vercel.app
```

### Local Development

**Create `.env` in backend directory:**

```bash
CORS_ORIGINS=http://localhost:5173
ENVIRONMENT=development
```

**Or set when running:**

```bash
CORS_ORIGINS="http://localhost:5173" python main.py
```

## ✅ Testing CORS After Changes

### Test 1: Check Headers Response

```bash
# Terminal 1: Start backend
cd backend
CORS_ORIGINS="http://localhost:5173" python main.py

# Terminal 2: Test CORS headers
curl -i http://localhost:8000/api/v1/chat/message \
  -X OPTIONS \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: POST"
```

**Expected response includes:**
```
Access-Control-Allow-Origin: http://localhost:5173
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: *
Access-Control-Allow-Credentials: true
```

### Test 2: From Browser Console

```javascript
// Paste this in browser console (F12 → Console)
fetch('http://localhost:8000/api/v1/chat/message', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ text: 'Test', session_id: null })
})
.then(r => {
  console.log('Status:', r.status);
  console.log('CORS headers:');
  console.log('  Allow-Origin:', r.headers.get('Access-Control-Allow-Origin'));
  console.log('  Allow-Credentials:', r.headers.get('Access-Control-Allow-Credentials'));
  return r.json();
})
.then(d => console.log('✅ Success:', d))
.catch(e => console.error('❌ Error:', e))
```

**Expected output:**
```
Status: 200
CORS headers:
  Allow-Origin: http://localhost:5173
  Allow-Credentials: true
✅ Success: {response: "...", status: "success", ...}
```

## 📋 Final Verification Checklist

After implementing CORS configuration:

- [ ] Code updated in `backend/main.py`
- [ ] `import os` added
- [ ] CORSMiddleware imported
- [ ] CORS middleware added before route handlers
- [ ] Tested locally with `CORS_ORIGINS` environment variable
- [ ] No errors in backend logs
- [ ] Backend deployed to Render
- [ ] `CORS_ORIGINS` environment variable set on Render
- [ ] Vercel domain added to `CORS_ORIGINS`
- [ ] Frontend deployed to Vercel
- [ ] No CORS errors in browser console
- [ ] API requests successful with 200 status
- [ ] CORS headers present in responses

## 🎯 Quick Copy-Paste Solution

If you want the quickest solution, use **Option 1** above:

1. Open `backend/main.py`
2. Add `import os` to imports
3. Replace CORS configuration section with Option 1 code
4. Save and commit
5. Set on Render:
   ```
   CORS_ORIGINS=http://localhost:5173,https://your-app.vercel.app
   ```
6. Force redeploy on Render
7. Test from Vercel frontend

Done! ✅

---

**Questions? See the main CORS_CONFIGURATION_GUIDE.md for more details.**
