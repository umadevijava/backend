"""
Example usage of Supabase service for Tourism Guide Chatbot

This script demonstrates how to use the SupabaseService to interact with
the tourism database and chat history.
"""

import asyncio
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def example_destination_operations():
    """Example: Destination operations"""
    from app.services.supabase_service import get_supabase_service
    
    supabase = get_supabase_service()
    
    print("\n" + "="*60)
    print("🏛️  DESTINATION OPERATIONS")
    print("="*60)
    
    # 1. Get all destinations
    print("\n1️⃣  Fetching all destinations...")
    destinations = await supabase.get_all_destinations()
    if destinations:
        print(f"✅ Found {len(destinations)} destinations")
        for dest in destinations[:3]:  # Show first 3
            print(f"   - {dest.name} ({dest.state}) - Rating: {dest.rating}/5")
    else:
        print("❌ No destinations found")
    
    # 2. Search destinations by name
    print("\n2️⃣  Searching for 'Taj'...")
    search_results = await supabase.search_destinations("Taj", search_type="name")
    if search_results.destinations:
        print(f"✅ Found {search_results.total} results")
        for dest in search_results.destinations:
            print(f"   - {dest.name}")
    else:
        print("❌ No matching destinations")
    
    # 3. Search destinations by state
    print("\n3️⃣  Searching for destinations in 'Rajasthan'...")
    rajasthan_dests = await supabase.get_destinations_by_state("Rajasthan")
    if rajasthan_dests:
        print(f"✅ Found {len(rajasthan_dests)} destinations in Rajasthan")
        for dest in rajasthan_dests:
            print(f"   - {dest.name} - {dest.state}")
    else:
        print("❌ No destinations found in Rajasthan")
    
    # 4. Get first destination ID for further operations
    if destinations:
        destination_id = destinations[0].id
        print(f"\n4️⃣  Using destination: {destinations[0].name} (ID: {destination_id})")
        return destination_id
    
    return None


async def example_related_entities(destination_id: str):
    """Example: Get hotels, restaurants, and attractions"""
    from app.services.supabase_service import get_supabase_service
    
    supabase = get_supabase_service()
    
    print("\n" + "="*60)
    print("🏨  RELATED ENTITIES (Hotels, Restaurants, Attractions)")
    print("="*60)
    
    # 1. Get hotels
    print(f"\n1️⃣  Fetching hotels for {destination_id[:8]}...")
    hotels = await supabase.get_hotels_by_destination(destination_id)
    if hotels:
        print(f"✅ Found {len(hotels)} hotels")
        for hotel in hotels[:2]:  # Show first 2
            amenities = ", ".join(hotel.amenities) if hotel.amenities else "N/A"
            print(f"   - {hotel.name}")
            print(f"     Price: {hotel.price_range} | Rating: {hotel.rating}/5")
            print(f"     Amenities: {amenities}")
    else:
        print("❌ No hotels found")
    
    # 2. Get restaurants
    print(f"\n2️⃣  Fetching restaurants...")
    restaurants = await supabase.get_restaurants_by_destination(destination_id)
    if restaurants:
        print(f"✅ Found {len(restaurants)} restaurants")
        for rest in restaurants[:2]:  # Show first 2
            print(f"   - {rest.name}")
            print(f"     Cuisine: {rest.cuisine_type} | Price: {rest.price_range}")
            print(f"     Rating: {rest.rating}/5")
    else:
        print("❌ No restaurants found")
    
    # 3. Get attractions
    print(f"\n3️⃣  Fetching attractions...")
    attractions = await supabase.get_attractions_by_destination(destination_id)
    if attractions:
        print(f"✅ Found {len(attractions)} attractions")
        for attr in attractions[:2]:  # Show first 2
            print(f"   - {attr.name}")
            print(f"     Type: {attr.type} | Entry Fee: ${attr.entry_fee}")
            print(f"     Timings: {attr.timings}")
    else:
        print("❌ No attractions found")
    
    # 4. Get full destination with details
    print(f"\n4️⃣  Fetching complete destination details...")
    full_destination = await supabase.get_destination_with_details(destination_id)
    if full_destination:
        print(f"✅ Got complete details for: {full_destination.name}")
        print(f"   Hotels: {len(full_destination.hotels or [])}")
        print(f"   Restaurants: {len(full_destination.restaurants or [])}")
        print(f"   Attractions: {len(full_destination.attractions or [])}")
    else:
        print("❌ Failed to get destination details")


async def example_chat_operations():
    """Example: Chat history operations"""
    from app.services.supabase_service import get_supabase_service
    
    supabase = get_supabase_service()
    
    print("\n" + "="*60)
    print("💬 CHAT HISTORY OPERATIONS")
    print("="*60)
    
    user_id = "demo_user_001"
    
    # 1. Save a chat message
    print(f"\n1️⃣  Saving chat message for user: {user_id}...")
    chat_msg = await supabase.save_chat_message(
        user_id=user_id,
        message="What are the best hotels in Rajasthan?",
        response="The best hotels in Rajasthan include luxury heritage hotels like "
                 "Rambagh Palace, Samode Palace, and many mid-range options. "
                 "Budget hotels are also available in cities like Jaipur.",
        destination_id=None  # Not specific to a destination
    )
    if chat_msg:
        print(f"✅ Chat message saved with ID: {chat_msg.id}")
        print(f"   Query: {chat_msg.message}")
        print(f"   Response: {chat_msg.response[:50]}...")
    else:
        print("❌ Failed to save chat message (chat_history table may not exist)")
    
    # 2. Save another message
    print(f"\n2️⃣  Saving another chat message...")
    another_msg = await supabase.save_chat_message(
        user_id=user_id,
        message="Tell me about Taj Mahal",
        response="The Taj Mahal is an iconic ivory-white marble mausoleum built "
                 "by Mughal Emperor Shah Jahan. It's one of the Seven Wonders "
                 "of the World and is located in Agra, Uttar Pradesh.",
        destination_id="destination-uuid"  # Associated with a destination
    )
    if another_msg:
        print(f"✅ Second message saved")
    
    # 3. Get user chat history
    print(f"\n3️⃣  Retrieving chat history...")
    history = await supabase.get_chat_history(user_id, limit=10)
    if history.messages:
        print(f"✅ Retrieved {history.total} messages")
        for msg in history.messages[:3]:  # Show first 3
            print(f"   👤 User: {msg.message[:40]}...")
            print(f"   🤖 Bot: {msg.response[:40]}...")
            print()
    else:
        print("❌ No chat history found")
    
    # 4. Delete chat history
    print(f"\n4️⃣  Deleting chat history (optional)...")
    # Uncomment to delete:
    # deleted = await supabase.delete_chat_history(user_id)
    # if deleted:
    #     print(f"✅ Chat history deleted for {user_id}")
    print("⏭️  Skipped (uncomment to delete)")


async def example_error_handling():
    """Example: Error handling"""
    from app.services.supabase_service import get_supabase_service
    
    supabase = get_supabase_service()
    
    print("\n" + "="*60)
    print("⚠️  ERROR HANDLING EXAMPLES")
    print("="*60)
    
    # 1. Invalid destination ID
    print("\n1️⃣  Requesting non-existent destination...")
    fake_id = "00000000-0000-0000-0000-000000000000"
    result = await supabase.get_destination_by_id(fake_id)
    if result:
        print(f"Found: {result.name}")
    else:
        print(f"✅ Gracefully handled: Destination not found (returns None)")
    
    # 2. Short search query
    print("\n2️⃣  Searching with too-short query...")
    search_result = await supabase.search_destinations("a", search_type="name")
    print(f"✅ Returns empty response with message: {search_result.query}")
    
    # 3. Supabase not configured
    print("\n3️⃣  When Supabase is not configured...")
    print("✅ Service handles gracefully:")
    print("   - Returns empty lists/None")
    print("   - Logs warnings")
    print("   - API endpoints return 404 with clear error messages")


async def main():
    """Run all examples"""
    print("\n")
    print("╔═════════════════════════════════════════════════════════════╗")
    print("║  🌍 Tourism Guide Chatbot - Supabase Service Examples      ║")
    print("╚═════════════════════════════════════════════════════════════╝")
    
    try:
        # Example 1: Destinations
        destination_id = await example_destination_operations()
        
        # Example 2: Related entities (only if we have a destination ID)
        if destination_id:
            await example_related_entities(destination_id)
        
        # Example 3: Chat operations
        await example_chat_operations()
        
        # Example 4: Error handling
        await example_error_handling()
        
        print("\n" + "="*60)
        print("✅ All examples completed!")
        print("="*60)
        print("\nNext steps:")
        print("1. Run the backend: python main.py")
        print("2. Visit API docs: http://localhost:8000/docs")
        print("3. Test endpoints in Swagger UI")
        print("4. Integrate with frontend\n")
        
    except Exception as e:
        logger.error(f"Error running examples: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Ensure Supabase credentials are in .env")
        print("2. Check that database schema is created in Supabase")
        print("3. Verify Python environment has all dependencies installed")
        print("4. Check logs for detailed error messages")


if __name__ == "__main__":
    asyncio.run(main())
