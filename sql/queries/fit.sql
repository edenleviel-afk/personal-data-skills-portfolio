-- Fit between the profile and a set of requirements.
-- :requirements is a JSON array: [{"skill_id": "sql", "required_level": 7, "weight": 3}, ...]
-- Each skill earns level / required_level, capped at 1, times its weight.
-- Being stronger than required therefore never hides a gap elsewhere.
WITH req AS (
    SELECT
        json_extract(value, '$.skill_id')       AS skill_id,
        json_extract(value, '$.required_level') AS required_level,
        json_extract(value, '$.weight')         AS weight
    FROM json_each(:requirements)
),
scored AS (
    SELECT
        s.skill_id, s.name_he, s.name_en, s.level,
        r.required_level, r.weight,
        s.level - r.required_level                 AS gap,
        MIN(1.0, 1.0 * s.level / r.required_level) AS coverage
    FROM req r
    JOIN skill_ratings s USING (skill_id)
)
SELECT
    *,
    ROUND(100.0 * SUM(weight * coverage) OVER () / SUM(weight) OVER (), 0) AS fit_score
FROM scored
ORDER BY weight DESC, gap DESC, skill_id;
