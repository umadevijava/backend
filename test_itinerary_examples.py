"""
Test Examples for AI-Powered Itinerary Generator
Run these commands to test the itinerary generation system
"""

# ============================================================================
# CURL EXAMPLES - Run in terminal
# ============================================================================

# TEST 1: Simple 3-Day Budget Itinerary
echo "TEST 1: 3-Day Budget Itinerary for Jaipur"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "budget"
  }'

# TEST 2: Standard Style with All Parameters
echo -e "\n\nTEST 2: 4-Day Standard Itinerary with Full Details"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 4,
    "travel_style": "standard",
    "budget_per_day": "₹5000-8000",
    "interests": ["beaches", "food", "water_sports"],
    "group_type": "couple"
  }'

# TEST 3: Luxury 5-Day Itinerary
echo -e "\n\nTEST 3: 5-Day Luxury Itinerary"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Mumbai",
    "days": 5,
    "travel_style": "luxury",
    "interests": ["shopping", "nightlife", "fine_dining"],
    "group_type": "group"
  }'

# TEST 4: Adventure Style Trip
echo -e "\n\nTEST 4: 7-Day Adventure Itinerary"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Himachal Pradesh",
    "days": 7,
    "travel_style": "adventure",
    "interests": ["trekking", "camping", "rock_climbing"],
    "group_type": "solo"
  }'

# TEST 5: Romance/Honeymoon
echo -e "\n\nTEST 5: Romantic 5-Day Getaway"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Kerala",
    "days": 5,
    "travel_style": "romance",
    "interests": ["backwaters", "beaches", "spa"],
    "group_type": "couple"
  }'

# TEST 6: Family Vacation
echo -e "\n\nTEST 6: Family-Friendly 4-Day Trip"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Bangalore",
    "days": 4,
    "travel_style": "family",
    "interests": ["amusement_parks", "science", "nature"],
    "group_type": "family"
  }'

# TEST 7: Get Available Travel Styles
echo -e "\n\nTEST 7: Available Travel Styles"
curl http://localhost:8000/api/v1/itinerary/styles | python -m json.tool

# TEST 8: Get Example Itinerary
echo -e "\n\nTEST 8: Example Itinerary Response"
curl http://localhost:8000/api/v1/itinerary/example | python -m json.tool

# TEST 9: Health Check
echo -e "\n\nTEST 9: Service Health"
curl http://localhost:8000/api/v1/itinerary/health | python -m json.tool

# TEST 10: Error - Invalid Destination
echo -e "\n\nTEST 10: Error Handling - Invalid Destination"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "FakeCity123",
    "days": 3,
    "travel_style": "standard"
  }'

# TEST 11: Multi-day Extended Trip
echo -e "\n\nTEST 11: 15-Day Extended Adventure"
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Varanasi",
    "days": 7,
    "travel_style": "budget",
    "interests": ["spirituality", "culture", "history"],
    "group_type": "solo"
  }' | python -m json.tool


# ============================================================================
# PYTHON EXAMPLES - Run with: python -i <this_file>
# ============================================================================

import asyncio
from app.schemas.itinerary import ItineraryRequest, TravelStyle
from app.services.itinerary_generator import get_itinerary_generator
import json


async def test_simple_generation():
    """Test 1: Generate simple itinerary"""
    print("\n" + "="*60)
    print("TEST 1: Simple 3-Day Jaipur Itinerary")
    print("="*60)
    
    generator = get_itinerary_generator()
    
    request = ItineraryRequest(
        destination="Jaipur",
        days=3,
        travel_style=TravelStyle.STANDARD
    )
    
    response = await generator.generate_itinerary(request)
    
    if response.status == "success":
        print(f"✓ Generated itinerary for {response.destination}")
        print(f"  Days: {response.days}")
        print(f"  Style: {response.travel_style}")
        print(f"  Budget: {response.total_estimated_cost}")
        print(f"  Days in itinerary: {len(response.itinerary)}")
        
        for day in response.itinerary:
            print(f"\n  Day {day.day}: {day.title}")
            if day.morning:
                print(f"    ☀️  Morning: {day.morning.title}")
            if day.afternoon:
                print(f"    🌤️  Afternoon: {day.afternoon.title}")
            if day.evening:
                print(f"    🌙 Evening: {day.evening.title}")
    else:
        print(f"✗ Error: {response.message}")


async def test_all_travel_styles():
    """Test 2: Generate itineraries for all travel styles"""
    print("\n" + "="*60)
    print("TEST 2: All Travel Styles for Goa")
    print("="*60)
    
    generator = get_itinerary_generator()
    styles = [
        TravelStyle.BUDGET,
        TravelStyle.STANDARD,
        TravelStyle.LUXURY,
        TravelStyle.ADVENTURE,
        TravelStyle.ROMANCE,
        TravelStyle.FAMILY
    ]
    
    for style in styles:
        request = ItineraryRequest(
            destination="Goa",
            days=3,
            travel_style=style
        )
        
        response = await generator.generate_itinerary(request)
        
        if response.status == "success":
            print(f"\n✓ {style.value.upper()}")
            print(f"  Budget: {response.total_estimated_cost}")
            print(f"  Summary: {response.summary[:100]}...")
        else:
            print(f"✗ {style.value}: {response.message}")


async def test_with_interests():
    """Test 3: Generate with interests for personalization"""
    print("\n" + "="*60)
    print("TEST 3: Personalized Itinerary with Interests")
    print("="*60)
    
    generator = get_itinerary_generator()
    
    request = ItineraryRequest(
        destination="Varanasi",
        days=3,
        travel_style=TravelStyle.BUDGET,
        interests=["spirituality", "culture", "history"],
        group_type="solo"
    )
    
    response = await generator.generate_itinerary(request)
    
    if response.status == "success":
        print(f"✓ Generated personalized itinerary")
        print(f"  Destination: {response.destination}")
        print(f"  Interests: {request.interests}")
        print(f"  Important Notes:")
        for note in response.important_notes or []:
            print(f"    • {note}")
    else:
        print(f"✗ Error: {response.message}")


async def test_different_durations():
    """Test 4: Generate itineraries of different durations"""
    print("\n" + "="*60)
    print("TEST 4: Different Durations")
    print("="*60)
    
    generator = get_itinerary_generator()
    durations = [2, 5, 10]
    
    for days in durations:
        request = ItineraryRequest(
            destination="Goa",
            days=days,
            travel_style=TravelStyle.ADVENTURE
        )
        
        response = await generator.generate_itinerary(request)
        
        if response.status == "success":
            print(f"\n✓ {days}-day itinerary")
            print(f"  Total cost: {response.total_estimated_cost}")
            print(f"  Days generated: {len(response.itinerary)}")
        else:
            print(f"✗ {days} days: {response.message}")


async def test_error_handling():
    """Test 5: Error handling for invalid inputs"""
    print("\n" + "="*60)
    print("TEST 5: Error Handling")
    print("="*60)
    
    generator = get_itinerary_generator()
    
    # Test invalid destination
    request = ItineraryRequest(
        destination="InvalidCity123XYZ",
        days=3,
        travel_style=TravelStyle.STANDARD
    )
    
    response = await generator.generate_itinerary(request)
    
    if response.status == "error":
        print(f"✓ Error handling works")
        print(f"  Error: {response.message}")
        print(f"  Code: {response.code}")
    else:
        print(f"✗ Should have failed for invalid destination")


async def test_detailed_output():
    """Test 6: Verify detailed output structure"""
    print("\n" + "="*60)
    print("TEST 6: Detailed Output Verification")
    print("="*60)
    
    generator = get_itinerary_generator()
    
    request = ItineraryRequest(
        destination="Delhi",
        days=3,
        travel_style=TravelStyle.STANDARD,
        interests=["history", "culture"],
        budget_per_day="₹6000-8000"
    )
    
    response = await generator.generate_itinerary(request)
    
    if response.status == "success":
        print(f"✓ Response structure verified")
        print(f"  Status: {response.status}")
        print(f"  Destination: {response.destination}")
        print(f"  Days: {response.days}")
        print(f"  Summary: {'✓' if response.summary else '✗'}")
        print(f"  Cost estimate: {'✓' if response.total_estimated_cost else '✗'}")
        print(f"  Packing tips: {'✓' if response.packing_tips else '✗'} ({len(response.packing_tips or [])} items)")
        print(f"  Important notes: {'✓' if response.important_notes else '✗'} ({len(response.important_notes or [])} notes)")
        print(f"  Itinerary days: {'✓' if response.itinerary else '✗'} ({len(response.itinerary)} days)")
        
        # Check first day structure
        if response.itinerary:
            day = response.itinerary[0]
            print(f"\n  Day 1 Structure:")
            print(f"    Title: {'✓' if day.title else '✗'}")
            print(f"    Morning: {'✓' if day.morning else '✗'}")
            print(f"    Afternoon: {'✓' if day.afternoon else '✗'}")
            print(f"    Evening: {'✓' if day.evening else '✗'}")
            print(f"    Meals: {'✓' if day.meals else '✗'}")
            print(f"    Accommodation: {'✓' if day.accommodation else '✗'}")
            print(f"    Cost estimate: {'✓' if day.total_cost_estimate else '✗'}")
    else:
        print(f"✗ Error: {response.message}")


async def run_all_tests():
    """Run all tests sequentially"""
    print("\n" + "="*70)
    print("🧪 ITINERARY GENERATOR - COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    try:
        await test_simple_generation()
        await test_with_interests()
        await test_different_durations()
        await test_all_travel_styles()
        await test_detailed_output()
        await test_error_handling()
        
        print("\n" + "="*70)
        print("✅ ALL TESTS COMPLETED")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()


# Run tests
print("\nStarting test suite...")
asyncio.run(run_all_tests())


# ============================================================================
# JAVASCRIPT/REACT EXAMPLES
# ============================================================================

/*
// Example 1: Simple generation
async function generateItinerary() {
  const response = await fetch('/api/v1/itinerary/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      destination: 'Jaipur',
      days: 3,
      travel_style: 'standard'
    })
  });
  
  const itinerary = await response.json();
  console.log(itinerary);
}

// Example 2: With all parameters
async function generatePersonalizedItinerary() {
  const response = await fetch('/api/v1/itinerary/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      destination: 'Goa',
      days: 4,
      travel_style: 'adventure',
      interests: ['beaches', 'water_sports', 'nature'],
      group_type: 'couple',
      budget_per_day: '₹5000-8000'
    })
  });
  
  const data = await response.json();
  
  if (data.status === 'success') {
    displayItinerary(data);
  } else {
    showError(data.message);
  }
}

// Example 3: React Hook
function useItineraryGenerator() {
  const [itinerary, setItinerary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const generate = async (destination, days, style) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/itinerary/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ destination, days, travel_style: style })
      });
      
      const data = await response.json();
      
      if (data.status === 'error') {
        setError(data.message);
      } else {
        setItinerary(data);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  
  return { itinerary, loading, error, generate };
}
*/
