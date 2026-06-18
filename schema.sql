-- Create the assessments table in Supabase
CREATE TABLE IF NOT EXISTS assessments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT now(),
    answers JSONB NOT NULL,
    score INT NOT NULL,
    risk_tier TEXT NOT NULL,
    q10_override BOOLEAN NOT NULL
);

-- Optional: Add an index on user_id for faster lookups
CREATE INDEX IF NOT EXISTS idx_assessments_user_id ON assessments(user_id);
