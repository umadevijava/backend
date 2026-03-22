#!/bin/bash
# AI-Powered Itinerary Generator - Quick Test Script
# Run this to verify the itinerary generator is working correctly

set -e

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  🧳 AI-Powered Itinerary Generator - Quick Test Suite            ║"
echo "║  Run this script to verify all endpoints are working              ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

BASE_URL="http://localhost:8000"

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# Function to test api endpoint
test_endpoint() {
    local name=$1
    local method=$2
    local endpoint=$3
    local data=$4
    
    echo ""
    echo -n "Testing: $name..."
    
    if [ "$method" = "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" \
            -H "Content-Type: application/json" \
            -d "$data" \
            "$BASE_URL$endpoint")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [[ "$http_code" == "200" || "$http_code" == "201" ]]; then
        echo -e " ${GREEN}✓ PASS${NC} (HTTP $http_code)"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        
        if [ ! -z "$5" ]; then
            echo "  Response preview:"
            echo "$body" | python -m json.tool 2>/dev/null | head -n 10 | sed 's/^/    /'
            echo "    ..."
        fi
    else
        echo -e " ${RED}✗ FAIL${NC} (HTTP $http_code)"
        echo "  Error: $body"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
}

# Test 1: Health Check
test_endpoint \
    "Health Check" \
    "GET" \
    "/api/v1/itinerary/health" \
    "" \
    true

# Test 2: Get Travel Styles
test_endpoint \
    "Get Travel Styles" \
    "GET" \
    "/api/v1/itinerary/styles" \
    "" \
    true

# Test 3: Get Example Itinerary
test_endpoint \
    "Get Example Itinerary" \
    "GET" \
    "/api/v1/itinerary/example" \
    "" \
    false

# Test 4: Generate Simple Itinerary (Budget)
test_endpoint \
    "Generate 3-Day Budget Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Jaipur","days":3,"travel_style":"budget"}' \
    true

# Test 5: Generate Standard Itinerary
test_endpoint \
    "Generate 4-Day Standard Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Goa","days":4,"travel_style":"standard","interests":["beaches","food"]}' \
    false

# Test 6: Generate Adventure Itinerary
test_endpoint \
    "Generate 5-Day Adventure Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Himachal Pradesh","days":5,"travel_style":"adventure","interests":["trekking","camping"]}' \
    false

# Test 7: Generate Luxury Itinerary
test_endpoint \
    "Generate 5-Day Luxury Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Mumbai","days":5,"travel_style":"luxury","group_type":"couple"}' \
    false

# Test 8: Generate Family Itinerary
test_endpoint \
    "Generate 4-Day Family Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Bangalore","days":4,"travel_style":"family","group_type":"family","interests":["amusement_parks"]}' \
    false

# Test 9: Generate Romance Itinerary
test_endpoint \
    "Generate 5-Day Romance Itinerary" \
    "POST" \
    "/api/v1/itinerary/generate" \
    '{"destination":"Kerala","days":5,"travel_style":"romance","group_type":"couple","interests":["backwaters","spa"]}' \
    false

# Test 10: Error Handling - Invalid Destination
echo ""
echo -n "Testing: Error Handling (Invalid Destination)..."
response=$(curl -s -w "\n%{http_code}" -X POST \
    -H "Content-Type: application/json" \
    -d '{"destination":"InvalidCity999","days":3}' \
    "$BASE_URL/api/v1/itinerary/generate")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n-1)

if [[ "$http_code" == "400" ]]; then
    echo -e " ${GREEN}✓ PASS${NC} (HTTP $http_code - Properly rejected invalid destination)"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e " ${RED}✗ FAIL${NC} (HTTP $http_code - Should be 400)"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi

# Summary
echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  📊 Test Results Summary                                          ║"
echo "╠════════════════════════════════════════════════════════════════════╣"
echo "│  Tests Passed: ${GREEN}$TESTS_PASSED${NC}"
echo "│  Tests Failed: ${RED}$TESTS_FAILED${NC}"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Itinerary generator is working correctly.${NC}"
    echo ""
    echo "📖 Next steps:"
    echo "   1. Review ITINERARY_GENERATOR_GUIDE.md for complete documentation"
    echo "   2. Check ITINERARY_QUICK_REFERENCE.md for API reference"
    echo "   3. Visit http://localhost:8000/docs for interactive Swagger UI"
    echo "   4. Try POST /api/v1/itinerary/generate with different parameters"
    echo ""
    exit 0
else
    echo -e "${RED}❌ Some tests failed. Please check the errors above.${NC}"
    echo ""
    echo "💡 Troubleshooting:"
    echo "   1. Make sure backend is running: python main.py"
    echo "   2. Check that Supabase is configured (SUPABASE_URL, SUPABASE_KEY)"
    echo "   3. Check that Groq API key is configured (GROQ_API_KEY)"
    echo "   4. Verify database has some destinations"
    echo ""
    exit 1
fi
