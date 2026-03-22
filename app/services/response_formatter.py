"""Response formatter - Converts tourism data to natural chatbot responses using Groq LLaMA 3"""

import json
import logging
from typing import Optional, Dict, Any
from groq import Groq

from app.config import get_settings
from app.services.tourism_router import TourismData
from app.services.intent_detector import IntentType

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """
    Formats tourism data into natural language responses.
    Uses Groq LLaMA 3 to create engaging chatbot responses.
    """

    def __init__(self):
        """Initialize response formatter with Groq client"""
        settings = get_settings()
        self.groq_client = None
        if settings.groq_api_key:
            try:
                self.groq_client = Groq(api_key=settings.groq_api_key)
            except Exception as e:
                # Keep chatbot usable even if Groq client cannot initialize
                logger.warning(f"Groq client initialization failed: {str(e)}")
        self.model = settings.groq_model

    async def format_response(
        self, tourism_data: Optional[TourismData], user_query: str
    ) -> str:
        """
        Format tourism data into a natural response.
        
        Args:
            tourism_data: Data fetched from database
            user_query: Original user query
            
        Returns:
            Formatted response string
        """
        try:
            if not tourism_data:
                # No specific data found - use general LLM response
                return await self._get_general_response(user_query)
            
            # Create context-aware system prompt based on intent
            system_prompt = self._create_system_prompt(tourism_data.intent)
            
            # Format the data as context
            context = self._format_data_as_context(tourism_data)
            
            # Create message for LLM
            user_message = f"""
User Query: {user_query}

Available Data:
{context}

Please provide a helpful, friendly, and informative response based on the data above. 
If the data is relevant, incorporate specific details. Be conversational and engaging.
"""
            
            if not self.groq_client:
                logger.warning("Groq client not initialized, returning raw data")
                return self._format_raw_response(tourism_data)
            
            # Call Groq API to format response
            response = self.groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                model=self.model,
                temperature=0.7,
                max_tokens=500,
                top_p=0.9,
            )
            
            formatted_response = response.choices[0].message.content
            logger.info(f"Formatted response for {tourism_data.intent.value}")
            
            return formatted_response

        except Exception as e:
            logger.error(f"Error formatting response: {str(e)}")
            # Fallback to raw format
            if tourism_data:
                return self._format_raw_response(tourism_data)
            return self._format_raw_response_fallback(user_query)

    async def _get_general_response(self, user_query: str) -> str:
        """Get general LLM response when no specific data is available"""
        try:
            if self.groq_client:
                response = self.groq_client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": """You are a friendly and knowledgeable tourism guide assistant.
Help users with travel, destinations, hotels, restaurants, and experiences.
Be conversational, helpful, and enthusiastic about travel experiences.
If you don't have specific information, offer helpful suggestions or alternatives.""",
                        },
                        {"role": "user", "content": user_query},
                    ],
                    model=self.model,
                    temperature=0.8,
                    max_tokens=500,
                    top_p=0.9,
                )
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error getting general response from Groq: {str(e)}")
        
        # Fallback: generate a helpful response using pattern matching
        return self._generate_fallback_response(user_query)

    def _create_system_prompt(self, intent: IntentType) -> str:
        """Create a system prompt tailored to the detected intent"""
        
        base_prompt = """You are a knowledgeable and friendly tourism guide assistant. 
Your goal is to provide helpful, accurate, and engaging information about travel destinationsm, 
accommodations, dining, attractions, and travel logistics."""
        
        intent_specific = {
            IntentType.DESTINATION: """
Focus on providing interesting facts about the destination, its attractions, history, culture, 
and why it's worth visiting. Mention the best season to visit and highlight iconic landmarks.""",
            
            IntentType.HOTEL: """
Provide helpful information about accommodations. Discuss amenities, price ranges, quality ratings,
and help the user choose based on their budget and preferences. Mention location advantages.""",
            
            IntentType.RESTAURANT: """
Share enthusiastic details about the dining options. Describe cuisines, specialties, price ranges,
and ratings. Help users find restaurants that match their tastes and budget.""",
            
            IntentType.WEATHER: """
Discuss the climate and seasons at the destination. Provide information about when it's best to visit,
what to pack, and what weather conditions to expect during different times of the year.""",
            
            IntentType.ITINERARY: """
Help plan a comprehensive trip by suggesting a mix of attractions, dining experiences, and 
accommodations. Create a well-balanced itinerary that considers travel time and visitor interests.""",
            
            IntentType.TRANSPORT: """
Provide practical information about getting around. Discuss transportation options, distances,
travel times, and logistics. Be helpful and clear about travel routes and accessibility.""",
        }
        
        return base_prompt + intent_specific.get(intent, "")

    def _format_data_as_context(self, tourism_data: TourismData) -> str:
        """Format tourism data as readable context for the LLM"""
        try:
            context_parts = []
            
            # Add general info
            context_parts.append(f"User Query: {tourism_data.query}")
            context_parts.append(f"Intent: {tourism_data.intent.value.replace('_', ' ').title()}")
            
            if tourism_data.entity:
                context_parts.append(f"Location/Entity: {tourism_data.entity}")
            
            context_parts.append("---")
            
            # Format specific data based on intent
            if tourism_data.intent == IntentType.DESTINATION:
                context_parts.extend(self._format_destination_data(tourism_data.data))
            
            elif tourism_data.intent == IntentType.HOTEL:
                context_parts.extend(self._format_hotel_data(tourism_data.data))
            
            elif tourism_data.intent == IntentType.RESTAURANT:
                context_parts.extend(self._format_restaurant_data(tourism_data.data))
            
            elif tourism_data.intent == IntentType.WEATHER:
                context_parts.extend(self._format_weather_data(tourism_data.data))
            
            elif tourism_data.intent == IntentType.ITINERARY:
                context_parts.extend(self._format_itinerary_data(tourism_data.data))
            
            elif tourism_data.intent == IntentType.TRANSPORT:
                context_parts.extend(self._format_transport_data(tourism_data.data))
            
            return "\n".join(context_parts)

        except Exception as e:
            logger.error(f"Error formatting context: {str(e)}")
            return json.dumps(tourism_data.data, indent=2)

    def _format_destination_data(self, data: Dict[str, Any]) -> list:
        """Format destination data for context"""
        parts = ["DESTINATION INFORMATION:"]
        
        if data.get("destination"):
            dest = data["destination"]
            parts.append(f"- Name: {dest.get('name')}")
            parts.append(f"- State: {dest.get('state')}")
            parts.append(f"- Rating: {dest.get('rating')}/5")
            parts.append(f"- Best Season: {dest.get('best_season')}")
            parts.append(f"- Entry Fee: ${dest.get('entry_fee')}")
            if dest.get("description"):
                parts.append(f"- Description: {dest.get('description')[:200]}...")
        
        if data.get("hotels"):
            parts.append("\nRECOMMENDED HOTELS:")
            for hotel in data["hotels"][:3]:
                parts.append(
                    f"- {hotel.get('name')} ({hotel.get('price_range')}) - "
                    f"Rating: {hotel.get('rating')}/5"
                )
                if hotel.get("amenities"):
                    parts.append(f"  Amenities: {', '.join(hotel['amenities'][:3])}")
        
        if data.get("attractions"):
            parts.append("\nTOP ATTRACTIONS:")
            for attr in data["attractions"][:3]:
                parts.append(f"- {attr.get('name')} ({attr.get('type')})")
                if attr.get("entry_fee"):
                    parts.append(f"  Entry Fee: ${attr.get('entry_fee')}")
        
        return parts

    def _format_hotel_data(self, data: Dict[str, Any]) -> list:
        """Format hotel data for context"""
        parts = ["ACCOMMODATION OPTIONS:"]
        
        if data.get("destination"):
            parts.append(f"In {data['destination']}:")
        
        if data.get("hotels"):
            for hotel in data["hotels"]:
                parts.append(f"\n- {hotel.get('name')}")
                parts.append(f"  Price Range: {hotel.get('price_range')}")
                parts.append(f"  Rating: {hotel.get('rating')}/5")
                if hotel.get("amenities"):
                    parts.append(f"  Amenities: {', '.join(hotel['amenities'][:5])}")
        
        return parts

    def _format_restaurant_data(self, data: Dict[str, Any]) -> list:
        """Format restaurant data for context"""
        parts = ["DINING OPTIONS:"]
        
        if data.get("destination"):
            parts.append(f"In {data['destination']}:")
        
        if data.get("restaurants"):
            for restaurant in data["restaurants"]:
                parts.append(f"\n- {restaurant.get('name')}")
                parts.append(f"  Cuisine: {restaurant.get('cuisine_type')}")
                parts.append(f"  Price Range: {restaurant.get('price_range')}")
                parts.append(f"  Rating: {restaurant.get('rating')}/5")
        
        return parts

    def _format_weather_data(self, data: Dict[str, Any]) -> list:
        """Format weather and seasonal data for context"""
        parts = ["WEATHER & SEASONAL INFORMATION:"]
        
        if data.get("best_season"):
            parts.append(f"- Best Season to Visit: {data['best_season']}")
        
        if data.get("weather"):
            parts.append("\n- Current Weather Data:")
            for key, value in data["weather"].items():
                parts.append(f"  {key.title()}: {value}")
        
        return parts

    def _format_itinerary_data(self, data: Dict[str, Any]) -> list:
        """Format itinerary planning data for context"""
        parts = ["ITINERARY PLANNING DATA:"]
        
        if data.get("destination"):
            parts.append(f"Destination: {data['destination']}")
        
        if data.get("attractions"):
            parts.append("\nKey Attractions:")
            for attr in data["attractions"]:
                parts.append(f"- {attr.get('name')} ({attr.get('type')})")
                if attr.get("timings"):
                    parts.append(f"  Hours: {attr.get('timings')}")
        
        if data.get("restaurants"):
            parts.append("\nDining Options:")
            for rest in data["restaurants"][:5]:
                parts.append(f"- {rest.get('name')} ({rest.get('cuisine_type')})")
        
        if data.get("hotels"):
            parts.append("\nStay Options:")
            for hotel in data["hotels"][:3]:
                parts.append(f"- {hotel.get('name')} ({hotel.get('price_range')})")
        
        return parts

    def _format_transport_data(self, data: Dict[str, Any]) -> list:
        """Format transport and travel information for context"""
        parts = ["TRAVEL & TRANSPORT INFORMATION:"]
        
        if data.get("destinations"):
            parts.append("Key Destinations:")
            for dest in data["destinations"]:
                parts.append(f"- {dest.get('name')}, {dest.get('state')}")
        
        if data.get("travel_info"):
            parts.append(f"\n{data['travel_info']}")
        
        return parts

    def _format_raw_response(self, tourism_data: TourismData) -> str:
        """Fallback: format response without Groq API"""
        response_lines = [
            f"🗺️ **{tourism_data.intent.value.replace('_', ' ').title()}**\n"
        ]
        
        if tourism_data.entity:
            response_lines.append(f"📍 **{tourism_data.entity}**\n")
        
        response_lines.append(self._format_data_as_context(tourism_data))
        
        return "\n".join(response_lines)

    def _format_raw_response_fallback(self, user_query: str) -> str:
        """Fallback when no data and no Groq client"""
        return (
            f"I'd love to help with your question: {user_query}\n\n"
            "Please try asking about destinations, hotels, restaurants, or travel tips!"
        )

    def _generate_fallback_response(self, user_query: str) -> str:
        """Generate intelligent context-aware fallback response"""
        query_lower = user_query.lower()
        
        # Extract destination/topic from the query
        destination = self._extract_destination(query_lower)
        
        if destination:
            logger.info(f"Fallback Response - Destination: {destination}")
            query_type = self._detect_query_type(query_lower)
            
            if query_type == "description" or query_type == "info":
                return self._generate_destination_info(destination, user_query)
            elif query_type == "hotels":
                return self._generate_hotel_info(destination)
            elif query_type == "restaurants":
                return self._generate_restaurant_info(destination)
            elif query_type == "attractions":
                return self._generate_attractions_info(destination)
            elif query_type == "weather":
                return self._generate_weather_info(destination)
            elif query_type == "suggestions":
                return self._generate_suggestions(user_query)
            elif query_type == "itinerary":
                return self._generate_itinerary_info(destination, user_query)
            else:
                return self._generate_general_travel_response(user_query, destination)
        
        # If no destination found, give general travel response
        query_type = self._detect_query_type(query_lower)
        if query_type == "suggestions":
            return self._generate_suggestions(user_query)
        
        return self._generate_general_travel_response(user_query, "your destination")

    def _extract_destination(self, query_lower: str) -> str:
        """Extract destination name from query using smart pattern matching"""
        
        # Comprehensive destination database
        destinations_db = {
            # India
            "taj mahal": {"name": "Taj Mahal, Agra", "country": "India", "type": "Monument"},
            "agra": {"name": "Agra", "country": "India", "type": "City"},
            "tirupathi": {"name": "Tirupathi", "country": "India", "type": "Temple City"},
            "tirupati": {"name": "Tirupathi", "country": "India", "type": "Temple City"},
            "varanasi": {"name": "Varanasi", "country": "India", "type": "Spiritual"},
            "goa": {"name": "Goa", "country": "India", "type": "Beach"},
            "jaipur": {"name": "Jaipur", "country": "India", "type": "City"},
            "delhi": {"name": "Delhi", "country": "India", "type": "Capital"},
            "mumbai": {"name": "Mumbai", "country": "India", "type": "Metropolitan"},
            "bangalore": {"name": "Bangalore", "country": "India", "type": "City"},
            "kerala": {"name": "Kerala", "country": "India", "type": "Beach/Backwaters"},
            "himachal": {"name": "Himachal Pradesh", "country": "India", "type": "Mountains"},
            "shimla": {"name": "Shimla", "country": "India", "type": "Hill Station"},
            "manali": {"name": "Manali", "country": "India", "type": "Mountain"},
            "ladakh": {"name": "Ladakh", "country": "India", "type": "Mountains"},
            
            # Europe
            "paris": {"name": "Paris", "country": "France", "type": "City"},
            "france": {"name": "France", "country": "Europe", "type": "Country"},
            "london": {"name": "London", "country": "England", "type": "City"},
            "england": {"name": "England", "country": "Europe", "type": "Country"},
            "uk": {"name": "United Kingdom", "country": "Europe", "type": "Country"},
            "rome": {"name": "Rome", "country": "Italy", "type": "City"},
            "italy": {"name": "Italy", "country": "Europe", "type": "Country"},
            "venice": {"name": "Venice", "country": "Italy", "type": "City"},
            "barcelona": {"name": "Barcelona", "country": "Spain", "type": "City"},
            "spain": {"name": "Spain", "country": "Europe", "type": "Country"},
            "amsterdam": {"name": "Amsterdam", "country": "Netherlands", "type": "City"},
            "berlin": {"name": "Berlin", "country": "Germany", "type": "City"},
            "switzerland": {"name": "Switzerland", "country": "Europe", "type": "Country"},
            "zurich": {"name": "Zurich", "country": "Switzerland", "type": "City"},
            "greece": {"name": "Greece", "country": "Europe", "type": "Country"},
            "athens": {"name": "Athens", "country": "Greece", "type": "City"},
            "istanbul": {"name": "Istanbul", "country": "Turkey", "type": "City"},
            "portugal": {"name": "Portugal", "country": "Europe", "type": "Country"},
            "lisbon": {"name": "Lisbon", "country": "Portugal", "type": "City"},
            
            # Asia
            "tokyo": {"name": "Tokyo", "country": "Japan", "type": "City"},
            "japan": {"name": "Japan", "country": "Asia", "type": "Country"},
            "kyoto": {"name": "Kyoto", "country": "Japan", "type": "City"},
            "seoul": {"name": "Seoul", "country": "South Korea", "type": "City"},
            "thailand": {"name": "Thailand", "country": "Asia", "type": "Country"},
            "bangkok": {"name": "Bangkok", "country": "Thailand", "type": "City"},
            "phuket": {"name": "Phuket", "country": "Thailand", "type": "Beach"},
            "bali": {"name": "Bali", "country": "Indonesia", "type": "Island"},
            "singapore": {"name": "Singapore", "country": "Asia", "type": "City-State"},
            "hong kong": {"name": "Hong Kong", "country": "Asia", "type": "City"},
            "vietnam": {"name": "Vietnam", "country": "Asia", "type": "Country"},
            "hanoi": {"name": "Hanoi", "country": "Vietnam", "type": "City"},
            "cambodia": {"name": "Cambodia", "country": "Asia", "type": "Country"},
            "dubai": {"name": "Dubai", "country": "UAE", "type": "City"},
            "uae": {"name": "United Arab Emirates", "country": "Asia", "type": "Country"},
            "maldives": {"name": "Maldives", "country": "Asia", "type": "Island"},
            
            # Americas
            "new york": {"name": "New York", "country": "USA", "type": "City"},
            "usa": {"name": "USA", "country": "America", "type": "Country"},
            "los angeles": {"name": "Los Angeles", "country": "USA", "type": "City"},
            "chicago": {"name": "Chicago", "country": "USA", "type": "City"},
            "miami": {"name": "Miami", "country": "USA", "type": "City"},
            "las vegas": {"name": "Las Vegas", "country": "USA", "type": "City"},
            "san francisco": {"name": "San Francisco", "country": "USA", "type": "City"},
            "canada": {"name": "Canada", "country": "America", "type": "Country"},
            "toronto": {"name": "Toronto", "country": "Canada", "type": "City"},
            "vancouver": {"name": "Vancouver", "country": "Canada", "type": "City"},
            "mexico": {"name": "Mexico", "country": "America", "type": "Country"},
            "mexico city": {"name": "Mexico City", "country": "Mexico", "type": "City"},
            "rio": {"name": "Rio de Janeiro", "country": "Brazil", "type": "City"},
            "brazil": {"name": "Brazil", "country": "America", "type": "Country"},
            "buenos aires": {"name": "Buenos Aires", "country": "Argentina", "type": "City"},
            "peru": {"name": "Peru", "country": "America", "type": "Country"},
            
            # Africa
            "egypt": {"name": "Egypt", "country": "Africa", "type": "Country"},
            "cairo": {"name": "Cairo", "country": "Egypt", "type": "City"},
            "south africa": {"name": "South Africa", "country": "Africa", "type": "Country"},
            "cape town": {"name": "Cape Town", "country": "South Africa", "type": "City"},
            
            # Oceania
            "australia": {"name": "Australia", "country": "Oceania", "type": "Country"},
            "sydney": {"name": "Sydney", "country": "Australia", "type": "City"},
            "melbourne": {"name": "Melbourne", "country": "Australia", "type": "City"},
            "new zealand": {"name": "New Zealand", "country": "Oceania", "type": "Country"},
        }
        
        # Check for exact matches or partial matches
        query_words = query_lower.split()
        
        # Check 2-word combinations first
        for i in range(len(query_words) - 1):
            two_word = f"{query_words[i]} {query_words[i+1]}"
            if two_word in destinations_db:
                dest_info = destinations_db[two_word]
                return dest_info["name"]
        
        # Then check single words
        for word in query_words:
            if word in destinations_db:
                dest_info = destinations_db[word]
                return dest_info["name"]
        
        # If no match found, return a generic indicator
        return None

    def _get_destination_specific_response(self, destination: str, query_lower: str) -> str:
        """Generate a destination-specific response"""
        
        # India destinations
        if "taj mahal" in destination.lower() or "agra" in destination.lower():
            query_type = self._detect_query_type(query_lower)
            
            if "hotel" in query_lower or "stay" in query_lower:
                return """🏨 **Hotels in Agra (Taj Mahal Area)**

**LUXURY HOTELS:**
✨ Oberoi Amarvilas - 5-star, right across from Taj Mahal (₹20,000-50,000/night)
✨ ITC Mughal - Heritage hotel with Mughal architecture (₹15,000-40,000/night)
✨ The Oberoi Amarvilas - Premium river view (₹18,000-45,000/night)

**MID-RANGE HOTELS:**
⭐ Taj View Hotel - Budget-friendly with views (₹3,000-8,000/night)
⭐ Howard Johnson Plaza - Good amenities (₹4,000-10,000/night)
⭐ Hotel Amar - Central location (₹2,500-6,000/night)

**BUDGET OPTIONS:**
💰 Tourist Rest House - Basic but clean (₹1,500-3,000/night)
💰 Sheela Hotels - Budget friendly (₹1,000-2,500/night)

**BOOKING TIPS:**
✅ Book sunrise view rooms (6:00-7:00 AM best)
✅ Pre-book restaurants
✅ Ask for airport pickup
✅ Peak season: Oct-Feb

**RECOMMENDATION:**
If in budget: Taj View Hotel
If splurging: Oberoi Amarvilas (unforgettable!)"""
            
            elif "restaurant" in query_lower or "food" in query_lower or "eat" in query_lower:
                return """🍽️ **Best Dining in Agra**

**MUST-TRY DISHES:**
🥘 Biryani - Agra's signature dish
🍗 Mughlai Meat Dishes - Historic recipes
🍛 Paneer Tikka - Vegetarian specialty
🍞 Sheermal - Sweet bread

**RECOMMENDED RESTAURANTS:**

**FINE DINING:**
🍽️ Mumtaz Restaurant - Rooftop with Taj view (₹500-1000/person)
🍽️ Peshawri at ITC Mughal - Traditional Mughlai (₹800-1500/person)

**MID-RANGE:**
⭐ Bikanervala - Best biryani (₹250-400/person)
⭐ Parikrama - Circular restaurant, local vibe (₹300-500/person)

**BUDGET:**
💰 Joney's Place - Backpacker favorite (₹150-300/person)
💰 Street food in Taj Bazaar - Authentic (₹50-100 per item)

**LOCAL SPECIALTY:**
Try Petha (sweet) from Agra Bazaar - Famous souvenir!"""
            
            elif "attraction" in query_lower or "see" in query_lower or "do" in query_lower:
                return """🎫 **Things to See in Agra**

**MUST-SEE MAIN ATTRACTIONS:**
🏛️ **Taj Mahal** (TOP PRIORITY!)
- Sunrise (6:00 AM): Golden light, fewer crowds
- Sunset (6:00 PM): Orange hues, romantic
- Entry Fee: ₹50 (Indian), ₹1000 (Foreign)
- Time: 2-3 hours

🏰 **Agra Fort** - Mughal fortress
- Built by Akbar the Great
- Same ticket as Taj (₹40-1000)
- 1-2 hours to explore

🌳 **Mehtab Bagh** - Garden across river
- Best sunset views of Taj
- Entry: ₹100/200
- 1 hour visit

**OTHER ATTRACTIONS:**
⛪ Itimad-ud-Daulah (Baby Taj)
🕌 Jama Masjid
🛕 Ram Bagh (oldest Mughal garden)

**VISITOR ITINERARY:**
Day 1: Sunrise Taj + Rest
Day 2: Agra Fort + Fort Gardens + Sunset
Day 3: Mehtab Bagh + Local Market

**PHOTOGRAPHY SPOTS:**
📸 Taj Mahal East Gate (no crowds)
📸 Mehtab Bagh (opposite side)
📸 Agra Fort walls"""
            
            else:
                return """🏛️ **Complete Guide to Taj Mahal & Agra**

**THE MONUMENT:**
Taj Mahal is one of the 7 Wonders of the World! Built by Mughal Emperor Shah Jahan in memory of his beloved wife Mumtaz Mahal.

⏰ **VISITING HOURS:**
- Opens: 6:00 AM
- Closes: 7:00 PM
- Closed: Fridays & during Ramazan

💵 **ENTRY FEES:**
- Indians: ₹50
- Foreign Adults: ₹1,000
- Agra Fort: ₹40/1,000

🎟️ **BEST TIME TO VISIT:**
- **SUNRISE** (6:00-7:30 AM) - MOST MAGICAL!
- Sunset (5:00-6:30 PM) - Romantic
- Sunrise > Sunset > Afternoon

📍 **LOCATION:** Dihli Gate Side, Agra

🚗 **HOW TO REACH:**
- From Delhi: 3-4 hours by train/car
- From Airport: 12 km

⏳ **TIME REQUIRED:** 2-3 hours minimum

🌳 **NEARBY ATTRACTIONS:**
- Agra Fort
- Mehtab Bagh
- Itimad-ud-Daulah
- Ram Bagh gardens

🏨 **WHERE TO STAY:** Taj View area (best location)

**INSIDER TIPS:**
✅ Go sunrise for best experience
✅ Hire local guide (₹500-1000)
✅ Book tickets online to save time
✅ Wear comfortable shoes
✅ Bring camera/phone for photos

Would you like specific hotel, restaurant, or activity recommendations?"""
        
        elif "tirupathi" in destination.lower() or "tirupati" in destination.lower():
            return """🛕 **Tirupathi - Sacred Temple Destination**

**THE TEMPLE:**
Tirupathi is home to Sri Venkateswara Temple - one of the richest and most visited temples in the world!

📍 **LOCATION:** Andhra Pradesh, South India

✨ **KEY FACTS:**
- Ancient temple, 2300+ years old
- Built on Venkatachala Hills
- Over 1 million pilgrims yearly
- Famous for 'Laddu Prasadam' (holy sweet)
- UNESCO Recognition

🎫 **TEMPLE VISITING:**
- **Opening Hours:** 6:00 AM - 9:00 PM
- **Special Darshan:** Early morning (best experience)
- **Dress Code:** Conservative (no shorts/sleeveless)
- **Entry:** Free (darshan queue)

💷 **DARSHAN OPTIONS:**
- Free (₹0) - Long queue (3-5 hours)
- Special (₹50) - 30 min queue
- VIP (₹300) - 10-15 min queue  
- Balaji Darshan (₹500) - Express

🏨 **WHERE TO STAY:**
- Near Temple: TTD Guest Houses (budget)
- Town: Hotels in Tirupathi city
-Luxury: Hotels in Tirumala

🍽️ **MUST-EAT:**
🍘 **Laddu Prasadam** - Famous sweet (₹5-100)
- Must buy as souvenir!
🍛 South Indian food - Dosa, Idli, Sambar

🚗 **HOW TO REACH:**
- From Bangalore: 2.5 hours
- From Chennai: 2.5 hours
- From Hyderabad: 3.5 hours
- Direct flights available

⛰️ **NEARBY ATTRACTIONS:**
- Sri Padmavathi Temple (Tirupati)
- KailasGiri Hills (scenic)
- Chintamani Park
- Urban Forest

📋 **TEMPLE ETIQUETTE:**
✅ Dress modestly (long pants/skirt required)
✅ Remove shoes and bag
✅ Photography limited in sanctum
✅ Be respectful and quiet
✅ Follow queue rules

⏳ **TIME NEEDED:**
- Minimum: 4-5 hours (with darshan)
- Full experience: 1 day

🎒 **WHAT TO BRING:**
- Cash (no cards in temple)
- Comfortable clothes
- Walking shoes
- Sunscreen
- Water bottle

**INSIDER TIPS:**
✅ Visit weekday early morning for less crowd
✅ Book VIP darshan if available
✅ Buy laddu prasadam for home
✅ Avoid weekend rush
✅ Carry shawl for covering

**BEST TIME TO VISIT:**
October-February (pleasant weather)
Avoid: April-June (heat)

Would you like details on hotels, how to book darshan, or local attractions?"""
        
        elif "goa" in destination.lower():
            return """🏖️ **Goa - Beach Paradise of India**

**OVERVIEW:**
Goa is India's premier beach destination - famous for sandy shores, water sports, and vibrant nightlife!

📍 **LOCATION:** West Coast, India

🌊 **BEACHES:**
⛱️ **Baga Beach** - Water sports hub
⛱️ **Anjuna Beach** - Hippie vibe, markets
⛱️ **Calangute Beach** - Most popular, crowded
⛱️ **Palolem Beach** - Peaceful, scenic
⛱️ **Arambol Beach** - Traveler's paradise

🏨 **ACCOMMODATION:**
- Luxury Beach Resorts: ₹5,000-20,000/night
- Mid-range Hotels: ₹1,500-4,000/night
- Beach Huts: ₹500-1,500/night
- Budget Guesthouses: ₹300-800/night

🍽️ **MUST-TRY FOOD:**
🍤 Goan Prawn Curry
🍞 Pav Bhaji
🍺 Local Feni (cashew liquor)
🥥 Coconut-based dishes

🎋 **ACTIVITIES:**
- Sunbathing & swimming
- Parasailing & jet-skiing
- Scuba diving
- Houseboat cruises
- Church tours
- Spice plantation visits

🏛️ **CULTURAL SITES:**
⛪ Se Cathedral
🛕 Mangeshi Temple
🕌 Mosque of Safa Mosque

🌙 **NIGHTLIFE:**
- Beach clubs & bars
- Night parties
- Music & dance
- Goan cuisine

🚗 **HOW TO REACH:**
- Flights to Dabolim Airport
- Trains available
- Road from nearby cities

💵 **BUDGET ESTIMATE (per day):**
- Budget: ₹1,000-2,000
- Mid-range: ₹2,000-5,000
- Luxury: ₹5,000+

🌤️ **BEST TIME:**
November-February (cool & pleasant)
Avoid: June-September (monsoon)

Would you like specific beach recommendations, hotel suggestions, or activity bookings?"""
        
        else:
            # Generic response for any other Indian destination
            return f"""📍 **Guide to {destination}**

I'm here to help you explore this amazing destination!

🏛️ **WHAT TO EXPECT:**
This is a wonderful travel destination with rich culture, history, and natural beauty.

**I can help with:**
- 🎫 Main attractions and things to do
- 🏨 Hotels and accommodation options
- 🍽️ Best restaurants and local cuisine
- 🚗 Transportation and logistics
- 🌤️ Best weather and season to visit
- 📋 Day-wise itinerary planning

**QUICK QUESTIONS TO GET BETTER HELP:**

Tell me what you want to know:
1. "Hotels in {destination}" - Get accommodation
2. "Restaurants in {destination}" - Get dining options
3. "Things to do in {destination}" - Get attractions
4. "Best time to visit {destination}" - Get weather info
5. "2-day itinerary for {destination}" - Get travel plan

**OR ASK ANYTHING SPECIFIC:**
- Budget considerations
- Family-friendly activities
- Adventure options
- Cultural experiences
- Photography locations
- Travel from [city name]

What would you like to know about {destination}? 🎯"""

    def _generate_fallback_response(self, user_query: str) -> str:
        """Generate intelligent context-aware fallback response"""
        query_lower = user_query.lower()
        
        # Try to extract destination
        destination = self._extract_destination(query_lower)
        
        if destination:
            logger.info(f"Recognized destination: {destination}")
            return self._get_destination_specific_response(destination, query_lower)

    def _detect_query_type(self, query_lower: str) -> str:
        """Detect the type of query being asked"""
        if any(word in query_lower for word in ["hotel", "stay", "accommodation", "lodge", "resort", "inn"]):
            return "hotels"
        elif any(word in query_lower for word in ["restaurant", "food", "eat", "dining", "cuisine", "meal"]):
            return "restaurants"
        elif any(word in query_lower for word in ["attraction", "see", "visit", "sightseeing", "things to do", "activity"]):
            return "attractions"
        elif any(word in query_lower for word in ["weather", "climate", "temperature", "best time", "when to visit", "season"]):
            return "weather"
        elif any(word in query_lower for word in ["suggest", "recommend", "suggestion", "where should"]):
            return "suggestions"
        elif any(word in query_lower for word in ["itinerary", "plan", "schedule", "day plan", "trip plan", "day trip"]):
            return "itinerary"
        elif any(word in query_lower for word in ["tell me", "about", "information", "describe", "what is"]):
            return "description"
        else:
            return "info"

    def _generate_destination_info(self, destination: str, user_query: str) -> str:
        """Generate comprehensive destination information"""
        if "taj mahal" in destination.lower():
            return """🏛️ **Taj Mahal, Agra - A Monument to Love**

The Taj Mahal is one of the Seven Wonders of the World and the most iconic symbol of love in architecture!

📍 **Location:** Agra, Uttar Pradesh, India

✨ **Key Facts:**
- Built by Mughal Emperor Shah Jahan for his beloved wife Mumtaz Mahal
- Construction took 22 years (1632-1653)
- Features stunning white marble inlay work with semi-precious stones
- UNESCO World Heritage Site

🎫 **Visiting Information:**
- **Best Time:** October to March (avoid extreme heat)
- **Opening Hours:** 6:00 AM - 7:00 PM (closed on Fridays)
- **Entry Fee:** ₹50 for Indian citizens, ₹1000+ for international tourists
- **Time to Explore:** 2-3 hours

🏞️ **Best Views:**
- Sunrise visit (most magical experience)
- From Mehtab Bagh (garden across the river)
- Evening when it's illuminated

🏨 **Nearby Hotels:**
- Oberoi Amarvilas (luxury)
- ITC Mughal (heritage hotel)
- Amar Vilas (budget to mid-range)

🍽️ **Local Cuisine:**
- Biryani (must-try!)
- Petha (sweet specialty)
- Mughlai dishes

🚗 **How to Reach:**
- From Delhi: 3-4 hours by train or road
- Agra Airport: 12 km from Taj Mahal
- Local transport: Auto-rickshaw, taxi

📸 **Photography Tips:**
- Sunrise: Soft golden light
- Afternoon: Sharp clarity
- Sunset: Orange hues
- Bring a good camera and/or smartphone

Would you like hotel recommendations, dining suggestions, or travel logistics details?"""
        
        # Generic destination response
        return f"""🌍 **Welcome to {destination}!**

I'd love to help you explore this amazing destination! Here's what you should know:

✨ **Popular Attractions:**
- Historical monuments and landmarks
- Natural scenic beauty
- Cultural experiences and local markets
- Adventure activities
- Museums and galleries

🏨 **Accommodation Options:**
- Luxury hotels with premium amenities
- Comfortable mid-range hotels
- Budget-friendly guesthouses
- Unique stays and homestays

🍽️ **Dining Experience:**
- Local authentic cuisine
- International restaurants
- Street food and markets
- Fine dining options

🚗 **Getting Around:**
- Public transportation systems
- Taxis and ride-sharing
- Local tours and guides
- Walking tours

🌤️ **Best Time to Visit:**
- Check seasonal weather
- Avoid monsoons/extreme heat
- Plan 3-5 days for optimal experience

📋 **What to Pack:**
- Weather-appropriate clothing
- Comfortable walking shoes
- Sun protection
- Travel documents

**Would you like specific information about:**
- 🏨 Hotels and accommodations?
- 🍽️ Restaurants and dining?
- 🎫 Attractions and activities?
- 🚗 Transportation and logistics?
- 🌤️ Weather and best time to visit?
"""

    def _generate_hotel_info(self, destination: str) -> str:
        """Generate hotel recommendations"""
        return f"""🏨 **Hotel & Accommodation Options in {destination}**

Here are the accommodation options available:

**LUXURY HOTELS:**
✨ Premium experience with world-class amenities
- Spa and wellness centers
- Fine dining restaurants
- 24/7 concierge service
- High-quality rooms with premium bedding
- Price Range: $150-500+ per night

**MID-RANGE HOTELS:**
⭐ Comfortable stay with good amenities
- Air conditioning and WiFi
- In-house restaurant
- Room service
- Swimming pool
- Price Range: $50-150 per night

**BUDGET HOTELS & GUESTHOUSES:**
💰 Affordable and clean accommodation
- Basic amenities and WiFi
- Helpful staff and local guides
- Proximity to attractions
- Good for backpackers and budget travelers
- Price Range: $15-50 per night

**BOOKING TIPS:**
1. Book in advance during peak season
2. Check reviews on TripAdvisor, Google, or Booking.com
3. Compare prices across platforms
4. Ask about complimentary breakfast
5. Check cancellation policies
6. Verify location on Google Maps

**RECOMMENDED FEATURES:**
- Central location near major attractions
- Good public transport connectivity
- 24-hour front desk support
- Free WiFi
- Safe and clean environment

Would you like recommendations for specific luxury, mid-range, or budget options?"""

    def _generate_restaurant_info(self, destination: str) -> str:
        """Generate restaurant and dining information"""
        return f"""🍽️ **Dining & Restaurant Guide for {destination}**

Experience the amazing local and international cuisine!

**LOCAL CUISINE:**
🥘 Authentic flavors and traditional dishes
- Street food and local markets
- Family-run traditional restaurants
- Cooking classes and food tours
- Farm-to-table dining experiences

**FINE DINING:**
🍽️ Premium culinary experiences
- Award-winning chefs
- Multi-course tasting menus
- Elegant ambiance
- International and fusion cuisine

**CASUAL DINING:**
☕ Relaxed atmosphere with good food
- Cafés and bistros
- Casual restaurants
- Food courts
- Quick service options

**STREET FOOD:**
🌮 Authentic local flavors
- Night markets
- Food stalls
- Hawker centers
- Local delicacies

**DIETARY OPTIONS:**
- Vegetarian and vegan restaurants
- Gluten-free options
- Halal/Muslim-friendly
- Religious dietary requirements

**DINING TIPS:**
1. Ask locals for best restaurants (often better than guides)
2. Eat where locals eat for authentic experience
3. Check opening hours and book reservations
4. Understand local payment methods (cash/card)
5. Try regional specialties
6. Be cautious with street food hygiene

**MEAL TIMES:**
- Breakfast: 7:00-11:00 AM
- Lunch: 12:00-3:00 PM
- Dinner: 7:00-11:00 PM

**PRICE ESTIMATES:**
- Budget meal: $2-5
- Mid-range: $10-25
- Fine dining: $30-100+

What type of cuisine interests you most?"""

    def _generate_attractions_info(self, destination: str) -> str:
        """Generate attractions and activities information"""
        return f"""🎫 **Top Attractions & Activities in {destination}**

Amazing things to see and do!

🏛️ **HISTORICAL SITES:**
- Ancient temples and monuments
- Museums and galleries
- Historical buildings and forts
- UNESCO World Heritage sites
- Archaeological sites

🌳 **NATURAL ATTRACTIONS:**
- Parks and gardens
- Mountains and hiking trails
- Beaches and water activities
- Waterfalls and scenic viewpoints
- National parks and wildlife

🏃 **ADVENTURE ACTIVITIES:**
- Trekking and hiking
- Water sports (diving, surfing, kayaking)
- Zip-lining and paragliding
- Rock climbing
- Biking tours

🎭 **CULTURAL EXPERIENCES:**
- Traditional performances
- Local festivals
- Art galleries and exhibitions
- Cooking classes
- Language classes

🛍️ **SHOPPING & MARKETS:**
- Local markets and bazaars
- Souvenirs and handicrafts
- Shopping malls
- Specialty shops
- Night markets

🌙 **NIGHTLIFE & ENTERTAINMENT:**
- Bars and lounges
- Nightclubs and discos
- Live music venues
- Theater and cinema
- Night tours

📋 **ACTIVITY CHECKLIST:**
✅ Sunrise/sunset views
✅ Try local food
✅ Visit main attractions
✅ Explore local markets
✅ Take a guided tour
✅ Relax at cafés
✅ Photography spots

**RECOMMENDED ITINERARY:**
- Day 1: Main historical sites
- Day 2: Nature and outdoor activities
- Day 3: Shopping and local culture
- Day 4: Relaxation and exploration

How many days are you planning to spend here?"""

    def _generate_weather_info(self, destination: str) -> str:
        """Generate weather and best time to visit information"""
        return f"""🌤️ **Weather & Best Time to Visit {destination}**

Plan your trip according to the season!

**GENERAL CLIMATE PATTERNS:**

🌞 **SUMMER (Hot Season):**
- Temperature: Hot and humid
- Weather: Sunny with occasional storms
- Activities: Beach time, ice cream, outdoor markets
- Packing: Light clothes, sunscreen, sunglasses
- Best for: Those who love warm weather

🍂 **AUTUMN (Pleasant):**
- Temperature: Mild and comfortable
- Weather: Clear skies, occasional rain
- Activities: Sightseeing, hiking, exploring
- Packing: Light jacket, comfortable clothes
- Best for: Most travelers (IDEAL!)

❄️ **WINTER (Cool Season):**
- Temperature: Cool to cold
- Weather: Dry and clear
- Activities: Sightseeing, cultural tours
- Packing: Sweater, jacket, warm clothes
- Best for: Those who prefer cool weather

🌧️ **MONSOON/RAINY SEASON:**
- Temperature: Warm and humid
- Weather: Heavy rainfall
- Challenges: Limited outdoor activities
- Advantages: Fewer tourists, fresh scenery
- Packing: Raincoat, waterproof shoes

**BEST TIME TO VISIT:**
✅ October to March (ideal season)
✅ Moderate temperatures
✅ Clear skies
✅ Less humidity
✅ Peak tourist season

**AVOID:**
❌ April-May (extreme heat)
❌ July-September (heavy rains)
❌ Peak holiday season for crowding

**WEATHER CHECKLIST:**
- Check 15-day weather forecast before booking
- Pack rain gear even in dry season
- Bring sun protection year-round
- Adjust activities based on weather
- Book indoor attractions for rainy days

**RECOMMENDED MONTHS:**
Jan, Feb, Mar: Winter warmth
Oct, Nov, Dec: Perfect climate

Would you like packing tips or activity suggestions for your travel dates?"""

    def _generate_suggestions(self, user_query: str) -> str:
        """Generate travel suggestions and recommendations"""
        return """🌍 **Amazing Destination Suggestions!**

Based on different interests:

🏛️ **HISTORY & CULTURE LOVERS:**
- Taj Mahal, India (monument to love)
- Rome, Italy (ancient history)
- Cairo, Egypt (pyramids)
- Athens, Greece (classical heritage)
- Beijing, China (imperial palaces)

🏖️ **BEACH & RELAXATION:**
- Bali, Indonesia (tropical paradise)
- Maldives (luxury resorts)
- Hawaii, USA (island beauty)
- Samui, Thailand (beach vibes)
- Goa, India (coastal charm)

🏔️ **ADVENTURE & NATURE:**
- Swiss Alps (mountain trekking)
- Patagonia, Argentina (hiking)
- Iceland (volcanic landscapes)
- New Zealand (adventure capital)
- Thailand (jungle exploration)

🌃 **CITY & NIGHTLIFE:**
- New York, USA (city that never sleeps)
- Paris, France (romance city)
- Tokyo, Japan (modern metropolis)
- Dubai, UAE (luxury city)
- London, England (historic city)

🍜 **FOOD & CULINARY:**
- Bangkok, Thailand (street food heaven)
- Rome, Italy (traditional cuisine)
- Mumbai, India (diverse flavors)
- Tokyo, Japan (fine dining)
- Lima, Peru (food capital)

💰 **BUDGET TRAVEL:**
- Vietnam (affordable & beautiful)
- Thailand (great value)
- Mexico (cultural & cheap)
- India (diverse & economical)
- Philippines (budget paradise)

**QUICK RECOMMENDATION QUIZ:**
1. What's your budget? (Budget/Mid/Luxury)
2. What's your travel style? (Adventure/Relaxation/Culture)
3. How long? (Days/Weeks)
4. When? (Season/Month)
5. With whom? (Solo/Couple/Family/Group)

Tell me your preferences, and I'll give you personalized suggestions! 🎯"""

    def _generate_itinerary_info(self, destination: str, user_query: str) -> str:
        """Generate itinerary planning information"""
        return f"""📋 **Itinerary Planning for {destination}**

Create your perfect travel experience!

**3-DAY ITINERARY:**
day 1️⃣: Arrival & Exploration
- Check-in at hotel
- Explore neighborhood
- Dinner at recommended restaurant

Day 2️⃣: Main Attractions
- Visit top 2-3 attractions
- Lunch at local restaurant
- Shopping or leisure

Day 3️⃣: Specialized Experience
- Adventure activity OR cultural tour
- Relax and pack
- Evening flight/departure

**5-DAY ITINERARY:**
Day 1: Arrival & orientation
Day 2: Major historical sites
Day 3: Adventure/nature activity
Day 4: Shopping & local experience
Day 5: Relaxation & departure

**7-DAY ITINERARY:**
Day 1: Arrival
Day 2-3: Historical sites
Day 4: Adventure activity
Day 5: Beach/nature
Day 6: Shopping & markets
Day 7: Extra exploration/departure

**ITINERARY TIPS:**
✅ Don't overschedule
✅ Leave time to explore
✅ Mix activity with relaxation
✅ Book popular attractions online
✅ Use local guides
✅ Try local restaurants
✅ Rest one day during trip
✅ Take photos!

**MUST-DO EXPERIENCES:**
- Watch sunrise at scenic spot
- Eat local cuisine
- Take guided tour
- Chat with locals
- Visit local market
- Relax in park/café

**FLEXIBILITY IS KEY:**
- Adjust based on energy level
- Skip activities if tired
- Add spontaneous experiences
- Enjoy unexpected discoveries

How many days are you planning to spend? I can create a detailed day-by-day plan! 📅"""

    def _generate_general_travel_response(self, user_query: str, destination: str) -> str:
        """Generate general travel-related response"""
        response = f"""✈️ **Travel Planning Assistant**

I'm here to help with your question about {destination if destination != 'a destination' else 'travel'}!

**I can assist you with:**

🌍 **DESTINATION INFORMATION**
- Main attractions and landmarks
- Historical background
- Cultural highlights
- Best areas to visit
- Local customs and traditions

🏨 **ACCOMMODATION**
- Hotel recommendations
- Budget options
- Luxury properties
- Booking tips
- Room types and amenities

🍽️ **DINING & FOOD**
- Restaurant suggestions
- Local cuisine
- Dietary options
- Street food
- Food tours and cooking classes

🎫 **ATTRACTIONS & ACTIVITIES**
- What to see and do
- Opening hours and entry fees
- Photography spots
- Adventure activities
- Family-friendly options

🚗 **TRANSPORTATION**
- Getting there
- Local transport
- Rental options
- Travel times
- Logistics and visas

🌤️ **WEATHER & SEASON**
- Best time to visit
- Climate information
- What to pack
- Seasonal activities
- Travel difficulty

📋 **ITINERARY PLANNING**
- Day-by-day planning
- Multi-city tours
- Perfect travel pace
- Hidden gems
- Local experiences

**TO GET BETTER HELP:**
Specify what you want to know:
- "Tell me about [destination]"
- "Best hotels in [city]"
- "Where to eat in [place]"
- "Things to do in [city]"
- "How to get to [destination]"
- "Best time to visit [place]"

What specific information would you like to know? 🎯"""
        return response


# Create singleton instance
_response_formatter: Optional[ResponseFormatter] = None


def get_response_formatter() -> ResponseFormatter:
    """Get or create the response formatter singleton"""
    global _response_formatter
    if _response_formatter is None:
        _response_formatter = ResponseFormatter()
    return _response_formatter
