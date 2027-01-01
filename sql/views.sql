-- Skill ratings from 1 to 10. The self-assessment sets a base level, and evidence can raise it.
-- Level 10 is never assigned, because nothing here is externally tested.

-- Skills that are rated directly: micro-skills, and skills with no micro-skills.
CREATE VIEW micro_ratings AS
WITH counts AS (
    SELECT
        s.skill_id,
        COUNT(a.achievement_id)                                                   AS work_items,
        COUNT(CASE WHEN e.depth = 'core' THEN a.achievement_id END)               AS core_items,
        COUNT(DISTINCT a.role_id)                                                 AS work_roles,
        COUNT(CASE WHEN e.depth = 'core' AND a.outcome = 1 THEN 1 END)            AS outcomes,
        COUNT(CASE WHEN p.rating_evidence = 1 THEN 1 END)                         AS project_items,
        COUNT(CASE WHEN d.kind = 'license' THEN 1 END)                            AS licenses,
        COUNT(CASE WHEN d.kind <> 'license' AND d.status = 'completed' THEN 1 END) AS study_items
    FROM skills s
    LEFT JOIN evidence     e USING (skill_id)
    LEFT JOIN achievements a USING (achievement_id)
    LEFT JOIN projects     p USING (project_id)
    LEFT JOIN education    d USING (education_id)
    WHERE s.declared IS NOT NULL
    GROUP BY s.skill_id
)
SELECT
    s.*,
    c.work_items, c.core_items, c.work_roles, c.outcomes, c.project_items, c.licenses, c.study_items,
    c.work_items + c.project_items + c.licenses + c.study_items AS evidence_items,
    CASE s.declared
        WHEN 'advanced' THEN 7 + (c.core_items >= 1) + (c.core_items >= 2 OR c.outcomes > 0)
        WHEN 'listed'   THEN 5 + (c.core_items >= 1)
                               + (c.core_items >= 3 OR c.licenses > 0 OR (c.outcomes > 0 AND c.work_roles >= 2))
        WHEN 'basic'    THEN 3 + (c.core_items >= 1 OR c.study_items > 0)
        WHEN 'learning' THEN 1 + (c.project_items >= 1) + (c.project_items >= 2) + 2 * (c.study_items > 0)
        WHEN 'exposure' THEN 1
    END AS level
FROM skills s
JOIN counts c USING (skill_id);

-- Every skill. A group gets the rounded average of its micro-skills.
CREATE VIEW skill_ratings AS
SELECT skill_id, parent_id, name_he, name_en, category, level, evidence_items, 0 AS is_group
FROM micro_ratings
UNION ALL
SELECT g.skill_id, NULL, g.name_he, g.name_en, g.category,
       CAST(ROUND(AVG(m.level)) AS INTEGER), SUM(m.evidence_items), 1
FROM skills g
JOIN micro_ratings m ON m.parent_id = g.skill_id
GROUP BY g.skill_id;
