-- ============================================================================
-- Supabase Authentication & User Profile Tables
-- Run this in your Supabase SQL Editor to add authentication tables
-- ============================================================================

-- Create user_profiles table
-- This stores additional user information beyond the auth.users table
CREATE TABLE IF NOT EXISTS public.user_profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  email TEXT NOT NULL UNIQUE,
  full_name TEXT,
  display_name TEXT,
  avatar_url TEXT,
  bio TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  
  -- Indexes for better query performance
  CONSTRAINT email_not_empty CHECK (email != '')
);

-- Enable RLS on user_profiles
ALTER TABLE public.user_profiles ENABLE ROW LEVEL SECURITY;

-- Create RLS policies for user_profiles
-- Users can view their own profile
CREATE POLICY "Users can view own profile" ON public.user_profiles
  FOR SELECT USING (auth.uid() = id);

-- Users can update their own profile
CREATE POLICY "Users can update own profile" ON public.user_profiles
  FOR UPDATE USING (auth.uid() = id);

-- Create saved_itineraries table
-- This stores user's saved travel itineraries
CREATE TABLE IF NOT EXISTS public.saved_itineraries (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  destination TEXT NOT NULL,
  days INTEGER NOT NULL CHECK (days > 0 AND days <= 30),
  travel_style TEXT NOT NULL,
  title TEXT,
  description TEXT,
  itinerary_data JSONB NOT NULL, -- Store the full itinerary as JSON
  notes TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  is_favorite BOOLEAN DEFAULT FALSE,
  
  -- Indexes for better query performance
  CONSTRAINT destination_not_empty CHECK (destination != ''),
  CONSTRAINT travel_style_valid CHECK (travel_style IN ('budget', 'standard', 'luxury', 'adventure', 'romance', 'family'))
);

-- Create index on user_id and created_at for efficient querying
CREATE INDEX idx_saved_itineraries_user_id ON public.saved_itineraries(user_id);
CREATE INDEX idx_saved_itineraries_created_at ON public.saved_itineraries(user_id, created_at DESC);
CREATE INDEX idx_saved_itineraries_favorite ON public.saved_itineraries(user_id, is_favorite);

-- Enable RLS on saved_itineraries
ALTER TABLE public.saved_itineraries ENABLE ROW LEVEL SECURITY;

-- Create RLS policies for saved_itineraries
-- Users can view their own itineraries
CREATE POLICY "Users can view own itineraries" ON public.saved_itineraries
  FOR SELECT USING (auth.uid() = user_id);

-- Users can insert their own itineraries
CREATE POLICY "Users can insert own itineraries" ON public.saved_itineraries
  FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Users can update their own itineraries
CREATE POLICY "Users can update own itineraries" ON public.saved_itineraries
  FOR UPDATE USING (auth.uid() = user_id);

-- Users can delete their own itineraries
CREATE POLICY "Users can delete own itineraries" ON public.saved_itineraries
  FOR DELETE USING (auth.uid() = user_id);

-- Create user_preferences table (optional, for future enhancements)
CREATE TABLE IF NOT EXISTS public.user_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL UNIQUE REFERENCES auth.users(id) ON DELETE CASCADE,
  preferred_travel_style TEXT DEFAULT 'standard',
  favorite_destinations TEXT[], -- Array of destination names
  budget_range TEXT DEFAULT 'medium',
  notifications_enabled BOOLEAN DEFAULT TRUE,
  theme TEXT DEFAULT 'light',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Enable RLS on user_preferences
ALTER TABLE public.user_preferences ENABLE ROW LEVEL SECURITY;

-- Create RLS policies for user_preferences
CREATE POLICY "Users can view own preferences" ON public.user_preferences
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can update own preferences" ON public.user_preferences
  FOR UPDATE USING (auth.uid() = user_id);

-- Create a trigger to automatically create user_profiles when a user signs up
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.user_profiles (id, email, full_name, display_name)
  VALUES (
    NEW.id,
    NEW.email,
    NEW.raw_user_meta_data->>'full_name',
    NEW.raw_user_meta_data->>'display_name'
  )
  ON CONFLICT (id) DO NOTHING;
  
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to create profile on signup
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Create a trigger to automatically create user_preferences when a profile is created
CREATE OR REPLACE FUNCTION public.handle_new_profile()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.user_preferences (user_id)
  VALUES (NEW.id)
  ON CONFLICT (user_id) DO NOTHING;
  
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to create preferences on profile creation
CREATE TRIGGER on_user_profile_created
  AFTER INSERT ON public.user_profiles
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_profile();

-- ============================================================================
-- Grant Permissions
-- ============================================================================

-- Grant appropriate permissions to authenticated users
GRANT SELECT ON public.user_profiles TO authenticated;
GRANT UPDATE ON public.user_profiles TO authenticated;
GRANT SELECT ON public.saved_itineraries TO authenticated;
GRANT INSERT ON public.saved_itineraries TO authenticated;
GRANT UPDATE ON public.saved_itineraries TO authenticated;
GRANT DELETE ON public.saved_itineraries TO authenticated;
GRANT SELECT ON public.user_preferences TO authenticated;
GRANT UPDATE ON public.user_preferences TO authenticated;

-- ============================================================================
-- Demo Data (Optional)
-- ============================================================================

-- Note: Demo users should be created through the Supabase Auth UI
-- or using Supabase SDK. This is just to show the structure if needed.
-- Uncomment below after creating test users in Supabase Auth

/*
-- Sample saved itinerary for testing
INSERT INTO public.saved_itineraries (
  user_id,
  destination,
  days,
  travel_style,
  title,
  description,
  itinerary_data,
  notes
)
VALUES (
  'user-uuid-here', -- Replace with actual user UUID
  'Jaipur',
  3,
  'standard',
  'My Jaipur Adventure',
  'A wonderful 3-day exploration of Jaipur',
  '{"day": 1, "title": "Arrival", ...}'::jsonb, -- Replace with actual itinerary JSON
  'Had an amazing time!'
);
*/

-- ============================================================================
-- Verification Queries
-- ============================================================================

-- Run these queries to verify everything was created correctly:
-- SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';
-- SELECT * FROM public.user_profiles;
-- SELECT * FROM public.saved_itineraries;
-- SELECT * FROM public.user_preferences;
