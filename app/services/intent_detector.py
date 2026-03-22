"""Intent detection module for tourism chatbot

Detects user intent and routes to appropriate handler.
Supports: destination info, hotels, restaurants, weather, itinerary, transport
"""

import re
import logging
from enum import Enum
from typing import Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class IntentType(str, Enum):
    """Supported intent types"""
    DESTINATION = "destination_info"
    HOTEL = "hotel"
    RESTAURANT = "restaurant"
    WEATHER = "weather"
    ITINERARY = "itinerary"
    TRANSPORT = "transport"
    GENERAL = "general"


@dataclass
class DetectedIntent:
    """Result of intent detection"""
    intent: IntentType
    confidence: float  # 0.0 to 1.0
    entity: Optional[str] = None  # destination name, hotel name, etc.
    raw_query: str = ""


class IntentDetector:
    """
    Detects user intent from natural language input.
    
    Patterns:
    - DESTINATION: "Tell me about", "What is", "Describe", "information about"
    - HOTEL: "hotels", "accommodation", "stay", "resort", "inn"
    - RESTAURANT: "restaurants", "food", "dining", "eat", "cuisine", "dishes"
    - WEATHER: "weather", "temperature", "climate", "rain", "forecast"
    - ITINERARY: "itinerary", "plan", "schedule", "trip", "day plan", "activities"
    - TRANSPORT: "transport", "travel", "train", "bus", "flight", "driving", "reach"
    - GENERAL: Everything else
    """

    def __init__(self):
        """Initialize intent detector with keyword patterns"""
        
        # Define keywords and their intents (priority order matters)
        self.destination_keywords = [
            r"\b(?:tell|tell me|about|know|what is|describe|info|information)\b",
            r"\b(?:visit|visiting|visit.*to|destination|place|spot)\b",
            r"\b(?:attractions|sightseeing|sight|see|sees)\b",
            r"\b(?:history|heritage|architecture|built|monument|landmark)\b",
        ]

        self.hotel_keywords = [
            r"\b(?:hotel|hotels|accommodation|stay|accommodation|lodge|lodging)\b",
            r"\b(?:resort|inn|motel|hostel|apartment|flat)\b",
            r"\b(?:room|rooms|bed|booking|book a|reserve|reservation)\b",
            r"\b(?:expensive|luxury|budget|premium|price|cost)\b",
            r"\b(?:amenities|wifi|pool|restaurant|spa)\b",
        ]

        self.restaurant_keywords = [
            r"\b(?:restaurant|restaurants|food|dining|eat|eating)\b",
            r"\b(?:cuisine|dish|dishes|meal|meals|breakfast|lunch|dinner)\b",
            r"\b(?:vegetarian|vegan|meat|fish|cuisine type|specialty)\b",
            r"\b(?:cafe|cafes|bakery|dessert|sweet|spicy|taste)\b",
            r"\b(?:price|budget|expensive|affordable|cost)\b",
        ]

        self.weather_keywords = [
            r"\b(?:weather|climate|temperature|temp|hot|cold|rain|raining)\b",
            r"\b(?:forecast|forecast|season|monsoon|winter|summer|spring|autumn)\b",
            r"\b(?:best time|when to visit|visit when|suitable|suitable when)\b",
            r"\b(?:degrees|celsius|fahrenheit|humidity|wind)\b",
        ]

        self.itinerary_keywords = [
            r"\b(?:itinerary|plan|planning|schedule|day plan|planned|organize)\b",
            r"\b(?:trip|tour|visit|vacation|holiday|travel itinerary)\b",
            r"\b(?:activities|activity|things to do|do in|activities in)\b",
            r"\b(?:days|days trip|day trip|weeks|week long)\b",
            r"\b(?:suggest|recommendation|recommend|suggest a|create an)\b",
        ]

        self.transport_keywords = [
            r"\b(?:transport|transportation|travel|transfer|getting|reach|reach the)\b",
            r"\b(?:train|bus|car|taxi|auto|flight|airport|station)\b",
            r"\b(?:driving|drive|drive from|from|to|route|distance|how to|how far)\b",
            r"\b(?:travel time|duration|hours|km|kilometers|miles)\b",
            r"\b(?:ticket|booking|reserve|book|reservation)\b",
        ]

        self.all_patterns = {
            IntentType.DESTINATION: self.destination_keywords,
            IntentType.HOTEL: self.hotel_keywords,
            IntentType.RESTAURANT: self.restaurant_keywords,
            IntentType.WEATHER: self.weather_keywords,
            IntentType.ITINERARY: self.itinerary_keywords,
            IntentType.TRANSPORT: self.transport_keywords,
        }

    def detect_intent(self, user_input: str) -> DetectedIntent:
        """
        Detect user intent from input text.
        
        Args:
            user_input: User's message
            
        Returns:
            DetectedIntent with intent type, confidence, and optional entity
        """
        try:
            if not user_input or len(user_input.strip()) == 0:
                return DetectedIntent(
                    intent=IntentType.GENERAL,
                    confidence=0.0,
                    raw_query=user_input
                )

            # Convert to lowercase for matching
            text_lower = user_input.lower()
            
            # Score each intent type
            intent_scores = {}
            
            for intent_type, patterns in self.all_patterns.items():
                score = 0.0
                matches = 0
                
                for pattern in patterns:
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        matches += 1
                        score += 1.0
                
                # Normalize score
                if matches > 0:
                    score = min(score / len(patterns), 1.0)
                
                intent_scores[intent_type] = score
            
            # Find top intent
            best_intent = max(intent_scores, key=intent_scores.get)
            best_score = intent_scores[best_intent]
            
            # Extract entity name if applicable
            entity = self._extract_entity(user_input, best_intent)
            
            # If no clear intent (score < 0.3), default to GENERAL
            if best_score < 0.3:
                best_intent = IntentType.GENERAL
                best_score = 0.0
            
            logger.info(
                f"Intent detected: {best_intent.value} "
                f"(confidence: {best_score:.2f}, entity: {entity})"
            )
            
            return DetectedIntent(
                intent=best_intent,
                confidence=best_score,
                entity=entity,
                raw_query=user_input
            )

        except Exception as e:
            logger.error(f"Error detecting intent: {str(e)}")
            return DetectedIntent(
                intent=IntentType.GENERAL,
                confidence=0.0,
                raw_query=user_input
            )

    def _extract_entity(self, text: str, intent: IntentType) -> Optional[str]:
        """
        Extract entity (destination name, hotel name, etc.) from text.
        
        Args:
            text: User input text
            intent: Detected intent type
            
        Returns:
            Extracted entity name or None
        """
        try:
            text_lower = text.lower()
            
            # Extract destination name (words after "in ", "at ", "to ")
            if intent in [
                IntentType.DESTINATION,
                IntentType.HOTEL,
                IntentType.RESTAURANT,
                IntentType.WEATHER,
                IntentType.TRANSPORT,
            ]:
                # Look for patterns like "in [place]", "at [place]", "to [place]"
                patterns = [
                    r"(?:in|at|to|visit|about|tell me about)\s+([A-Za-z\s]+?)(?:\?|$|\s(?:and|or|the|a)\b)",
                    r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",  # Capitalized words (proper nouns)
                ]
                
                for pattern in patterns:
                    matches = re.finditer(pattern, text)
                    for match in matches:
                        entity = match.group(1).strip()
                        # Filter out common words
                        if entity and len(entity) > 2 and entity.lower() not in [
                            "the", "and", "or", "is", "are", "what", "where", "how"
                        ]:
                            return entity
            
            return None

        except Exception as e:
            logger.error(f"Error extracting entity: {str(e)}")
            return None

    def get_similar_intents(
        self, user_input: str, top_n: int = 3
    ) -> list:
        """
        Get top N similar intents with scores.
        
        Args:
            user_input: User's message
            top_n: Number of top intents to return
            
        Returns:
            List of (IntentType, score) tuples sorted by score
        """
        try:
            text_lower = user_input.lower()
            intent_scores = {}
            
            for intent_type, patterns in self.all_patterns.items():
                score = 0.0
                for pattern in patterns:
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        score += 1.0
                
                if len(patterns) > 0:
                    score = score / len(patterns)
                
                intent_scores[intent_type] = score
            
            # Sort by score descending
            sorted_intents = sorted(
                intent_scores.items(),
                key=lambda x: x[1],
                reverse=True
            )
            
            return sorted_intents[:top_n]

        except Exception as e:
            logger.error(f"Error getting similar intents: {str(e)}")
            return []


# Create singleton instance
_intent_detector: Optional[IntentDetector] = None


def get_intent_detector() -> IntentDetector:
    """Get or create the intent detector singleton"""
    global _intent_detector
    if _intent_detector is None:
        _intent_detector = IntentDetector()
    return _intent_detector
