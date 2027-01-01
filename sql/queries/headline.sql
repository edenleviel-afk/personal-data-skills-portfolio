-- Headline numbers for the top of the page.
-- Roles have a start year only, so years are counted from mid-year to avoid overstating them.
WITH today AS (SELECT CAST(strftime('%Y', 'now', '-6 months') AS INTEGER) AS year)
SELECT
    (SELECT year FROM today) - MIN(start_year)                                AS total_years,
    (SELECT year FROM today) - MAX(CASE WHEN end_year IS NULL THEN start_year END) AS analyst_years,
    (SELECT COUNT(*) FROM micro_ratings WHERE level >= 7)                     AS advanced_skills,
    (SELECT COUNT(*) FROM micro_ratings)                                      AS all_skills
FROM roles;
