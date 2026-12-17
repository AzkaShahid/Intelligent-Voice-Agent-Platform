import pytest

from app.agent.tools import (
    is_time_query,
    get_current_time,
)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("What time is it?", True),
        ("What time it is.", True),
        ("Tell me the time", True),
        ("What time is my appointment?", False),
        ("Hello", False),
    ],
)
def test_time_query(text, expected):
    assert is_time_query(text) == expected


def test_current_time():
    result = get_current_time()

    assert result.startswith(
        "The local system time is"
    )

    assert "AM" in result or "PM" in result