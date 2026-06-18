-- Internet Quota Tracker Database Schema v1
-- All dates stored as ISO-8601 TEXT (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)

-- Schema versioning
CREATE TABLE IF NOT EXISTS schema_version (
    version     INTEGER PRIMARY KEY,
    applied_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ISP Profiles (WE, Orange, Vodafone, Etisalat, custom)
CREATE TABLE IF NOT EXISTS isp_profiles (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    is_active   INTEGER NOT NULL DEFAULT 1,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Quota categories per profile
CREATE TABLE IF NOT EXISTS quota_types (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id      INTEGER NOT NULL REFERENCES isp_profiles(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    total_capacity  REAL NOT NULL,
    reset_day       INTEGER NOT NULL DEFAULT 1,
    warn_25         INTEGER NOT NULL DEFAULT 1,
    warn_50         INTEGER NOT NULL DEFAULT 1,
    warn_75         INTEGER NOT NULL DEFAULT 1,
    warn_90         INTEGER NOT NULL DEFAULT 1,
    warn_95         INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(profile_id, name)
);

-- One row per quota per day
CREATE TABLE IF NOT EXISTS daily_records (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    quota_type_id   INTEGER NOT NULL REFERENCES quota_types(id) ON DELETE CASCADE,
    record_date     TEXT NOT NULL,
    remaining       REAL NOT NULL,
    daily_usage     REAL,
    notes           TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(quota_type_id, record_date)
);

-- User-defined goals
CREATE TABLE IF NOT EXISTS goals (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    quota_type_id   INTEGER NOT NULL REFERENCES quota_types(id) ON DELETE CASCADE,
    description     TEXT NOT NULL,
    target_value    REAL NOT NULL,
    period          TEXT NOT NULL DEFAULT 'daily',
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- App settings (key-value store)
CREATE TABLE IF NOT EXISTS settings (
    key     TEXT PRIMARY KEY,
    value   TEXT NOT NULL
);

-- Backup log
CREATE TABLE IF NOT EXISTS backup_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path   TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_daily_records_date ON daily_records(record_date);
CREATE INDEX IF NOT EXISTS idx_daily_records_quota ON daily_records(quota_type_id);
CREATE INDEX IF NOT EXISTS idx_daily_records_composite ON daily_records(quota_type_id, record_date);
CREATE INDEX IF NOT EXISTS idx_quota_types_profile ON quota_types(profile_id);
CREATE INDEX IF NOT EXISTS idx_goals_quota ON goals(quota_type_id);
