from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routes import chat, health, weather, destinations, chat_history, itinerary, vector_db_routes, rag

# Create FastAPI app
app = FastAPI(
    title="Tourism Guide Chatbot API",
    description="API for Tourism Guide Chatbot",
    version="1.0.0"
)

# Get settings
settings = get_settings()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(chat.router, prefix=settings.api_prefix)
app.include_router(weather.router, prefix=settings.api_prefix)
app.include_router(destinations.router, prefix=settings.api_prefix)
app.include_router(chat_history.router, prefix=settings.api_prefix)
app.include_router(itinerary.router, prefix=settings.api_prefix)
app.include_router(vector_db_routes.router)

# Include RAG router if successfully imported
if rag is not None:
    app.include_router(rag.router)
    print("✅ RAG routes registered")
else:
    print("⚠️  RAG routes not available")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Tourism Guide Chatbot API",
        "version": settings.app_version,
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 Tourism Guide Chatbot Backend Starting...")
    print("="*60)
    print(f"📍 API will be available at: http://localhost:8000")
    print(f"📚 API Docs (Swagger): http://localhost:8000/docs")
    print(f"📖 Alternative Docs (ReDoc): http://localhost:8000/redoc")
    print("="*60)
    print("💡 Tip: Use http://localhost:8000 NOT http://0.0.0.0:8000")
    print("="*60 + "\n")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",  # Changed from 0.0.0.0 to localhost for easier access
        port=8000,
        reload=True
    )
