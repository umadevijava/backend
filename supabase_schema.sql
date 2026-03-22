-- ============================================================
-- Tourism Guide Chatbot - Supabase Database Schema
-- ============================================================

-- Create destinations table
CREATE TABLE IF NOT EXISTS destinations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  state VARCHAR(100) NOT NULL,
  description TEXT,
  image_url TEXT,
  best_season VARCHAR(100),
  entry_fee NUMERIC(10, 2),
  rating NUMERIC(3, 2) DEFAULT 0 CHECK (rating >= 0 AND rating <= 5),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create hotels table
CREATE TABLE IF NOT EXISTS hotels (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  destination_id UUID NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  price_range VARCHAR(50), -- Budget, Mid-range, Luxury
  rating NUMERIC(3, 2) DEFAULT 0 CHECK (rating >= 0 AND rating <= 5),
  amenities TEXT[], -- Array of amenities like WiFi, Pool, etc.
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create restaurants table
CREATE TABLE IF NOT EXISTS restaurants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  destination_id UUID NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  cuisine_type VARCHAR(100),
  price_range VARCHAR(50), -- Budget, Mid-range, Expensive
  rating NUMERIC(3, 2) DEFAULT 0 CHECK (rating >= 0 AND rating <= 5),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create attractions table
CREATE TABLE IF NOT EXISTS attractions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  destination_id UUID NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  type VARCHAR(100), -- Historical, Natural, Adventure, Cultural, etc.
  timings VARCHAR(255),
  entry_fee NUMERIC(10, 2),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_destinations_state ON destinations(state);
CREATE INDEX IF NOT EXISTS idx_destinations_rating ON destinations(rating);
CREATE INDEX IF NOT EXISTS idx_hotels_destination ON hotels(destination_id);
CREATE INDEX IF NOT EXISTS idx_hotels_rating ON hotels(rating);
CREATE INDEX IF NOT EXISTS idx_restaurants_destination ON restaurants(destination_id);
CREATE INDEX IF NOT EXISTS idx_attractions_destination ON attractions(destination_id);

-- ============================================================
-- Sample Data - 10 Major Indian Tourism Destinations
-- ============================================================

-- Insert destinations
INSERT INTO destinations (name, state, description, image_url, best_season, entry_fee, rating)
VALUES
  (
    'Taj Mahal',
    'Uttar Pradesh',
    'The Taj Mahal is an ivory-white marble mausoleum on the right bank of the Yamuna river in Agra. Built in the 17th century by Mughal Emperor Shah Jahan, it is considered the greatest architectural achievement in the history of Indo-Islamic architecture.',
    'https://images.unsplash.com/photo-1564507592333-c60657eea523?w=800',
    'October to March',
    250.00,
    4.8
  ),
  (
    'Jaipur City Palace & Old City',
    'Rajasthan',
    'Jaipur, known as the Pink City, is the capital of Rajasthan. Famous for its stunning architecture, vibrant bazaars, and the iconic City Palace which is a blend of Rajasthani and Mughal architecture.',
    'https://images.unsplash.com/photo-1599661046289-e31897846313?w=800',
    'October to March',
    300.00,
    4.6
  ),
  (
    'Hawa Mahal',
    'Rajasthan',
    'Hawa Mahal (Palace of Winds) is a five-story pink sandstone structure in Jaipur. Built in 1799, it is one of the most iconic monuments of Jaipur and has a unique honeycomb structure with 953 small windows.',
    'https://images.unsplash.com/photo-1599661046289-e31897846313?w=800',
    'October to March',
    50.00,
    4.5
  ),
  (
    'Goa Beaches',
    'Goa',
    'Goa is a coastal state known for its pristine beaches, water sports, and vibrant nightlife. Popular beaches include Anjuna, Baga, Palolem, and Calangute offering a perfect blend of relaxation and adventure.',
    'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800',
    'November to February',
    0.00,
    4.4
  ),
  (
    'Varanasi Ganges Ghats',
    'Uttar Pradesh',
    'Varanasi is one of the oldest inhabited cities in the world and one of the holiest cities in Hinduism. The mesmerizing Ganges Ghats at sunrise attract spiritual seekers from around the globe.',
    'https://images.unsplash.com/photo-1595607200410-a1fb506f6f0c?w=800',
    'October to March',
    100.00,
    4.7
  ),
  (
    'Darjeeling Tea Gardens',
    'West Bengal',
    'Darjeeling is famous for its spectacular hill station views and world-renowned black tea plantations. The toy train ride along the scenic hills is an unforgettable experience for visitors.',
    'https://images.unsplash.com/photo-1548870945-c47519cf3fb0?w=800',
    'March to May, September to November',
    200.00,
    4.5
  ),
  (
    'Jaipur Nahargarh Fort',
    'Rajasthan',
    'Nahargarh Fort is a fort overlooking Jaipur city, offering panoramic views of the Pink City. The fort was originally named Sudarshangarh and was later renamed Nahargarh, meaning "abode of tigers".',
    'https://images.unsplash.com/photo-1599661046289-e31897846313?w=800',
    'October to March',
    150.00,
    4.3
  ),
  (
    'Ooty Nilgiri Hills',
    'Tamil Nadu',
    'Ooty (Udhagamandalam) is a picturesque hill station in the Nilgiri Mountains. Known for its botanical gardens, toy trains, and scenic trekking trails, it is a perfect destination for nature lovers.',
    'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800',
    'June to September',
    180.00,
    4.4
  ),
  (
    'Mumbai Gateway of India',
    'Maharashtra',
    'Gateway of India is an iconic arch monument built in the early 20th century. It stands at the Apollo Bunder waterfront in south Mumbai and serves as the primary entry point to the city.',
    'https://images.unsplash.com/photo-1599661046289-e31897846313?w=800',
    'October to February',
    0.00,
    4.5
  ),
  (
    'Kerala Backwaters',
    'Kerala',
    'Kerala Backwaters are a system of lagoons and lakes lined with palm trees and coconut groves. Houseboats cruises through these serene waterways offer a unique and peaceful experience of Gods Own Country.',
    'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800',
    'September to March',
    500.00,
    4.7
  );

-- ============================================================
-- Insert Hotels for each destination
-- ============================================================

-- Taj Mahal Hotels
INSERT INTO hotels (destination_id, name, price_range, rating, amenities)
SELECT id, 'The Oberoi Amarvilas, Agra', 'Luxury', 4.8, ARRAY['WiFi', 'Swimming Pool', 'Spa', 'Multiple Restaurants', 'Room Service'] FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'Amar Vilas Hotel', 'Luxury', 4.7, ARRAY['WiFi', 'Pool', 'Spa', 'Restaurant', 'Taj View'] FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'Budget Hotel Agra', 'Budget', 3.5, ARRAY['WiFi', 'Basic Amenities', 'Restaurant'] FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
-- Jaipur City Palace Hotels
SELECT id, 'The Rambagh Palace', 'Luxury', 4.8, ARRAY['WiFi', 'Pool', 'Spa', 'Fine Dining', 'Heritage Property'] FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'Samode Palace', 'Luxury', 4.7, ARRAY['WiFi', 'Pool', 'Heritage Rooms', 'Restaurant'] FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'Hotel Pearl', 'Mid-range', 3.8, ARRAY['WiFi', 'Restaurant', 'Parking'] FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
-- Hawa Mahal Hotels
SELECT id, 'City Comfort Hotel', 'Budget', 3.6, ARRAY['WiFi', 'AC Rooms', 'Restaurant'] FROM destinations WHERE name = 'Hawa Mahal'
UNION ALL
-- Goa Hotels
SELECT id, 'Taj Fort Aguada Resort', 'Luxury', 4.9, ARRAY['Beach Access', 'Multiple Pools', 'Water Sports', 'Spa'] FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
SELECT id, 'Baga Beach Resort', 'Mid-range', 4.0, ARRAY['Beach Access', 'Pool', 'Restaurant', 'Water Sports'] FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
-- Varanasi Hotels
SELECT id, 'Radisson Hotel Varanasi', 'Luxury', 4.6, ARRAY['WiFi', 'Pool', 'River View', 'Multiple Restaurants'] FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
SELECT id, 'Hotel Ganga Futon', 'Budget', 3.4, ARRAY['WiFi', 'Ghat View', 'Restaurant'] FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
-- Darjeeling Hotels
SELECT id, 'Mahakal Resort', 'Mid-range', 4.2, ARRAY['WiFi', 'Mountain View', 'Restaurant', 'Tea Garden'] FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
SELECT id, 'Budget Stay Darjeeling', 'Budget', 3.5, ARRAY['WiFi', 'Basic Rooms', 'Restaurant'] FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
-- Nahargarh Fort Hotels
SELECT id, 'Nahargarh Biological Park Resort', 'Mid-range', 4.0, ARRAY['WiFi', 'Nature View', 'Restaurant'] FROM destinations WHERE name = 'Jaipur Nahargarh Fort'
UNION ALL
-- Ooty Hotels
SELECT id, 'Savoy Hotel Ooty', 'Luxury', 4.7, ARRAY['WiFi', 'Pool', 'Garden View', 'Restaurant'] FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
SELECT id, 'Mountain View Inn', 'Budget', 3.6, ARRAY['WiFi', 'View Rooms', 'Restaurant'] FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
-- Mumbai Hotels
SELECT id, 'Taj Hotel Mumbai', 'Luxury', 4.8, ARRAY['WiFi', 'Multiple Pools', 'Spa', 'Fine Dining'] FROM destinations WHERE name = 'Mumbai Gateway of India'
UNION ALL
SELECT id, 'Budget Stay Mumbai', 'Budget', 3.5, ARRAY['WiFi', 'Basic Rooms', 'Restaurant'] FROM destinations WHERE name = 'Mumbai Gateway of India'
UNION ALL
-- Kerala Backwaters Hotels
SELECT id, 'Vivanta by Taj Kumarakom', 'Luxury', 4.9, ARRAY['Backwater Access', 'Pool', 'Spa', 'Houseboat'] FROM destinations WHERE name = 'Kerala Backwaters'
UNION ALL
SELECT id, 'Houseboat Cruises Resort', 'Mid-range', 4.3, ARRAY['Backwater View', 'Houseboat Packages'] FROM destinations WHERE name = 'Kerala Backwaters';

-- ============================================================
-- Insert Restaurants for each destination
-- ============================================================

INSERT INTO restaurants (destination_id, name, cuisine_type, price_range, rating)
SELECT id, 'Taj Restaurant', 'Mughlai', 'Mid-range', 4.5 FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'Petha House', 'Indian Sweets', 'Budget', 4.3 FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'Chokhi Dhani', 'Rajasthani', 'Mid-range', 4.6 FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'Niros', 'Indian', 'Mid-range', 4.4 FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'LMB Sweet Shop', 'Indian Vegetarian', 'Budget', 4.2 FROM destinations WHERE name = 'Hawa Mahal'
UNION ALL
SELECT id, 'Fisherman Wharf', 'Seafood', 'Mid-range', 4.5 FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
SELECT id, 'Thalassa', 'Greek', 'Expensive', 4.6 FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
SELECT id, 'Shree Cafe', 'Indian', 'Budget', 4.1 FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
SELECT id, 'Agarwal Dining', 'North Indian', 'Budget', 3.9 FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
SELECT id, 'Glenary''s Bakery', 'Continental', 'Budget', 4.4 FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
SELECT id, 'Keventer''s', 'Indian Snacks', 'Budget', 4.2 FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
SELECT id, 'Fort View Restaurant', 'Indian', 'Mid-range', 4.3 FROM destinations WHERE name = 'Jaipur Nahargarh Fort'
UNION ALL
SELECT id, 'Nahargarh Cafe', 'Cafe', 'Budget', 4.0 FROM destinations WHERE name = 'Jaipur Nahargarh Fort'
UNION ALL
SELECT id, 'Emerald Restaurant', 'Nilgiri Cuisine', 'Mid-range', 4.2 FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
SELECT id, 'Syama Cafe', 'Indian', 'Budget', 3.8 FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
SELECT id, 'Mahesh Lunch Home', 'Seafood', 'Expensive', 4.7 FROM destinations WHERE name = 'Mumbai Gateway of India'
UNION ALL
SELECT id, 'Leopold Cafe', 'Multi-Cuisine', 'Mid-range', 4.3 FROM destinations WHERE name = 'Mumbai Gateway of India'
UNION ALL
SELECT id, 'Nila Restaurant', 'Kerala', 'Mid-range', 4.5 FROM destinations WHERE name = 'Kerala Backwaters'
UNION ALL
SELECT id, 'Aqua Cafe', 'Continental', 'Budget', 4.0 FROM destinations WHERE name = 'Kerala Backwaters';

-- ============================================================
-- Insert Attractions for each destination
-- ============================================================

INSERT INTO attractions (destination_id, name, type, timings, entry_fee)
SELECT id, 'Taj Mahal Main Building', 'Historical', '6:00 AM - 7:00 PM (Closed on Fridays)', 250.00 FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'Agra Fort', 'Historical', '6:00 AM - 7:00 PM', 350.00 FROM destinations WHERE name = 'Taj Mahal'
UNION ALL
SELECT id, 'City Palace', 'Historical', '9:30 AM - 5:30 PM', 300.00 FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'Jantar Mantar', 'Historical', '9:00 AM - 7:00 PM', 200.00 FROM destinations WHERE name = 'Jaipur City Palace & Old City'
UNION ALL
SELECT id, 'Hawa Mahal (Palace of Winds)', 'Historical', '9:00 AM - 5:00 PM', 50.00 FROM destinations WHERE name = 'Hawa Mahal'
UNION ALL
SELECT id, 'Anjuna Beach', 'Natural', 'Open all hours', 0.00 FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
SELECT id, 'Baga Beach Water Sports', 'Adventure', '8:00 AM - 6:00 PM', 500.00 FROM destinations WHERE name = 'Goa Beaches'
UNION ALL
SELECT id, 'Kashi Vishwanath Temple', 'Religious', '3:30 AM - 11:00 PM', 0.00 FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
SELECT id, 'Ganges Aarti', 'Religious', '6:30 PM - 7:30 PM', 100.00 FROM destinations WHERE name = 'Varanasi Ganges Ghats'
UNION ALL
SELECT id, 'Tea Garden Tours', 'Cultural', '9:00 AM - 4:00 PM', 300.00 FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
SELECT id, 'Toy Train Ride', 'Adventure', '8:00 AM - 4:30 PM', 250.00 FROM destinations WHERE name = 'Darjeeling Tea Gardens'
UNION ALL
SELECT id, 'Nahargarh Fort Main Structure', 'Historical', '10:00 AM - 5:00 PM', 150.00 FROM destinations WHERE name = 'Jaipur Nahargarh Fort'
UNION ALL
SELECT id, 'Ooty Botanical Garden', 'Natural', '8:00 AM - 6:30 PM', 180.00 FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
SELECT id, 'Mountain Railway (Cog Train)', 'Adventure', '8:30 AM - 3:30 PM', 200.00 FROM destinations WHERE name = 'Ooty Nilgiri Hills'
UNION ALL
SELECT id, 'Gateway of India Monument', 'Historical', 'Open 24 hours', 0.00 FROM destinations WHERE name = 'Mumbai Gateway of India'
UNION ALL
SELECT id, 'Houseboat Cruise', 'Adventure', '8:00 AM - 5:00 PM', 500.00 FROM destinations WHERE name = 'Kerala Backwaters'
UNION ALL
SELECT id, 'Alleppey Beach', 'Natural', 'Open all hours', 0.00 FROM destinations WHERE name = 'Kerala Backwaters';

-- ============================================================
-- Verification Queries
-- ============================================================
-- Uncomment these to verify data insertion

-- SELECT COUNT(*) as total_destinations FROM destinations;
-- SELECT COUNT(*) as total_hotels FROM hotels;
-- SELECT COUNT(*) as total_restaurants FROM restaurants;
-- SELECT COUNT(*) as total_attractions FROM attractions;
-- 
-- SELECT d.name, COUNT(h.id) as hotel_count, COUNT(r.id) as restaurant_count, COUNT(a.id) as attraction_count
-- FROM destinations d
-- LEFT JOIN hotels h ON d.id = h.destination_id
-- LEFT JOIN restaurants r ON d.id = r.destination_id
-- LEFT JOIN attractions a ON d.id = a.destination_id
-- GROUP BY d.id, d.name;
