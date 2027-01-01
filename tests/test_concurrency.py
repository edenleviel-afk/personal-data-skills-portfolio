import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import db


def test_visitors_can_query_at_the_same_time():
    conn = db.build_database()
    with ThreadPoolExecutor(16) as pool:
        sizes = list(pool.map(lambda _: len(db.run_query(conn, "headline")), range(800)))
    assert set(sizes) == {1}
