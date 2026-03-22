"""
AI-powered itinerary generator service
Generates structured day-wise itineraries using Groq LLaMA 3 and Supabase data
"""

import json
import logging
from typing import Optional, Dict, Any, List
from groq import Groq
from app.services.supabase_service import get_supabase_service
from app.schemas.itinerary import (
    ItineraryRequest,
    ItineraryResponse,
    DayPlan,
    Activity,
    TravelStyle,
    ItineraryError,
)
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Travel style details for prompting
TRAVEL_STYLE_DETAILS = {
    TravelStyle.BUDGET: {
        "description": "budget-conscious travel focusing on value and local experiences",
        "accommodation": "budget hotels, hostels, guesthouses",
        "dining": "street food, local eateries, markets",
        "activities": "free attractions, public parks, walking tours",
        "transport": "local buses, trains, shared taxis",
        "daily_budget": "₹2000-4000",
    },
    TravelStyle.STANDARD: {
        "description": "comfortable travel with good balance of cost and comfort",
        "accommodation": "3-4 star hotels",
        "dining": "restaurants, cafes, mix of local and modern",
        "activities": "popular attractions, guided tours, experiences",
        "transport": "taxis, auto-rickshaws, private transport",
        "daily_budget": "₹5000-10000",
    },
    TravelStyle.LUXURY: {
        "description": "high-end travel focusing on comfort and exclusive experiences",
        "accommodation": "5-star hotels, resorts, heritage properties",
        "dining": "fine dining restaurants, gourmet experiences",
        "activities": "premium tours, exclusive experiences, spa",
        "transport": "private car with driver, flights",
        "daily_budget": "₹15000-30000+",
    },
    TravelStyle.ADVENTURE: {
        "description": "adventure-focused travel with outdoor activities",
        "accommodation": "adventure lodges, camps, eco-resorts",
        "dining": "local cuisines, adventure camps food",
        "activities": "trekking, water sports, adventure activities, nature",
        "transport": "adventure vehicles, bikes, hiking",
        "daily_budget": "₹5000-12000",
    },
    TravelStyle.ROMANCE: {
        "description": "romantic travel for couples with intimate experiences",
        "accommodation": "romantic hotels, resort rooms with views",
        "dining": "candle-lit dinners, rooftop restaurants, couples dining",
        "activities": "sunset views, couples spa, romantic walks, wine tasting",
        "transport": "private car, scenic routes",
        "daily_budget": "₹8000-15000",
    },
    TravelStyle.FAMILY: {
        "description": "family-friendly travel suitable for all ages",
        "accommodation": "family hotels, apartments with kitchens",
        "dining": "restaurants with kids menus, cafes, ice cream shops",
        "activities": "kid-friendly attractions, parks, wildlife, interactive museums",
        "transport": "comfortable vehicles, short travel times",
        "daily_budget": "₹6000-12000",
    },
}


class ItineraryGenerator:
    """Generates AI-powered itineraries using Groq LLaMA 3"""

    def __init__(self):
        self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
        self.supabase_service = get_supabase_service()
        self.model = settings.GROQ_MODEL
        self.logger = logger

    async def generate_itinerary(
        self, request: ItineraryRequest
    ) -> ItineraryResponse | ItineraryError:
        """
        Generate a complete itinerary for the destination and preferences

        Args:
            request: ItineraryRequest with destination, days, and travel style

        Returns:
            ItineraryResponse with complete day-wise itinerary or ItineraryError
        """
        try:
            self.logger.info(
                f"Generating {request.days}-day {request.travel_style} itinerary for {request.destination}"
            )

            # Step 1: Fetch destination data from Supabase
            destination_data = await self._fetch_destination_data(request.destination)
            if not destination_data:
                self.logger.warning(f"No data found for destination: {request.destination}")
                return ItineraryError(
                    message=f"Could not find destination: {request.destination}",
                    destination=request.destination,
                    code="DESTINATION_NOT_FOUND",
                )

            # Step 2: Create detailed prompt for Groq
            prompt = self._create_itinerary_prompt(
                destination_data, request.days, request.travel_style, request
            )

            # Step 3: Call Groq API
            groq_response = self._call_groq_api(prompt)
            self.logger.info("Received response from Groq API")

            # Step 4: Parse and structure response
            itinerary_response = self._parse_itinerary_response(
                groq_response, request, destination_data
            )

            self.logger.info(f"Successfully generated itinerary for {request.destination}")
            return itinerary_response

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing error: {str(e)}")
            return ItineraryError(
                message="Error parsing itinerary response from AI",
                destination=request.destination,
                code="PARSE_ERROR",
            )
        except Exception as e:
            self.logger.error(f"Error generating itinerary: {str(e)}")
            return ItineraryError(
                message=f"Error generating itinerary: {str(e)}",
                destination=request.destination,
                code="GENERATION_ERROR",
            )

    async def _fetch_destination_data(
        self, destination: str
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch destination and related data from Supabase

        Args:
            destination: Destination name to search for

        Returns:
            Dictionary with destination, hotels, restaurants, attractions
        """
        try:
            # Search for destination
            destinations = await self.supabase_service.search_destinations(
                destination, search_type="name"
            )

            if not destinations:
                self.logger.warning(f"Destination not found: {destination}")
                return None

            dest = destinations[0]
            destination_id = dest.get("id")

            # Fetch related data
            hotels = await self.supabase_service.get_hotels_by_destination(destination_id)
            restaurants = await self.supabase_service.get_restaurants_by_destination(
                destination_id
            )
            attractions = await self.supabase_service.get_attractions_by_destination(
                destination_id
            )

            self.logger.info(
                f"Fetched data: {len(hotels) if hotels else 0} hotels, "
                f"{len(restaurants) if restaurants else 0} restaurants, "
                f"{len(attractions) if attractions else 0} attractions"
            )

            return {
                "destination": dest,
                "hotels": hotels or [],
                "restaurants": restaurants or [],
                "attractions": attractions or [],
            }

        except Exception as e:
            self.logger.error(f"Error fetching destination data: {str(e)}")
            return None

    def _create_itinerary_prompt(
        self,
        destination_data: Dict[str, Any],
        days: int,
        travel_style: TravelStyle,
        request: ItineraryRequest,
    ) -> str:
        """
        Create a detailed prompt for Groq to generate itinerary

        Args:
            destination_data: Data fetched from Supabase
            days: Number of days
            travel_style: Travel style preference
            request: Original request with interests and other details

        Returns:
            Detailed prompt string for Groq
        """
        dest = destination_data["destination"]
        hotels = destination_data["hotels"][:5]  # Top 5 hotels
        restaurants = destination_data["restaurants"][:5]  # Top 5 restaurants
        attractions = destination_data["attractions"]  # All attractions

        travel_style_info = TRAVEL_STYLE_DETAILS.get(
            travel_style, TRAVEL_STYLE_DETAILS[TravelStyle.STANDARD]
        )

        interests_text = ""
        if request.interests:
            interests_text = f"\nUser Interests: {', '.join(request.interests)}"

        group_text = ""
        if request.group_type:
            group_text = f"\nGroup Type: {request.group_type}"

        budget_text = ""
        if request.budget_per_day:
            budget_text = f"\nBudget: {request.budget_per_day} per day"

        # Format destination info
        dest_info = f"""
Destination: {dest.get('name', 'Unknown')}
State: {dest.get('state', 'Unknown')}
Description: {dest.get('description', 'N/A')}
Best Time to Visit: {dest.get('best_time_to_visit', 'Year-round')}
"""

        # Format hotels
        hotels_text = "Available Hotels:\n"
        for hotel in hotels:
            hotels_text += (
                f"- {hotel.get('name', 'Hotel')} "
                f"({hotel.get('rating', 'N/A')}⭐) - {hotel.get('price_range', 'N/A')}\n"
            )

        # Format restaurants
        restaurants_text = "Available Restaurants:\n"
        for restaurant in restaurants:
            restaurants_text += (
                f"- {restaurant.get('name', 'Restaurant')}: "
                f"{restaurant.get('cuisine_type', 'Mixed')} cuisine - {restaurant.get('price_range', 'N/A')}\n"
            )

        # Format attractions
        attractions_text = "Available Attractions:\n"
        for attraction in attractions:
            attractions_text += (
                f"- {attraction.get('name', 'Attraction')}: "
                f"{attraction.get('description', 'N/A')} (Type: {attraction.get('type', 'N/A')})\n"
            )

        prompt = f"""You are an expert travel itinerary planner. Create a detailed, practical {days}-day itinerary for a {travel_style.value} traveler visiting {dest.get('destination_name', 'the destination')}.

DESTINATION INFORMATION:
{dest_info}

TRAVEL STYLE: {travel_style.value.upper()}
{travel_style_info['description']}
- Accommodation: {travel_style_info['accommodation']}
- Dining: {travel_style_info['dining']}
- Activities: {travel_style_info['activities']}
- Transport: {travel_style_info['transport']}
- Typical Daily Budget: {travel_style_info['daily_budget']}
{interests_text}{group_text}{budget_text}

{hotels_text}

{restaurants_text}

{attractions_text}

REQUIREMENTS:
1. Create exactly {days} day plans
2. Each day should have: Morning activity, Afternoon activity, Evening activity (when possible)
3. Include meal recommendations specific to the travel style
4. Provide accommodation suggestions
5. Include transportation tips for each day
6. Estimate costs based on {travel_style.value} budget
7. Add practical tips and important notes

RESPONSE FORMAT:
Respond ONLY with a valid JSON object (no markdown, no extra text) with this exact structure:
{{
    "summary": "Brief overview of the itinerary",
    "total_estimated_cost": "Total cost estimate",
    "packing_tips": ["item1", "item2", ...],
    "best_time_to_visit": "Best time information",
    "important_notes": ["note1", "note2", ...],
    "days": [
        {{
            "day": 1,
            "title": "Day title",
            "morning": {{
                "title": "Activity title",
                "duration": "Duration",
                "description": "Detailed description",
                "category": "attraction|restaurant|hotel|travel|leisure",
                "location": "Location name",
                "cost_estimate": "₹xxx-xxx",
                "notes": "Additional tips"
            }},
            "afternoon": {{ ... }},
            "evening": {{ ... }},
            "accommodation": "Hotel name and details",
            "meals": ["Breakfast: ...", "Lunch: ...", "Dinner: ..."],
            "transportation": "Transportation tips for the day",
            "total_cost_estimate": "₹xxx-xxx",
            "daily_notes": "Any special notes"
        }},
        ...
    ]
}}

Create an engaging, practical, and memorable itinerary that matches the {travel_style.value} travel style exactly."""

        return prompt

    def _call_groq_api(self, prompt: str) -> str:
        """
        Call Groq API to generate itinerary

        Args:
            prompt: Detailed prompt for the model

        Returns:
            Response from Groq
        """
        try:
            self.logger.info("Calling Groq API for itinerary generation")
            response = self.groq_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=3000,  # Higher token limit for detailed itinerary
            )

            content = response.choices[0].message.content
            self.logger.info(f"Received response from Groq ({len(content)} characters)")
            return content

        except Exception as e:
            self.logger.error(f"Groq API error: {str(e)}")
            raise

    def _parse_itinerary_response(
        self,
        response: str,
        request: ItineraryRequest,
        destination_data: Dict[str, Any],
    ) -> ItineraryResponse:
        """
        Parse Groq response and structure into ItineraryResponse

        Args:
            response: Raw response from Groq
            request: Original request
            destination_data: Destination data from Supabase

        Returns:
            Structured ItineraryResponse
        """
        try:
            # Extract JSON from response (handle markdown code blocks if present)
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.startswith("```"):
                json_str = json_str[3:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            json_str = json_str.strip()

            # Parse JSON
            data = json.loads(json_str)

            # Build day plans
            day_plans = []
            for day_data in data.get("days", []):
                day_num = day_data.get("day", len(day_plans) + 1)

                # Parse activities
                morning = self._parse_activity(day_data.get("morning"))
                afternoon = self._parse_activity(day_data.get("afternoon"))
                evening = self._parse_activity(day_data.get("evening"))

                day_plan = DayPlan(
                    day=day_num,
                    title=day_data.get("title", f"Day {day_num}"),
                    morning=morning,
                    afternoon=afternoon,
                    evening=evening,
                    meals=day_data.get("meals"),
                    accommodation=day_data.get("accommodation"),
                    transportation=day_data.get("transportation"),
                    total_cost_estimate=day_data.get("total_cost_estimate"),
                    daily_notes=day_data.get("daily_notes"),
                )
                day_plans.append(day_plan)

            # Create response
            response_obj = ItineraryResponse(
                status="success",
                destination=request.destination,
                days=request.days,
                travel_style=request.travel_style,
                itinerary=day_plans,
                summary=data.get("summary"),
                total_estimated_cost=data.get("total_estimated_cost"),
                packing_tips=data.get("packing_tips"),
                best_time_to_visit=data.get("best_time_to_visit"),
                important_notes=data.get("important_notes"),
            )

            return response_obj

        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse itinerary JSON: {str(e)}")
            # Return a basic response structure if parsing fails
            raise json.JSONDecodeError(f"Invalid JSON response from Groq: {str(e)}", "", 0)

    def _parse_activity(self, activity_data: Optional[Dict[str, Any]]) -> Optional[Activity]:
        """
        Parse activity data into Activity model

        Args:
            activity_data: Raw activity data from Groq

        Returns:
            Structured Activity or None
        """
        if not activity_data:
            return None

        return Activity(
            title=activity_data.get("title", "Activity"),
            time_slot=activity_data.get("time_slot", "N/A"),
            duration=activity_data.get("duration", ""),
            description=activity_data.get("description", ""),
            category=activity_data.get("category", "activity"),
            location=activity_data.get("location"),
            cost_estimate=activity_data.get("cost_estimate"),
            notes=activity_data.get("notes"),
        )


# Singleton instance
_itinerary_generator: Optional[ItineraryGenerator] = None


def get_itinerary_generator() -> ItineraryGenerator:
    """Get or create singleton itinerary generator instance"""
    global _itinerary_generator
    if _itinerary_generator is None:
        _itinerary_generator = ItineraryGenerator()
        logger.info("Initialized ItineraryGenerator")
    return _itinerary_generator
