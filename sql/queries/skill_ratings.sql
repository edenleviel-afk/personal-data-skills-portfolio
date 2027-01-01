-- Every skill with its level. Groups come first by strength, each followed by its micro-skills.
SELECT s.*, COALESCE(g.skill_id, s.skill_id) AS group_id
FROM skill_ratings s
LEFT JOIN skill_ratings g ON g.skill_id = s.parent_id
ORDER BY
    COALESCE(g.level, s.level) DESC,
    COALESCE(g.evidence_items, s.evidence_items) DESC,
    group_id,
    s.is_group DESC,
    s.level DESC,
    s.evidence_items DESC,
    s.skill_id;
