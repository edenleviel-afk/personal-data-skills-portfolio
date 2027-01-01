-- Portfolio data model (SQLite). Rows are loaded from data/*.csv.

CREATE TABLE roles (
    role_id    TEXT PRIMARY KEY,
    org_he     TEXT NOT NULL,
    org_en     TEXT NOT NULL,
    title_he   TEXT NOT NULL,
    title_en   TEXT NOT NULL,
    start_year INTEGER NOT NULL,
    end_year   INTEGER,                       -- NULL = current role
    lesson_he  TEXT NOT NULL,
    lesson_en  TEXT NOT NULL,
    CHECK (end_year IS NULL OR end_year >= start_year)
);

CREATE TABLE achievements (
    achievement_id TEXT PRIMARY KEY,
    role_id        TEXT NOT NULL REFERENCES roles,
    text_he        TEXT NOT NULL,
    text_en        TEXT NOT NULL,
    outcome        INTEGER NOT NULL CHECK (outcome IN (0, 1))  -- 1 = led to a measured result or a decision
);

CREATE TABLE projects (
    project_id      TEXT PRIMARY KEY,
    kind            TEXT NOT NULL CHECK (kind IN ('work', 'personal', 'course')),
    achievement_id  TEXT REFERENCES achievements,  -- work projects: the achievement they expand on
    year            INTEGER,                      -- NULL = work project, year not stated
    name_he         TEXT NOT NULL,
    name_en         TEXT NOT NULL,
    problem_he      TEXT NOT NULL,
    problem_en      TEXT NOT NULL,
    approach_he     TEXT NOT NULL,
    approach_en     TEXT NOT NULL,
    result_he       TEXT NOT NULL,
    result_en       TEXT NOT NULL,
    status_he       TEXT NOT NULL,
    status_en       TEXT NOT NULL,
    tools           TEXT NOT NULL,
    -- Work projects are 0: they already count once, through their achievement.
    rating_evidence INTEGER NOT NULL CHECK (rating_evidence IN (0, 1)),
    CHECK ((kind = 'work') = (achievement_id IS NOT NULL)),
    CHECK (kind <> 'work' OR rating_evidence = 0),
    CHECK (kind = 'work' OR year IS NOT NULL)
);

CREATE TABLE project_details (
    project_id TEXT NOT NULL REFERENCES projects,
    kind       TEXT NOT NULL CHECK (kind IN ('step', 'check', 'open')),
    position   INTEGER NOT NULL,
    text_he    TEXT NOT NULL,
    text_en    TEXT NOT NULL,
    PRIMARY KEY (project_id, kind, position)
);

CREATE TABLE education (
    education_id TEXT PRIMARY KEY,
    kind         TEXT NOT NULL CHECK (kind IN ('degree', 'course', 'license')),
    name_he      TEXT NOT NULL,
    name_en      TEXT NOT NULL,
    years        TEXT,
    status       TEXT NOT NULL CHECK (status IN ('completed', 'in_progress')),
    expected_end TEXT,                        -- only while in progress
    CHECK ((status = 'in_progress') = (expected_end IS NOT NULL))
);

-- A skill is either rated directly, or a group whose level comes from its micro-skills.
CREATE TABLE skills (
    skill_id  TEXT PRIMARY KEY,
    parent_id TEXT REFERENCES skills,
    name_he   TEXT NOT NULL,
    name_en   TEXT NOT NULL,
    category  TEXT NOT NULL CHECK (category IN ('data', 'automation', 'ai', 'business', 'domain')),
    -- How the CV describes the skill. 'learning' = known from projects only. Empty = group.
    declared  TEXT CHECK (declared IN ('advanced', 'listed', 'basic', 'learning', 'exposure'))
);

-- Each row ties a skill to exactly one source.
CREATE TABLE evidence (
    skill_id       TEXT NOT NULL REFERENCES skills,
    achievement_id TEXT REFERENCES achievements,
    project_id     TEXT REFERENCES projects,
    education_id   TEXT REFERENCES education,
    depth          TEXT NOT NULL CHECK (depth IN ('core', 'support')),  -- core = the skill was the heart of the work
    CHECK ((achievement_id IS NOT NULL) + (project_id IS NOT NULL) + (education_id IS NOT NULL) = 1)
);

CREATE TABLE target_roles (
    target_id TEXT PRIMARY KEY,
    name_he   TEXT NOT NULL,
    name_en   TEXT NOT NULL
);

CREATE TABLE target_requirements (
    target_id      TEXT NOT NULL REFERENCES target_roles,
    skill_id       TEXT NOT NULL REFERENCES skills,
    required_level INTEGER NOT NULL CHECK (required_level BETWEEN 1 AND 10),
    weight         INTEGER NOT NULL CHECK (weight BETWEEN 1 AND 3),
    PRIMARY KEY (target_id, skill_id)
);
