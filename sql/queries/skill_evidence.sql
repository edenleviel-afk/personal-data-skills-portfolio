-- Everything that backs one skill, most relevant source first.
SELECT * FROM (
SELECT 'work' AS kind, r.org_he AS source_he, r.org_en AS source_en,
       a.text_he, a.text_en, r.start_year AS year, 'completed' AS status
FROM evidence e
JOIN achievements a USING (achievement_id)
JOIN roles r USING (role_id)
WHERE e.skill_id = :skill_id
UNION ALL
SELECT 'project', p.name_he, p.name_en, p.result_he, p.result_en, p.year, 'completed'
FROM evidence e
JOIN projects p USING (project_id)
WHERE e.skill_id = :skill_id AND p.rating_evidence = 1
UNION ALL
SELECT 'education', d.name_he, d.name_en, NULL, NULL, NULL, d.status
FROM evidence e
JOIN education d USING (education_id)
WHERE e.skill_id = :skill_id
)
ORDER BY CASE kind WHEN 'work' THEN 1 WHEN 'project' THEN 2 ELSE 3 END, year DESC;
