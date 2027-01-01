import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import inbox

GOOD = {"name": "Dana", "email": "dana@example.com", "phone": "", "link": "", "message": "Hello"}


@pytest.mark.parametrize("change, expected", [
    ({}, []),
    ({"email": "", "phone": "+972 50-123-4567"}, []),
    ({"email": ""}, ["reply"]),
    ({"email": "dana@example"}, ["email"]),
    ({"phone": "call me"}, ["phone"]),
    ({"phone": "123"}, ["phone"]),
    ({"name": " ", "message": ""}, ["name", "message"]),
    ({"link": "example.com/job/1"}, []),
    ({"link": "javascript://alert(1)"}, ["link"]),
])
def test_form_problems(change, expected):
    assert inbox.problems(GOOD | change) == expected


def test_clean_link():
    assert inbox.clean_link("example.com/job") == "https://example.com/job"
    assert inbox.clean_link("") == ""
    assert inbox.clean_link("not a link") is None
