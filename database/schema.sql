-- ============================================================
-- Database schema for the 3-tier "Names" app
-- Runs on the DATABASE EC2 instance (PostgreSQL).
-- ============================================================

-- A dedicated table to store the names submitted from the frontend.
CREATE TABLE IF NOT EXISTS names (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Helpful index for ordering the list by most-recent.
CREATE INDEX IF NOT EXISTS idx_names_created_at ON names (created_at DESC);
