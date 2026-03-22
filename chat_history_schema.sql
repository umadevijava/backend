-- ============================================================
-- Chat History Table for Supabase
-- Add this to your supabase_schema.sql or run separately
-- ============================================================

CREATE TABLE IF NOT EXISTS chat_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR(255) NOT NULL,
  message TEXT NOT NULL,
  response TEXT NOT NULL,
  destination_id UUID REFERENCES destinations(id) ON DELETE SET NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_chat_history_user_id ON chat_history(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_destination_id ON chat_history(destination_id);
CREATE INDEX IF NOT EXISTS idx_chat_history_created_at ON chat_history(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_chat_history_user_destination ON chat_history(user_id, destination_id);

-- Add Row Level Security (RLS) for security
ALTER TABLE chat_history ENABLE ROW LEVEL SECURITY;

-- Create a policy to allow users to view their own chat history
-- (Optional) - Comment out if you don't want RLS
-- CREATE POLICY "Users can view their own chat history"
--   ON chat_history FOR SELECT
--   USING (user_id = current_user_id());

-- Verification query
-- SELECT COUNT(*) as total_messages FROM chat_history;
