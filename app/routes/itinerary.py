"""
API routes for itinerary generation
Endpoints: /api/v1/itinerary/generate, /api/v1/itinerary/styles, /api/v1/itinerary/example
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from typing import List
from app.schemas.itinerary import (
    ItineraryRequest,
    ItineraryResponse,
    ItineraryError,
    TravelStyle,
    TravelStyleInfo,
)
from app.services.itinerary_generator import get_itinerary_generator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/itinerary", tags=["itinerary"])


@router.post(
    "/generate",
    response_model=ItineraryResponse | ItineraryError,
    summary="Generate AI-powered itinerary",
    description="Generate a structured day-wise itinerary using Groq LLaMA 3",
    responses={
        200: {
            "description": "Successfully generated itinerary",
            "model": ItineraryResponse,
        },
        400: {
            "description": "Invalid request or destination not found",
            "model": ItineraryError,
        },
    },
)
async def generate_itinerary(request: ItineraryRequest):
    """
    Generate an AI-powered itinerary for a destination

    Query Parameters:
    - destination (required): Destination name (e.g., 'Jaipur', 'Goa')
    - days (required): Number of days (1-30)
    - travel_style (optional): budget, standard, luxury, adventure, romance, family (default: standard)
    - budget_per_day (optional): Budget per day (e.g., '₹5000-10000')
    - interests (optional): Comma-separated interests (e.g., 'history,culture,food')
    - group_type (optional): Group type (solo, couple, family, group)

    Request Body:
    ```json
    {
        "destination": "Jaipur",
        "days": 3,
        "travel_style": "standard",
        "budget_per_day": "₹5000-10000",
        "interests": ["history", "culture"],
        "group_type": "family"
    }
    ```

    Returns:
    - Complete itinerary with day-wise plans
    - Each day has morning/afternoon/evening activities
    - Includes meals, accommodation, transportation tips
    - Cost estimates for each day
    - Packing tips and important notes
    """
    try:
        logger.info(
            f"Generating itinerary: {request.destination} for {request.days} days with {request.travel_style} style"
        )

        # Generate itinerary
        itinerary_generator = get_itinerary_generator()
        response = await itinerary_generator.generate_itinerary(request)

        # If error, return error response with appropriate status code
        if isinstance(response, ItineraryError):
            logger.warning(f"Failed to generate itinerary: {response.message}")
            raise HTTPException(status_code=400, detail=response.dict())

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating itinerary: {str(e)}")
        error_response = ItineraryError(
            message=f"Error generating itinerary: {str(e)}", 
            code="GENERATION_ERROR"
        )
        raise HTTPException(status_code=500, detail=error_response.dict())


@router.get(
    "/styles",
    response_model=List[TravelStyleInfo],
    summary="Get available travel styles",
    description="Get information about all available travel styles",
)
async def get_travel_styles():
    """
    Get information about all available travel styles

    Returns:
    - List of travel styles with descriptions
    - Average daily costs
    - Key characteristics for each style

    Example:
    ```json
    [
        {
            "style": "budget",
            "description": "Budget-conscious travel focusing on value and local experiences",
            "average_daily_cost": "₹2000-4000",
            "characteristics": [
                "Local transportation (buses, trains)",
                "Budget hotels and guesthouses",
                "Street food and local eateries",
                "Free/low-cost attractions"
            ]
        },
        ...
    ]
    ```
    """
    try:
        logger.info("Fetching available travel styles")

        styles_info = [
            TravelStyleInfo(
                style=TravelStyle.BUDGET,
                description="Budget-conscious travel focusing on value and local experiences",
                average_daily_cost="₹2000-4000",
                characteristics=[
                    "Local transportation (buses, trains)",
                    "Budget hotels and guesthouses",
                    "Street food and local eateries",
                    "Free/low-cost attractions",
                    "Group tours and activities",
                ],
            ),
            TravelStyleInfo(
                style=TravelStyle.STANDARD,
                description="Comfortable travel with good balance of cost and comfort",
                average_daily_cost="₹5000-10000",
                characteristics=[
                    "Mid-range hotels (3-4 star)",
                    "Good restaurants and cafes",
                    "Popular attractions and tours",
                    "Taxis and auto-rickshaws",
                    "Mix of organized and independent activities",
                ],
            ),
            TravelStyleInfo(
                style=TravelStyle.LUXURY,
                description="High-end travel focusing on comfort and exclusive experiences",
                average_daily_cost="₹15000-30000+",
                characteristics=[
                    "5-star hotels and resorts",
                    "Fine dining restaurants",
                    "Premium guided tours",
                    "Private transportation",
                    "Exclusive experiences and spa",
                ],
            ),
            TravelStyleInfo(
                style=TravelStyle.ADVENTURE,
                description="Adventure-focused travel with outdoor activities",
                average_daily_cost="₹5000-12000",
                characteristics=[
                    "Adventure lodges and camps",
                    "Trekking and hiking",
                    "Water sports activities",
                    "Nature-based experiences",
                    "Adventure equipment included",
                ],
            ),
            TravelStyleInfo(
                style=TravelStyle.ROMANCE,
                description="Romantic travel for couples with intimate experiences",
                average_daily_cost="₹8000-15000",
                characteristics=[
                    "Romantic hotels with views",
                    "Couple spa treatments",
                    "Sunset/sunrise experiences",
                    "Fine dining for two",
                    "Private transportation",
                ],
            ),
            TravelStyleInfo(
                style=TravelStyle.FAMILY,
                description="Family-friendly travel suitable for all ages",
                average_daily_cost="₹6000-12000",
                characteristics=[
                    "Family-friendly hotels",
                    "Kid-friendly restaurants",
                    "Safe attractions for children",
                    "Interactive experiences",
                    "Comfortable transportation",
                ],
            ),
        ]

        return styles_info

    except Exception as e:
        logger.error(f"Error fetching travel styles: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching travel styles")


@router.get(
    "/example",
    response_model=ItineraryResponse,
    summary="Get example itinerary",
    description="Get a sample itinerary to understand the response format",
)
async def get_example_itinerary():
    """
    Get an example itinerary showing the response format

    Useful for understanding the structure and format of generated itineraries.
    This is a sample response that shows what a real itinerary looks like.

    Returns:
    - Complete example itinerary
    - Shows all fields and their values
    - Demonstrates day-wise activity structure
    """
    try:
        logger.info("Retrieving example itinerary")

        from app.schemas.itinerary import DayPlan, Activity

        example_response = ItineraryResponse(
            status="success",
            destination="Jaipur",
            days=3,
            travel_style=TravelStyle.STANDARD,
            summary="A perfect blend of history, culture, and modern Jaipur experience. Explore the magnificent Taj Mahal, City Palace, and local markets while enjoying authentic Rajasthani cuisine.",
            total_estimated_cost="₹8000-12000",
            packing_tips=[
                "Light summer clothes (cotton and linen)",
                "Sunscreen (SPF 50+)",
                "Comfortable walking shoes",
                "Hat or cap for sun protection",
                "Bottled water",
                "Camera for photography",
                "Traditional Indian attire (for palace visits)",
            ],
            best_time_to_visit="October to March (cool and pleasant weather)",
            important_notes=[
                "Book hotels and taxis in advance during peak season",
                "Hire a local guide for better understanding of monuments",
                "Respect local customs and dress codes at temples",
                "Carry small change for local vendors",
                "Try local fast food but eat at reputable restaurants",
            ],
            itinerary=[
                DayPlan(
                    day=1,
                    title="Arrival & City Exploration",
                    morning=Activity(
                        title="Arrival at Hotel",
                        time_slot="morning",
                        duration="2 hours",
                        description="Check into your hotel and freshen up. The hotel staff will provide you with local area guidance and maps.",
                        category="hotel",
                        location="Hotel",
                        notes="Request for restaurant recommendations from the hotel staff",
                    ),
                    afternoon=Activity(
                        title="City Palace & Jantar Mantar",
                        time_slot="afternoon",
                        duration="4 hours",
                        description="Visit the magnificent City Palace, still partially a royal residence. Then explore the UNESCO World Heritage Site of Jantar Mantar, an astronomical observation monument.",
                        category="attraction",
                        location="City Palace, Jaipur",
                        cost_estimate="₹500",
                        notes="Photography allowed. Best light for photos between 3-5 PM",
                    ),
                    evening=Activity(
                        title="Hawa Mahal & Local Market",
                        time_slot="evening",
                        duration="2 hours",
                        description="Visit the iconic Hawa Mahal (Palace of Winds) and explore the surrounding pink city markets. Enjoy evening tea at a local cafe.",
                        category="leisure",
                        location="Hawa Mahal, Jaipur",
                        cost_estimate="₹200",
                        notes="Visit at sunset for the best views and photography",
                    ),
                    meals=[
                        "Breakfast at hotel",
                        "Lunch at local restaurant (Rajasthani thali)",
                        "Dinner at traditional restaurant near Hawa Mahal",
                    ],
                    accommodation="Premium mid-range hotel near City Palace",
                    transportation="Use hotel-arranged taxi or local auto-rickshaw",
                    total_cost_estimate="₹2500-3500",
                    daily_notes="Stay hydrated and use sunscreen throughout the day",
                ),
                DayPlan(
                    day=2,
                    title="Taj Mahal & Agra Adventure",
                    morning=Activity(
                        title="Early Morning Railway to Agra",
                        time_slot="morning",
                        duration="3 hours",
                        description="Travel to Agra by early morning train (4 hours). Trains are affordable and a good local experience.",
                        category="travel",
                        location="Jaipur to Agra",
                        cost_estimate="₹1000",
                        notes="Breakfast served on train. Bring packed snacks for variety",
                    ),
                    afternoon=Activity(
                        title="Taj Mahal - Pinnacle of Love",
                        time_slot="afternoon",
                        duration="4 hours",
                        description="Visit the world-famous Taj Mahal. Explore its architecture, gardens, and the intricate intarsia work. Hire a guide for detailed historical insights.",
                        category="attraction",
                        location="Agra",
                        cost_estimate="₹500",
                        notes="Visit after lunch when crowds are slightly less. Arrive early morning next time for ethereal light",
                    ),
                    evening=Activity(
                        title="Agra Fort & River Walk",
                        time_slot="evening",
                        duration="2.5 hours",
                        description="Explore the magnificent Agra Fort, once a residence of Mughal emperors. Enjoy a peaceful walk along the Yamuna River during sunset.",
                        category="attraction",
                        location="Agra",
                        cost_estimate="₹300",
                        notes="Beautiful sunset views from the fort. Bring a camera",
                    ),
                    meals=[
                        "Breakfast on train",
                        "Lunch at restaurant with Taj Mahal view",
                        "Dinner at traditional Mughlai restaurant",
                    ],
                    accommodation="Budget hotel in Agra (one night)",
                    transportation="Train and local taxis",
                    total_cost_estimate="₹4000-5000",
                    daily_notes="Taj Mahal is best visited during morning or evening light. Stay safe and use official guides",
                ),
                DayPlan(
                    day=3,
                    title="Return to Jaipur & Heritage Sites",
                    morning=Activity(
                        title="Return to Jaipur by Train",
                        time_slot="morning",
                        duration="4.5 hours",
                        description="Take the mid-morning train back to Jaipur. Enjoy the journey through rural Rajasthan.",
                        category="travel",
                        location="Agra to Jaipur",
                        cost_estimate="₹1000",
                        notes="Book return tickets while in Agra. Window seats offer great views",
                    ),
                    afternoon=Activity(
                        title="Albert Hall Museum",
                        time_slot="afternoon",
                        duration="2 hours",
                        description="Visit Albert Hall Museum, showcasing Rajasthani art, architecture, and artifacts. Beautiful Indo-Saracenic building.",
                        category="attraction",
                        location="Albert Hall, Jaipur",
                        cost_estimate="₹100",
                        notes="Audio guide available. Photography allowed without flash",
                    ),
                    evening=Activity(
                        title="Shopping & Local Cuisine Experience",
                        time_slot="evening",
                        duration="3 hours",
                        description="Explore local markets for handicrafts, textiles, and souvenirs. Enjoy authentic Rajasthani dinner.",
                        category="leisure",
                        location="Local Markets, Jaipur",
                        cost_estimate="₹1000-2000",
                        notes="Bargain politely at markets. Try Ghevar and Malpua for dessert",
                    ),
                    meals=[
                        "Breakfast on train",
                        "Light lunch after reaching Jaipur",
                        "Farewell dinner with local specialties",
                    ],
                    accommodation="Same hotel as first night",
                    transportation="Train and local transportation",
                    total_cost_estimate="₹3000-4000",
                    daily_notes="Last evening to capture memories and purchase souvenirs",
                ),
            ],
        )

        return example_response

    except Exception as e:
        logger.error(f"Error generating example itinerary: {str(e)}")
        raise HTTPException(status_code=500, detail="Error generating example itinerary")


@router.get(
    "/health",
    summary="Check itinerary service health",
    description="Verify that the itinerary generation service is working",
)
async def check_itinerary_health():
    """
    Check the health status of the itinerary generation service

    Returns:
    - Service status
    - Groq API availability
    - Supabase connectivity
    - Features available
    """
    try:
        logger.info("Checking itinerary service health")

        itinerary_gen = get_itinerary_generator()
        supabase_service = itinerary_gen.supabase_service

        return {
            "status": "healthy",
            "service": "itinerary_generator",
            "groq_api_configured": bool(itinerary_gen.groq_client),
            "supabase_configured": bool(supabase_service),
            "features": {
                "itinerary_generation": True,
                "travel_styles": True,
                "ai_powered": True,
                "supported_destinations": "All destinations in Supabase",
            },
            "travel_styles_available": [
                "budget",
                "standard",
                "luxury",
                "adventure",
                "romance",
                "family",
            ],
            "max_days": 30,
            "min_days": 1,
        }

    except Exception as e:
        logger.error(f"Itinerary service health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Itinerary service unavailable")
