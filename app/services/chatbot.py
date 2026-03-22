"""Main ChatBot class with intent detection, RAG, and intelligent routing"""

import logging
from typing import Optional, List, Dict, Any

from app.services.intent_detector import get_intent_detector, IntentType
from app.services.tourism_router import get_tourism_router
from app.services.response_formatter import get_response_formatter
from app.services.rag_manager import get_rag_service

logger = logging.getLogger(__name__)


class ChatBot:
    """
    Main chatbot class for handling tourism-related queries.
    
    Features:
    - Intent detection (destination, hotel, restaurant, weather, itinerary, transport)
    - RAG (Retrieval-Augmented Generation) for accurate tourist place information
    - Intelligent routing to appropriate data sources
    - Natural response formatting using Groq LLaMA 3
    - Fallback to general responses for unclear intents
    """
    
    def __init__(self):
        """Initialize chatbot with intent detector, router, RAG, and formatter"""
        self.name = "Tourism Guide Bot"
        self.intent_detector = get_intent_detector()
        self.tourism_router = get_tourism_router()
        self.response_formatter = get_response_formatter()
        self.rag_service = get_rag_service()
        logger.info("🤖 Tourism Guide ChatBot initialized with RAG support")
        
        # Log RAG statistics
        try:
            stats = self.rag_service.get_statistics()
            logger.info(f"📚 RAG Database: {stats['total_places']} places loaded")
        except Exception as e:
            logger.warning(f"⚠️ RAG initialization warning: {str(e)}")
    
    async def process_message(self, user_input: str) -> str:
        """
        Process user message and return intelligent response.
        
        Flow:
        1. Detect user intent (destination, hotel, food, weather, etc.)
        2. Search RAG database for Andhra Pradesh tourist places
        3. Route to appropriate data source if RAG doesn't have it
        4. Format response using Groq LLaMA 3
        5. Fallback to general LLM if no specific data found
        
        Args:
            user_input: User's message
            
        Returns:
            Bot's response
        """
        try:
            if not user_input or len(user_input.strip()) == 0:
                return "Hello! I'm your tourism guide. Ask me about tourist places in Andhra Pradesh, hotels, restaurants, or travel plans!"
            
            # Step 0: Try RAG search for Andhra Pradesh tourist places
            rag_context = self._search_rag_database(user_input)
            if rag_context:
                logger.info(f"Found {len(rag_context)} matching places in RAG database")
                return await self._format_rag_response(user_input, rag_context)
            
            # Step 1: Detect intent
            logger.info(f"Processing message: {user_input[:50]}...")
            detected_intent = self.intent_detector.detect_intent(user_input)
            logger.info(
                f"Intent: {detected_intent.intent.value} "
                f"(confidence: {detected_intent.confidence:.2f})"
            )
            
            # Step 2: Route and fetch relevant data
            tourism_data = None
            if detected_intent.intent != IntentType.GENERAL:
                tourism_data = await self.tourism_router.route_and_fetch(
                    detected_intent
                )
                if tourism_data:
                    logger.info(f"Fetched data from: {', '.join(tourism_data.sources)}")
            
            # Step 3: Format response using LLM
            response = await self.response_formatter.format_response(
                tourism_data, user_input
            )
            
            logger.info(f"Generated response (length: {len(response)})")
            return response
        
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            return (
                "I apologize for the error. Could you please rephrase your question? "
                "I'm here to help with tourist places in Andhra Pradesh, hotels, restaurants, and travel planning!"
            )
    
    def _search_rag_database(self, query: str) -> List[Dict[str, Any]]:
        """
        Search the RAG database for tourist places matching the query.
        
        Args:
            query: User's query
            
        Returns:
            List of matching places from RAG database
        """
        try:
            if not self.rag_service or not self.rag_service.places_data:
                logger.warning("⚠️ RAG service or places data not available")
                return []
            
            query_lower = query.lower()
            
            # Keywords that suggest a tourism/place query
            tourism_keywords = [
                "place", "places", "tourist", "destination", "attractions", 
                "visit", "see", "tell", "about", "describe", "temple", "beach",
                "fort", "monument", "know", "locate", "where", "what", "how"
            ]
            
            # Andhra Pradesh related keywords
            ap_keywords = [
                "andhra pradesh", "ap", "telugu", "tirupati", "visakhapatnam",
                "visakapatnam", "hyderabad", "rajahmundry", "vizag", "krishna",
                "godavari", "chittoor", "kurnool", "nellore", "ongole", "guntur",
                "tenali", "vijayawada", "warangal", "srikakulam", "vizianagaram",
                "kadapa", "anantapur", "kakinada"
            ]
            
            # Check if query contains tourism keywords
            has_tourism_keywords = any(keyword in query_lower for keyword in tourism_keywords)
            
            # Check if query is about Andhra Pradesh
            is_ap_query = any(keyword in query_lower for keyword in ap_keywords)
            
            # Search if it's a tourism query OR mentions AP
            if not (has_tourism_keywords or is_ap_query):
                logger.info(f"Query doesn't match tourism/AP keywords: {query}")
                return []
            
            # Search using RAG service
            logger.info(f"🔍 Searching RAG database for: {query}")
            results = self.rag_service.search_places(query, top_k=5)
            
            if results:
                logger.info(f"✅ Found {len(results)} places in RAG database")
            else:
                logger.info(f"⚠️ No RAG results found for: {query}")
            
            return results
            
        except Exception as e:
            logger.warning(f"⚠️ RAG search error: {str(e)}", exc_info=True)
            return []
    
    async def _format_rag_response(self, query: str, places: List[Dict[str, Any]]) -> str:
        """
        Format response based on RAG results.
        
        Args:
            query: Original user query
            places: List of matching places from RAG
            
        Returns:
            Formatted response
        """
        try:
            if not places:
                # Try to provide helpful response even without exact matches
                return await self._provide_helpful_tourism_response(query)
            
            # Create detailed context from RAG results
            context_parts = []
            for place in places:
                part = f"""
📍 **{place.get('name', 'Unknown Place')}**
  • Location: {place.get('location', 'Andhra Pradesh')}
  • Type: {place.get('type', 'Tourist Attraction')}
  • Details: {place.get('description', 'A beautiful tourist destination')}
"""
                context_parts.append(part)
            
            context = "\n".join(context_parts)
            
            # Use LLM to format the response naturally
            system_prompt = """You are an enthusiastic and knowledgeable tourism guide for Andhra Pradesh. 
Your role is to provide accurate, engaging, and informative responses about tourist places and attractions.
- Be conversational and friendly in tone
- Include specific details from the provided information
- Explain why these places are worth visiting
- Suggest what visitors can see and do there
- Mention the best time to visit if relevant
- Use an engaging tone that makes the destination appealing"""
            
            user_message = f"""The user asked: "{query}"

Here are the matching tourist places from our database:
{context}

Please provide a detailed, engaging response about these places. Explain why they are interesting, what visitors can see and do there, and any other relevant information that would help someone decide to visit. Be conversational and enthusiastic."""
            
            if not self.response_formatter.groq_client:
                # Fallback if Groq not available
                places_list = "\n".join([
                    f"🏛️ {p.get('name', 'Unknown')} ({p.get('type', 'Tourist Attraction')})\n   Located in {p.get('location', 'Andhra Pradesh')}\n   {p.get('description', '')[:150]}..."
                    for p in places
                ])
                return f"Great question! Here are the places that match your interest:\n\n{places_list}\n\nWould you like to know more about any of these?"
            
            try:
                response = self.response_formatter.groq_client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message},
                    ],
                    model=self.response_formatter.model,
                    temperature=0.7,
                    max_tokens=600,
                    top_p=0.9,
                )
                
                formatted_response = response.choices[0].message.content
                logger.info(f"✅ Generated RAG response ({len(formatted_response)} chars)")
                return formatted_response
            except Exception as e:
                logger.warning(f"⚠️ Groq API error: {str(e)}, using fallback format")
                # Fallback response
                places_list = "\n".join([
                    f"🏛️ **{p.get('name')}** - {p.get('description', '')[:150]}"
                    for p in places
                ])
                return f"Here's information about places that match '{query}':\n\n{places_list}\n\nWould you like to know more?"
            
        except Exception as e:
            logger.error(f"Error formatting RAG response: {str(e)}", exc_info=True)
            return "I found some interesting places, but encountered an error formatting the details. Could you please rephrase your question?"
    
    async def _provide_helpful_tourism_response(self, query: str) -> str:
        """
        Provide helpful response when RAG doesn't have specific matches.
        
        Args:
            query: Original user query
            
        Returns:
            Helpful tourism response
        """
        try:
            if not self.response_formatter.groq_client:
                return f"""I appreciate your interest in Andhra Pradesh! While I couldn't find specific matches for '{query}', 
                
Andhra Pradesh has amazing destinations including:
- 🛕 Sacred temples (Tirupati)
- 🏖️ Beautiful beaches (Visakhapatnam)
- 🏰 Historical monuments
- 🌄 Natural attractions

Ask me specifically about any of these areas or places!"""
            
            system_prompt = """You are a helpful tourism guide for Andhra Pradesh. 
The user's specific query didn't have exact matches in our database, 
but you should still provide helpful and encouraging information about Andhra Pradesh tourism.
Be conversational and suggest what they might find interesting."""
            
            user_message = f"""The user is interested in: "{query}"

While we didn't have specific matches, please provide helpful information about Andhra Pradesh tourism that might interest them.
Suggest places they could visit, types of attractions available, and encourage them to ask for more specific information."""
            
            response = self.response_formatter.groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                model=self.response_formatter.model,
                temperature=0.7,
                max_tokens=400,
                top_p=0.9,
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.warning(f"Error providing helpful response: {str(e)}")
            return f"""I appreciate your interest in Andhra Pradesh tourism! 

While I don't have specific information about '{query}', I can tell you that Andhra Pradesh offers:
- 🛕 Temple tourism (Tirupati, Vaidyanatha)
- 🏖️ Coastal attractions (Visakhapatnam beaches)
- 🏰 Historical sites (Ancient forts and monuments)
- 🌄 Natural wonders

What specific type of destination interests you most?"""
    
    def get_destination_info(self, destination_name: str) -> dict:
        """Get information about a destination (legacy method)."""
        return {
            "name": destination_name,
            "description": "A beautiful destination",
        }


# Initialize chatbot singleton
_chatbot: Optional[ChatBot] = None


def get_chatbot() -> ChatBot:
    """Get or create the ChatBot singleton"""
    global _chatbot
    if _chatbot is None:
        _chatbot = ChatBot()
    return _chatbot
