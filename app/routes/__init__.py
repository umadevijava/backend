# Routes package
from . import chat, health, weather, destinations, chat_history, itinerary, vector_db_routes

# Try to import RAG routes (may not be available due to dependencies)
try:
    from . import rag
except ImportError as e:
    print(f"⚠️  RAG routes not available: {str(e)[:100]}")
    rag = None

__all__ = ["chat", "health", "weather", "destinations", "chat_history", "itinerary", "vector_db_routes", "rag"]
