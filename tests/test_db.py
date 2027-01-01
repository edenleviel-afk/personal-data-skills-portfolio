import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import charts
import db


@pytest.fixture(scope="module")
def conn():
    return db.build_database()


def test_level_follows_the_published_rules(conn):
    for s in db.read(conn, "SELECT * FROM micro_ratings").to_dict("records"):
        proven = s["outcomes"] and s["work_roles"] >= 2
        expected = {
            "advanced": 7 + (s["core_items"] >= 1) + (s["core_items"] >= 2 or s["outcomes"] > 0),
            "listed": 5 + (s["core_items"] >= 1) + bool(s["core_items"] >= 3 or s["licenses"] or proven),
            "basic": 3 + (s["core_items"] >= 1 or s["study_items"] > 0),
            "learning": 1 + min(s["project_items"], 2) + 2 * (s["study_items"] > 0),
            "exposure": 1,
        }[s["declared"]]
        assert s["level"] == expected, s["skill_id"]


def test_group_level_is_the_average_of_its_micro_skills(conn):
    levels = dict(conn.execute("SELECT skill_id, level FROM skill_ratings").fetchall())
    assert (levels["excel_calc"], levels["excel_pivot"]) == (9, 8)
    assert levels["excel"] == 9
    groups = conn.execute("SELECT COUNT(*) FROM skills WHERE declared IS NULL").fetchone()[0]
    assert len(levels) == conn.execute("SELECT COUNT(*) FROM micro_ratings").fetchone()[0] + groups


def test_finishing_the_course_raises_only_its_skills():
    conn = db.build_database()
    query = "SELECT skill_id, level FROM micro_ratings"
    before = dict(conn.execute(query).fetchall())
    conn.execute("UPDATE education SET status = 'completed', expected_end = NULL WHERE education_id = 'ai_course'")
    after = dict(conn.execute(query).fetchall())
    raised = {skill for skill in before if after[skill] == before[skill] + 2}
    linked = {row[0] for row in conn.execute("SELECT skill_id FROM evidence WHERE education_id = 'ai_course'")}
    assert raised == linked
    assert all(after[s] == before[s] for s in before.keys() - linked)


def test_listed_skills_have_evidence(conn):
    missing = db.read(conn, "SELECT skill_id FROM micro_ratings WHERE declared IN ('listed', 'learning') AND evidence_items = 0")
    assert missing.empty


def test_every_project_has_steps_and_skills(conn):
    for (project_id,) in conn.execute("SELECT project_id FROM projects").fetchall():
        assert not db.run_query(conn, "project_skills", project_id=project_id).empty, project_id
        assert conn.execute("SELECT 1 FROM project_details WHERE project_id = ? AND kind = 'step'", [project_id]).fetchone(), project_id


def test_portfolio_does_not_rate_itself(conn):
    evidence = db.run_query(conn, "skill_evidence", skill_id="python")
    assert "This dashboard" not in set(evidence.source_en)


def test_fit_is_capped(conn):
    # Excel (level 9) exceeds level 3 but earns no bonus; SQL (level 4) covers half of 8.
    result = db.fit(conn, [
        {"skill_id": "excel", "required_level": 3, "weight": 1},
        {"skill_id": "sql", "required_level": 8, "weight": 1},
    ])
    assert result.fit_score.iloc[0] == 75


def test_fit_is_weighted(conn):
    result = db.fit(conn, [
        {"skill_id": "excel", "required_level": 8, "weight": 1},
        {"skill_id": "sql", "required_level": 8, "weight": 3},
    ])
    assert result.fit_score.iloc[0] == pytest.approx(62.5, abs=0.5)


def test_every_target_role_has_requirements(conn):
    missing = conn.execute(
        "SELECT target_id FROM target_roles EXCEPT SELECT target_id FROM target_requirements"
    ).fetchall()
    assert missing == []


def test_example_charts_belong_to_projects_and_are_marked_as_simulated(conn):
    projects = {row[0] for row in conn.execute("SELECT project_id FROM projects")}
    assert charts.CHARTS.keys() <= projects
    for examples in charts.CHARTS.values():
        for build, _, _ in examples:
            assert any("מדומים" in a.text for a in build("he").layout.annotations)
            assert any("Simulated" in a.text for a in build("en").layout.annotations)
