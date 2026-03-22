# Itinerary Generator - Quick Reference

## Quick Start (5 minutes)

### 1. Generate Your First Itinerary

```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Goa",
    "days": 4,
    "travel_style": "adventure"
  }'
```

**Response includes:**
- ✅ Day-by-day activities (morning, afternoon, evening)
- ✅ Meal recommendations
- ✅ Hotel suggestions
- ✅ Transportation tips
- ✅ Cost estimates
- ✅ Packing list
- ✅ Travel tips

### 2. Check Available Travel Styles

```bash
curl http://localhost:8000/api/v1/itinerary/styles
```

### 3. See Example Itinerary

```bash
curl http://localhost:8000/api/v1/itinerary/example
```

---

## API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/itinerary/generate` | POST | Generate itinerary |
| `/api/v1/itinerary/styles` | GET | List travel styles |
| `/api/v1/itinerary/example` | GET | Example response |
| `/api/v1/itinerary/health` | GET | Service status |

---

## Request Format

```json
{
  "destination": "Jaipur",
  "days": 3,
  "travel_style": "standard",
  "budget_per_day": "₹5000-10000",
  "interests": ["history", "culture", "food"],
  "group_type": "family"
}
```

| Field | Type | Required | Options |
|-------|------|----------|---------|
| destination | string | ✅ | Any city in DB |
| days | number | ✅ | 1-30 |
| travel_style | string | ❌ | budget, standard, luxury, adventure, romance, family |
| budget_per_day | string | ❌ | e.g., "₹5000-10000" |
| interests | array | ❌ | Any interests |
| group_type | string | ❌ | solo, couple, family, group |

---

## Travel Styles at a Glance

| Style | Daily Cost | Best For | Activities |
|-------|-----------|----------|-----------|
| 🔧 Budget | ₹2000-4000 | Backpackers | Local transport, street food, free attractions |
| ✨ Standard | ₹5000-10000 | Most travelers | Good hotels, restaurants, popular attractions |
| 👑 Luxury | ₹15000-30000+ | High-budget | 5-star hotels, fine dining, private tours |
| 🚴 Adventure | ₹5000-12000 | Adventure seekers | Trekking, sports, outdoor activities |
| 💎 Romance | ₹8000-15000 | Couples | Romantic hotels, couple spa, dinners |
| 👨‍👩‍👧‍👦 Family | ₹6000-12000 | Families with kids | Kid-friendly places, safe activities |

---

## Response Format (Simplified)

```json
{
  "status": "success",
  "destination": "Goa",
  "days": 4,
  "travel_style": "adventure",
  "summary": "Perfect beach adventure...",
  "total_estimated_cost": "₹12000-16000",
  "itinerary": [
    {
      "day": 1,
      "title": "Arrival & Beach Exploration",
      "morning": {
        "title": "Arrival at hotel",
        "duration": "2 hours",
        "description": "Check-in and freshen up"
      },
      "afternoon": {
        "title": "Arambol Beach",
        "duration": "3 hours",
        "cost_estimate": "Free"
      },
      "evening": {
        "title": "Sunset & Dinner",
        "duration": "2 hours",
        "cost_estimate": "₹500"
      },
      "meals": ["Breakfast at hotel", ...],
      "accommodation": "Beach resort",
      "total_cost_estimate": "₹2500-3500"
    },
    ...
  ],
  "packing_tips": ["Sunscreen", "Flip flops", ...],
  "important_notes": ["Book early", ...]
}
```

---

## Real-World Examples

### Example 1: Budget Backpacker Trip

```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Varanasi",
    "days": 3,
    "travel_style": "budget",
    "interests": ["spirituality", "culture", "history"]
  }'
```

**Result:**
- ₹2000-3000/day budget
- Local ghat hostels
- Street food recommendations
- Free ghats and spiritual sites
- Walking tours

### Example 2: Family Holiday

```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Bangalore",
    "days": 4,
    "travel_style": "family",
    "group_type": "family",
    "interests": ["technology", "nature", "amusement"]
  }'
```

**Result:**
- ₹6000-10000/day budget
- Family-friendly hotels
- Kid-friendly attractions
- Safe transport options
- Nap time considerations

### Example 3: Romantic Getaway

```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Kerala",
    "days": 5,
    "travel_style": "romance",
    "group_type": "couple"
  }'
```

**Result:**
- ₹8000-12000/day budget
- Romantic resort recommendations
- Couple spa activities
- Sunset dinner suggestions
- Private boat experiences

### Example 4: Adventure Seeker

```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Himachal Pradesh",
    "days": 6,
    "travel_style": "adventure",
    "interests": ["trekking", "rock climbing", "paragliding"]
  }'
```

**Result:**
- ₹5000-10000/day budget
- Adventure lodges
- Activity operators
- Safety gear included
- Group tour options

---

## Python Integration

```python
from app.schemas.itinerary import ItineraryRequest, TravelStyle
from app.services.itinerary_generator import get_itinerary_generator
import asyncio

async def main():
    generator = get_itinerary_generator()
    
    request = ItineraryRequest(
        destination="Goa",
        days=4,
        travel_style=TravelStyle.ADVENTURE
    )
    
    itinerary = await generator.generate_itinerary(request)
    
    print(f"Destination: {itinerary.destination}")
    print(f"Duration: {itinerary.days} days")
    print(f"Budget: {itinerary.total_estimated_cost}")
    
    for day in itinerary.itinerary:
        print(f"\nDay {day.day}: {day.title}")

asyncio.run(main())
```

---

## React Integration

```jsx
import { useState } from 'react';

function ItineraryGenerator() {
  const [destination, setDestination] = useState('');
  const [days, setDays] = useState(3);
  const [style, setStyle] = useState('standard');
  const [itinerary, setItinerary] = useState(null);
  const [loading, setLoading] = useState(false);

  const generateItinerary = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('/api/v1/itinerary/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          destination,
          days: parseInt(days),
          travel_style: style
        })
      });
      
      const data = await response.json();
      setItinerary(data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <input 
        placeholder="Destination" 
        value={destination}
        onChange={e => setDestination(e.target.value)}
      />
      <input 
        type="number" 
        value={days}
        onChange={e => setDays(e.target.value)}
      />
      <select 
        value={style}
        onChange={e => setStyle(e.target.value)}
      >
        <option>budget</option>
        <option>standard</option>
        <option>luxury</option>
        <option>adventure</option>
        <option>romance</option>
        <option>family</option>
      </select>
      
      <button onClick={generateItinerary} disabled={loading}>
        {loading ? 'Generating...' : 'Generate Itinerary'}
      </button>
      
      {itinerary && (
        <div>
          <h2>{itinerary.destination}</h2>
          <p>Budget: {itinerary.total_estimated_cost}</p>
          {itinerary.itinerary.map(day => (
            <div key={day.day}>
              <h3>Day {day.day}: {day.title}</h3>
              <p>Morning: {day.morning?.title}</p>
              <p>Afternoon: {day.afternoon?.title}</p>
              <p>Evening: {day.evening?.title}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

---

## Common Requests

### 3-Day Jaipur Trip
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -d '{"destination":"Jaipur","days":3}' \
  -H "Content-Type: application/json"
```

### 7-Day Luxury India Tour
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -d '{"destination":"Delhi","days":7,"travel_style":"luxury"}' \
  -H "Content-Type: application/json"
```

### Weekend Getaway
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -d '{"destination":"Goa","days":2,"travel_style":"standard"}' \
  -H "Content-Type: application/json"
```

### Adventure Month
```bash
curl -X POST http://localhost:8000/api/v1/itinerary/generate \
  -d '{"destination":"Himachal Pradesh","days":30,"travel_style":"adventure"}' \
  -H "Content-Type: application/json"
```

---

## Response Time Expectations

⏱️ **Typical: 2-4 seconds**
- Validation: ~50ms
- Database queries: ~200ms
- AI generation: ~2000-3000ms
- Parsing: ~100ms

**Faster:**
- Same destination: ~2.5s (faster DB lookup)
- Shorter itineraries: ~2s (less AI generation)

**Slower:**
- First request: ~4s (cold start)
- Groq API slow: ~5s (rare)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Destination not found" | Check spelling, use city name from database |
| Slow response (>5s) | Check internet, wait, or reduce days |
| Generic activities | Add interests parameter for personalization |
| No data for destination | Ensure destination exists in Supabase |
| API error | Check health: `/api/v1/itinerary/health` |

---

## Key Points

✅ **Automatically integrates real data** from Supabase
✅ **AI-powered with Groq LLaMA 3** for natural language
✅ **Costs estimated** based on travel style
✅ **Fully customizable** via parameters
✅ **JSON structured output** for easy integration
✅ **6 travel styles** to match any budget
✅ **1-30 days** of itinerary generation

---

## Next Steps

1. **Generate** your first itinerary
2. **Customize** the response based on your preferences
3. **Integrate** into your frontend
4. **Let users** create their own itineraries

**That's it! You now have an AI-powered itinerary generator! 🚀**

