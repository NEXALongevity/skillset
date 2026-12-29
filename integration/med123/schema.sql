-- Standalone test projection. No production schema, imports, Provider IDs or records.
PRAGMA foreign_keys = ON;
CREATE TABLE listing (
    campus INTEGER PRIMARY KEY,
    revision INTEGER NOT NULL CHECK (revision > 0),
    state TEXT NOT NULL CHECK (state IN ('draft','published','withdrawn')),
    cleared INTEGER NOT NULL DEFAULT 0 CHECK (cleared IN (0,1)),
    name_zh TEXT NOT NULL, name_en TEXT, city TEXT NOT NULL, city_en TEXT,
    directions TEXT NOT NULL CHECK (json_type(directions) = 'array'),
    strengths TEXT NOT NULL CHECK (json_type(strengths) = 'array'),
    source_url TEXT NOT NULL, verified_on TEXT NOT NULL, valid_until TEXT NOT NULL,
    confidence TEXT NOT NULL CHECK (confidence IN ('low','medium','high'))
);
-- A key digest alone does not grant access. Limits apply to all processes sharing this DB.
CREATE TABLE consumer (
    subject TEXT PRIMARY KEY NOT NULL, enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
    per_minute INTEGER NOT NULL CHECK (per_minute > 0),
    per_month INTEGER NOT NULL CHECK (per_month > 0),
    distinct_per_month INTEGER NOT NULL CHECK (distinct_per_month > 0)
);
CREATE TABLE usage (
    subject TEXT NOT NULL, window TEXT NOT NULL, calls INTEGER NOT NULL,
    PRIMARY KEY (subject, window)
);
CREATE TABLE disclosure (
    subject TEXT NOT NULL, month TEXT NOT NULL, campus INTEGER NOT NULL,
    PRIMARY KEY (subject, month, campus)
);
CREATE TABLE selection (
    handle TEXT PRIMARY KEY NOT NULL, subject TEXT NOT NULL, campus INTEGER NOT NULL,
    revision INTEGER NOT NULL, expires INTEGER NOT NULL, UNIQUE (subject, campus),
    FOREIGN KEY (campus) REFERENCES listing(campus) ON DELETE CASCADE
);
CREATE TRIGGER expire_selection AFTER UPDATE ON listing BEGIN
    DELETE FROM selection WHERE campus=OLD.campus;
END;
CREATE INDEX expired ON selection(expires);
