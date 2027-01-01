-- Skills used in one project, with their current level.
-- A work project takes its skills from the achievement it expands on.
SELECT DISTINCT s.skill_id, s.name_he, s.name_en, s.level
FROM projects p
JOIN evidence e ON e.project_id = p.project_id OR e.achievement_id = p.achievement_id
JOIN micro_ratings s ON s.skill_id = e.skill_id
WHERE p.project_id = :project_id
ORDER BY s.level DESC, s.skill_id;
