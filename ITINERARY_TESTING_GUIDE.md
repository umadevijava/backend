# Itinerary Generator - Complete Testing Guide

## 📋 Overview

This guide provides comprehensive testing strategies for the AI-Powered Itinerary Generator, including:
- ✅ Health checks and endpoint validation
- ✅ Travel style verification
- ✅ End-to-end itinerary generation
- ✅ Error handling and edge cases
- ✅ Performance benchmarking
- ✅ Integration testing

---

## 🚀 Quick Start - 5-Minute Test

### Prerequisites
```bash
# Terminal 1: Start the backend
cd backend
python main.py

# Terminal 2: Run tests in another terminal
cd backend
```

### Test 1: Health Check
```bash
curl -X GET http://localhost:8000/api/v1/itinerary/health
```

**Expected:** HTTP 200, shows Groq and Supabase status

### Test 2: Travel Styles
```bash
curl -X GET http://localhost:8000/api/v1/itinerary/styles | json_pp
```

**Expected:** HTTP 200, returns 6 travel style options

### Test 3: Generate Simple Itinerary
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "standard"
  }' | json_pp
```

**Expected:** HTTP 200, returns complete 3-day itinerary

---

## 🧪 Comprehensive Test Suite

### Test Category 1: Endpoint Validation

#### 1.1 Health Check Endpoint
```bash
# Test: Health endpoint
curl -X GET http://localhost:8000/api/v1/itinerary/health

# Expected Response (JSON):
{
  "status": "healthy",
  "message": "Itinerary service is operational",
  "groq_configured": true,
  "supabase_configured": true,
  "available_styles": 6,
  "available_destinations": "100+",
  "features": [
    "AI-powered generation",
    "6 travel styles",
    "Real destination data",
    "Cost estimation",
    "Packing tips"
  ]
}
```

**Assertion:** 
- Status code: 200
- groq_configured: true
- supabase_configured: true

---

#### 1.2 Travel Styles Endpoint
```bash
curl -X GET http://localhost:8000/api/v1/itinerary/styles | jq '.'

# Expected: Array of 6 styles
[
  {
    "name": "budget",
    "display_name": "Budget Traveler",
    "daily_budget_range": "₹2000-4000",
    "description": "...",
    "characteristics": ["local_transport", "hostels", "street_food"],
    "best_for": "Backpackers and budget-conscious travelers"
  },
  ...
]
```

**Assertion:**
- Status code: 200
- Array length: 6
- Each style has: name, display_name, daily_budget_range, description

---

#### 1.3 Example Itinerary Endpoint
```bash
curl -X GET http://localhost:8000/api/v1/itinerary/example | jq '.itinerary[0]'

# Expected: Sample 3-day Jaipur itinerary
{
  "day": 1,
  "title": "Arrival & City Exploration",
  "morning": {
    "title": "Arrival at Jaipur Airport",
    "duration": "2 hours",
    ...
  },
  "afternoon": {...},
  "evening": {...},
  ...
}
```

**Assertion:**
- Status code: 200
- Contains full itinerary structure
- 3 days with morning/afternoon/evening activities

---

### Test Category 2: Itinerary Generation Tests

#### 2.1 Minimal Request (Required Fields Only)
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "standard"
  }' | jq '.status'

# Expected: "success"
```

**Validation:**
- Response includes all required fields
- Generated itinerary has exactly 3 days
- Each day has morning/afternoon/evening activities

---

#### 2.2 Complete Request (All Fields)
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 5,
    "travel_style": "luxury",
    "interests": ["beaches", "diving", "nightlife"],
    "budget": 150000,
    "group_type": "couple"
  }' | jq '.destination, .days, .travel_style'

# Expected: "Goa", 5, "luxury"
```

**Validation:**
- All input parameters reflected in response metadata
- Appropriate cost estimates for luxury style
- Couple-focused activities (spa, romantic dining)

---

### Test Category 3: Travel Style Variations

#### 3.1 Budget Travel Style
```bash
PAYLOAD='{
  "destination": "Varanasi",
  "days": 4,
  "travel_style": "budget",
  "interests": ["culture", "spirituality"]
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0].total_cost_estimate'

# Expected: "₹1500-2500" or similar (budget range)
```

**Validation:**
- Cost estimates in budget range (₹2000-4000/day)
- Includes budget accommodations (hostels, guest houses)
- Street food and local transport emphasized
- Free/low-cost attractions (temples, ghats)

---

#### 3.2 Standard Travel Style
```bash
PAYLOAD='{
  "destination": "Bangalore",
  "days": 4,
  "travel_style": "standard"
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0].accommodation'

# Expected: 3-4 star hotels mentioned
```

**Validation:**
- Moderate budgets (₹5000-10000/day)
- 3-4 star hotels
- Mix of local and established restaurants
- Popular attractions

---

#### 3.3 Luxury Travel Style
```bash
PAYLOAD='{
  "destination": "Mumbai",
  "days": 4,
  "travel_style": "luxury"
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0].total_cost_estimate'

# Expected: "₹12000-18000" or higher
```

**Validation:**
- High daily budgets (₹15000-30000+/day)
- 5-star hotels and resorts
- Fine dining and exclusive experiences
- Premium activities (yacht clubs, spas)

---

#### 3.4 Adventure Travel Style
```bash
PAYLOAD='{
  "destination": "Himachal Pradesh",
  "days": 5,
  "travel_style": "adventure",
  "interests": ["trekking", "camping", "paragliding"]
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0].morning'

# Expected: Outdoor/adventure activities in morning
```

**Validation:**
- Adventure-focused activities (trekking, para-gliding, camping)
- Lodge/eco-resort accommodations
- Adventure sports included
- Outdoor meals and experiences

---

#### 3.5 Romance Travel Style
```bash
PAYLOAD='{
  "destination": "Kerala",
  "days": 5,
  "travel_style": "romance",
  "group_type": "couple"
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0]'

# Expected: Romantic experiences
```

**Validation:**
- Couple-focused activities (spa, sunset cruises, romantic dinners)
- Romantic hotels mentioned
- Couple experiences (backwater cruises, beach walks)
- Spa and wellness activities

---

#### 3.6 Family Travel Style
```bash
PAYLOAD='{
  "destination": "Pune",
  "days": 4,
  "travel_style": "family",
  "group_type": "family"
}'

curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" | jq '.itinerary[0]'

# Expected: Family-friendly activities
```

**Validation:**
- Kid-friendly attractions (zoos, theme parks, museums)
- Safe transportation options
- Family-friendly restaurants
- Interactive and educational activities

---

### Test Category 4: Error Handling & Edge Cases

#### 4.1 Invalid Destination
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "InvalidCityXYZ999",
    "days": 3,
    "travel_style": "standard"
  }'

# Expected: HTTP 400
# Response: Error message about destination not found
```

**Assertion:**
- Status code: 400
- Error message includes "destination"
- Helpful message about available destinations

---

#### 4.2 Invalid Travel Style
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "invalid_style"
  }'

# Expected: HTTP 400 (Pydantic validation)
```

**Assertion:**
- Status code: 400
- Error mentions "travel_style"
- Lists valid options

---

#### 4.3 Out of Range Days
```bash
# Too few days
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 0,
    "travel_style": "standard"
  }'

# Expected: HTTP 422 or 400 (validation error)
```

**Assertion:**
- Status code indicates validation error
- Message about day range constraints

```bash
# Too many days
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 100,
    "travel_style": "standard"
  }'

# Expected: HTTP 422 or 400
```

**Assertion:**
- Status code indicates validation error

---

#### 4.4 Missing Required Fields
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur"
  }'

# Expected: HTTP 422 (missing required fields)
```

**Assertion:**
- Status code: 422
- Error mentions missing "days" and "travel_style"

---

#### 4.5 Malformed JSON
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{ invalid json }'

# Expected: HTTP 422
```

**Assertion:**
- Status code: 422
- Error message about JSON parsing

---

### Test Category 5: Response Structure Validation

#### 5.1 Response Format Verification
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "standard"
  }' | jq 'keys'

# Expected output
[
  "status",
  "destination",
  "days",
  "travel_style",
  "itinerary",
  "summary",
  "packing_tips",
  "important_notes"
]
```

**Validation:** All expected top-level keys present

---

#### 5.2 Day Plan Structure
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 2,
    "travel_style": "standard"
  }' | jq '.itinerary[0] | keys'

# Expected
[
  "day",
  "title",
  "morning",
  "afternoon",
  "evening",
  "meals",
  "accommodation",
  "transportation",
  "total_cost_estimate"
]
```

**Validation:**
- All day-plan fields present
- Day matches index (day 1, day 2, etc.)

---

#### 5.3 Activity Structure
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 2,
    "travel_style": "standard"
  }' | jq '.itinerary[0].morning | keys'

# Expected
[
  "title",
  "duration",
  "description",
  "category",
  "cost",
  "location"
]
```

**Validation:**
- All activity fields present
- Cost in rupees (₹)
- Duration in readable format
- Category makes sense

---

### Test Category 6: Performance Testing

#### 6.1 Response Time Benchmark
```bash
# Small request (3 days)
time curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 3,
    "travel_style": "standard"
  }' > /dev/null

# Expected: 2-4 seconds
```

**Baseline Performance:**
- 3 days: ~2-3 seconds
- 5 days: ~3-4 seconds
- 7 days: ~4-5 seconds

#### 6.2 Concurrent Requests
```bash
# Generate 3 requests in parallel
for i in {1..3}; do
  curl -X POST http://localhost:8000/api/v1/itinerary/generate \
    -H "Content-Type: application/json" \
    -d '{
      "destination": "Jaipur",
      "days": 3,
      "travel_style": "standard"
    }' &
done
wait

# Expected: All succeed without errors
```

**Assertion:**
- All requests complete successfully
- No 429 (rate limit) errors
- No 500 (internal error) errors

---

### Test Category 7: Integration Testing

#### 7.1 Supabase Data Verification
```bash
# Get example itinerary and check if real data is used
curl -X GET http://localhost:8000/api/v1/itinerary/example | \
  jq '.itinerary[0] | .accommodation, .transportation'

# Expected: Real location names from Supabase
# e.g., "Hotel Jai Niwas", "Auto-rickshaw"
```

**Validation:**
- Accommodation matches Supabase hotels table
- Restaurants from database
- Attractions from database

#### 7.2 Groq API Integration
```bash
# Make a custom request with specific interests
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Jaipur",
    "days": 2,
    "travel_style": "standard",
    "interests": ["architecture", "photography"]
  }' | jq '.itinerary[0] | .morning.description'

# Expected: Description mentions architecture/photography terms
```

**Validation:**
- Groq API is responding
- Generated text is contextual
- Interests are reflected in activities

---

## 🐛 Debugging Guide

### Enable Debug Logging
```python
# In itinerary_generator.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check Service Status
```bash
curl http://localhost:8000/api/v1/itinerary/health | jq '.'
```

### Verify Supabase Connection
```bash
# Check if destinations table has data
curl http://localhost:8000/api/v1/destinations/ | jq 'length'
# Expected: > 0
```

### Check Groq API Key
```bash
# Look for errors in backend logs
# Should show: "Calling Groq API..." in INFO logs
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| 400 Bad Request | Invalid destination | Check ITINERARY_QUICK_REFERENCE.md for valid destinations |
| 500 Internal Error | Groq API issue | Verify GROQ_API_KEY is set and valid |
| 500 Internal Error | Supabase issue | Verify SUPABASE_URL and SUPABASE_KEY are set |
| No activities generated | Token limit reached | Reduce days or use less detailed interests |
| Empty response | JSON parsing failed | Check Groq response format in logs |

---

## ✅ Test Checklist

Use this checklist to verify the system is working:

```
Basic Functionality:
☐ Health endpoint returns 200
☐ Travel styles endpoint returns 6 styles
☐ Example endpoint returns valid itinerary
☐ Can generate 3-day itinerary for Jaipur

Travel Style Tests:
☐ Budget itinerary shows cost: ₹2000-4000/day
☐ Standard itinerary shows cost: ₹5000-10000/day
☐ Luxury itinerary shows cost: ₹15000-30000+/day
☐ Adventure itinerary includes outdoor activities
☐ Romance itinerary includes couple experiences
☐ Family itinerary includes kid-activities

Error Handling:
☐ Invalid destination returns 400
☐ Invalid style returns 400
☐ Missing fields returns 400/422
☐ Out of range days returns 400/422

Response Structure:
☐ Response has all top-level keys
☐ All days have proper structure
☐ All activities have all fields
☐ Costs are in rupees (₹)
☐ Responses are valid JSON

Performance:
☐ 3-day itinerary < 5 seconds
☐ 5-day itinerary < 7 seconds
☐ Multiple concurrent requests work
☐ No rate limit errors

Integration:
☐ Data matches Supabase destinations
☐ Hotels/restaurants from database
☐ Attractions from database
☐ Groq generates contextual text
```

---

## 📊 Dashboard/Monitoring

### View All Active Requests (if using monitoring)
```bash
# After making several requests, check request count
curl http://localhost:8000/api/v1/itinerary/health
```

### Performance Metrics
```bash
# Generate multiple itineraries and check average response time
for i in {1..5}; do
  echo "Request $i:"
  time curl -X POST http://localhost:8000/api/v1/itinerary/generate \
    -H "Content-Type: application/json" \
    -d '{"destination":"Goa","days":3}' \
    -o /dev/null -s
done
```

---

## 🚀 Next Steps After Testing

1. **All tests pass?** → Ready for frontend integration
2. **Some tests fail?** → Check troubleshooting section
3. **Performance is slow?** → Consider async optimization
4. **Want more features?** → See ITINERARY_GENERATOR_GUIDE.md

---

## 📝 Test Report Template

```markdown
# Test Report - Date: [TODAY]

## Summary
- Tests Passed: [X]
- Tests Failed: [0]
- Coverage: [%]

## Health Check
- Health endpoint: ✅ PASS
- Groq configured: ✅ YES
- Supabase configured: ✅ YES

## Generation Tests
- Budget style: ✅ PASS
- Standard style: ✅ PASS
- Luxury style: ✅ PASS
- Adventure style: ✅ PASS
- Romance style: ✅ PASS
- Family style: ✅ PASS

## Error Handling
- Invalid destination: ✅ PASS
- Invalid style: ✅ PASS
- Missing fields: ✅ PASS

## Performance
- 3 days: 2.5s
- 5 days: 3.8s
- Concurrent (3x): ✅ PASS

## Issues Found
- None

## Recommendations
- Ready for production
```

---

**Happy Testing! 🎉**

For more information, see:
- [ITINERARY_GENERATOR_GUIDE.md](ITINERARY_GENERATOR_GUIDE.md) - Complete feature documentation
- [ITINERARY_QUICK_REFERENCE.md](ITINERARY_QUICK_REFERENCE.md) - API reference
- [test_itinerary_api.sh](test_itinerary_api.sh) - Automated test script
