#!/usr/bin/env python3
"""
Intent Detection & Routing System - Test Suite
Tests the complete pipeline: detect intent → route → format response
"""

import asyncio
import json
from typing import Dict, List
from app.services.intent_detector import get_intent_detector, IntentType
from app.services.tourism_router import get_tourism_router
from app.services.response_formatter import get_response_formatter
from app.services.chatbot import get_chatbot

# Test queries covering all intent types
TEST_QUERIES = [
    # Destination Information
    {
        "query": "Tell me about Taj Mahal",
        "expected_intent": IntentType.DESTINATION,
        "category": "Destination Information"
    },
    {
        "query": "What are the main attractions in Jaipur?",
        "expected_intent": IntentType.DESTINATION,
        "category": "Destination Information"
    },
    {
        "query": "Describe the history of Varanasi",
        "expected_intent": IntentType.DESTINATION,
        "category": "Destination Information"
    },
    
    # Hotel Information
    {
        "query": "Where should I stay in Goa?",
        "expected_intent": IntentType.HOTEL,
        "category": "Hotel Information"
    },
    {
        "query": "Best hotels in Jaipur",
        "expected_intent": IntentType.HOTEL,
        "category": "Hotel Information"
    },
    {
        "query": "Luxury resorts in Kerala",
        "expected_intent": IntentType.HOTEL,
        "category": "Hotel Information"
    },
    
    # Restaurant Information
    {
        "query": "Where can I eat in Mumbai?",
        "expected_intent": IntentType.RESTAURANT,
        "category": "Restaurant Information"
    },
    {
        "query": "Best restaurants in Delhi",
        "expected_intent": IntentType.RESTAURANT,
        "category": "Restaurant Information"
    },
    {
        "query": "What are good dining options in Goa?",
        "expected_intent": IntentType.RESTAURANT,
        "category": "Restaurant Information"
    },
    
    # Weather Information
    {
        "query": "What is the weather in Kerala?",
        "expected_intent": IntentType.WEATHER,
        "category": "Weather Information"
    },
    {
        "query": "Best time to visit Darjeeling",
        "expected_intent": IntentType.WEATHER,
        "category": "Weather Information"
    },
    {
        "query": "Climate of Himachal Pradesh",
        "expected_intent": IntentType.WEATHER,
        "category": "Weather Information"
    },
    
    # Itinerary Planning
    {
        "query": "Plan a 3-day trip to Goa",
        "expected_intent": IntentType.ITINERARY,
        "category": "Itinerary Planning"
    },
    {
        "query": "Create an itinerary for Jaipur",
        "expected_intent": IntentType.ITINERARY,
        "category": "Itinerary Planning"
    },
    {
        "query": "What should I do in Darjeeling for a week?",
        "expected_intent": IntentType.ITINERARY,
        "category": "Itinerary Planning"
    },
    
    # Transport Information
    {
        "query": "How to reach Mumbai from Delhi?",
        "expected_intent": IntentType.TRANSPORT,
        "category": "Transport Information"
    },
    {
        "query": "Travel options to Goa",
        "expected_intent": IntentType.TRANSPORT,
        "category": "Transport Information"
    },
    {
        "query": "Best way to get to Varanasi",
        "expected_intent": IntentType.TRANSPORT,
        "category": "Transport Information"
    },
    
    # General/Unclear Queries
    {
        "query": "Tell me a joke about travel",
        "expected_intent": IntentType.GENERAL,
        "category": "General Query"
    },
    {
        "query": "What is 2+2?",
        "expected_intent": IntentType.GENERAL,
        "category": "General Query"
    },
]


class BColors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str):
    """Print a bold header"""
    print(f"\n{BColors.BOLD}{BColors.HEADER}{'='*70}")
    print(f"{text}")
    print(f"{'='*70}{BColors.ENDC}\n")


def print_section(text: str):
    """Print a section header"""
    print(f"\n{BColors.OKBLUE}{BColors.BOLD}>>> {text}{BColors.ENDC}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{BColors.OKGREEN}✓ {text}{BColors.ENDC}")


def print_fail(text: str):
    """Print failure message"""
    print(f"{BColors.FAIL}✗ {text}{BColors.ENDC}")


def print_warning(text: str):
    """Print warning message"""
    print(f"{BColors.WARNING}⚠ {text}{BColors.ENDC}")


def print_info(text: str):
    """Print info message"""
    print(f"{BColors.OKBLUE}ℹ {text}{BColors.ENDC}")


async def test_intent_detector():
    """Test the IntentDetector service"""
    print_header("TEST 1: Intent Detection")
    
    detector = get_intent_detector()
    print_info("Initialized IntentDetector\n")
    
    # Test single query
    test_query = "Tell me about Taj Mahal"
    intent = detector.detect_intent(test_query)
    
    print(f"Query: {test_query}")
    print(f"Detected Intent: {intent.intent.value}")
    print(f"Confidence: {intent.confidence:.2%}")
    print(f"Entity: {intent.entity or 'Not extracted'}\n")
    
    if intent.intent == IntentType.DESTINATION:
        print_success("Correct intent detected")
    else:
        print_fail("Wrong intent detected")
    
    # Test similar intents
    print_section("Similar Intents Ranking")
    similar = detector.get_similar_intents(test_query, top_n=3)
    for i, (intent_type, score) in enumerate(similar, 1):
        print(f"  {i}. {intent_type.value}: {score:.2%}")


async def test_tourism_router():
    """Test the TourismRouter service"""
    print_header("TEST 2: Tourism Data Routing")
    
    detector = get_intent_detector()
    router = get_tourism_router()
    print_info("Initialized IntentDetector and TourismRouter\n")
    
    # Test destination routing
    test_query = "What are the attractions in Jaipur?"
    intent = detector.detect_intent(test_query)
    data = await router.route_and_fetch(intent)
    
    print(f"Query: {test_query}")
    print(f"Intent: {intent.intent.value}")
    print(f"Entity: {intent.entity}\n")
    
    if data and data.data:
        print_success(f"Data fetched successfully")
        print(f"Data sources used: {', '.join(data.sources)}")
        print(f"Keys in data: {', '.join(data.data.keys())}\n")
        
        # Show sample data
        print_section("Sample Data Retrieved")
        for key, value in list(data.data.items())[:2]:
            if isinstance(value, list) and value:
                print(f"{key}: {len(value)} items")
                if isinstance(value[0], dict):
                    print(f"  Sample: {list(value[0].keys())}")
            elif isinstance(value, dict):
                print(f"{key}: {len(value)} items")
            elif isinstance(value, str):
                print(f"{key}: {value[:50]}...")
    else:
        print_warning("No data returned (may be GENERAL intent)")


async def test_response_formatter():
    """Test the ResponseFormatter service"""
    print_header("TEST 3: Response Formatting with LLaMA 3")
    
    detector = get_intent_detector()
    router = get_tourism_router()
    formatter = get_response_formatter()
    print_info("Initialized intent detector, router, and response formatter\n")
    
    test_query = "Tell me about Goa beaches"
    intent = detector.detect_intent(test_query)
    data = await router.route_and_fetch(intent)
    
    print(f"Query: {test_query}")
    print(f"Intent: {intent.intent.value}\n")
    
    print_section("Formatting Response with Groq LLaMA 3...")
    response = await formatter.format_response(data, test_query)
    
    print(f"Response:\n{response}\n")
    
    # Validate response
    if len(response) > 50:
        print_success("Response generated successfully")
        print(f"Response length: {len(response)} characters")
    else:
        print_warning("Response seems too short")


async def test_full_chatbot_pipeline():
    """Test the complete ChatBot pipeline"""
    print_header("TEST 4: Full Chatbot Pipeline")
    
    chatbot = get_chatbot()
    print_info("Initialized ChatBot (all layers)\n")
    
    # Test multiple queries
    test_queries = [
        "What can I see in Taj Mahal?",
        "Best hotels in Jaipur",
        "Restaurants in Goa",
        "Weather in Kerala"
    ]
    
    for query in test_queries:
        print_section(f"Processing: {query}")
        response = await chatbot.process_message(query)
        print(f"Response:\n{response[:200]}...\n" if len(response) > 200 else f"Response:\n{response}\n")


async def test_intent_accuracy():
    """Test intent detection accuracy across all test queries"""
    print_header("TEST 5: Intent Detection Accuracy")
    
    detector = get_intent_detector()
    print_info(f"Testing {len(TEST_QUERIES)} queries\n")
    
    results_by_category: Dict[str, List[bool]] = {}
    correct = 0
    total = 0
    
    for test in TEST_QUERIES:
        query = test["query"]
        expected = test["expected_intent"]
        category = test["category"]
        
        intent = detector.detect_intent(query)
        is_correct = intent.intent == expected
        
        if category not in results_by_category:
            results_by_category[category] = []
        results_by_category[category].append(is_correct)
        
        if is_correct:
            correct += 1
        total += 1
        
        status = "✓" if is_correct else "✗"
        print(f"{status} [{intent.intent.value:12}] {query[:50]:<50}")
    
    print_section("Accuracy by Category")
    for category, results in sorted(results_by_category.items()):
        accuracy = sum(results) / len(results) * 100
        symbol = "✓" if accuracy == 100 else "⚠"
        print(f"{symbol} {category:30} {accuracy:6.1f}% ({sum(results)}/{len(results)})")
    
    overall_accuracy = correct / total * 100
    print_section(f"Overall Accuracy: {overall_accuracy:.1f}% ({correct}/{total})")
    
    if overall_accuracy >= 90:
        print_success("Excellent intent detection accuracy!")
    elif overall_accuracy >= 80:
        print_success("Good intent detection accuracy")
    else:
        print_warning("Consider improving intent patterns")


async def test_entity_extraction():
    """Test entity extraction functionality"""
    print_header("TEST 6: Entity Extraction")
    
    detector = get_intent_detector()
    print_info("Testing destination name extraction\n")
    
    entity_tests = [
        ("Tell me about Delhi", "Delhi"),
        ("Hotels in Jaipur", "Jaipur"),
        ("What to do in Goa", "Goa"),
        ("Best restaurants in Mumbai", "Mumbai"),
        ("Plan a trip to Kerala", "Kerala"),
    ]
    
    correct = 0
    for query, expected_entity in entity_tests:
        intent = detector.detect_intent(query)
        extracted = intent.entity
        is_correct = expected_entity.lower() in (extracted or "").lower()
        
        status = "✓" if is_correct else "✗"
        print(f"{status} Query: {query}")
        print(f"  Expected: {expected_entity}, Extracted: {extracted}")
        
        if is_correct:
            correct += 1
    
    print_section(f"Entity Extraction Accuracy: {correct}/{len(entity_tests)} ({correct*100//len(entity_tests)}%)")


async def main():
    """Run all tests"""
    print_header("TOURISM CHATBOT - INTENT DETECTION & ROUTING TEST SUITE")
    
    try:
        # Run tests in order
        await test_intent_detector()
        await test_intent_accuracy()
        await test_entity_extraction()
        await test_tourism_router()
        await test_response_formatter()
        await test_full_chatbot_pipeline()
        
        print_header("TEST SUITE COMPLETED")
        print_success("All tests completed successfully!")
        
    except Exception as e:
        print_header("ERROR OCCURRED")
        print_fail(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print(f"\n{BColors.OKGREEN}Starting Intent Detection Test Suite...{BColors.ENDC}\n")
    asyncio.run(main())
