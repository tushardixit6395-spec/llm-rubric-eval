"""Tests for code and structured-output validators."""

import pytest

from llm_eval.validators import check_json_keys, check_python_syntax, extract_fenced_code


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("def add(a: int, b: int) -> int:\n    return a + b\n", True),
        ("def broken(:\n    pass", False),
        ("   ", False),
    ],
)
def test_check_python_syntax(code: str, expected: bool) -> None:
    valid, error = check_python_syntax(code)
    assert valid is expected
    assert (error is None) is expected


def test_check_json_keys() -> None:
    valid, missing = check_json_keys('{"score": 4, "rationale": "ok"}', {"score", "rationale"})
    assert valid is True
    assert missing == []
    valid_missing, missing_keys = check_json_keys('{"score": 4}', {"score", "rationale"})
    assert valid_missing is False
    assert missing_keys == ["rationale"]


def test_check_json_keys_rejects_non_object() -> None:
    valid, missing = check_json_keys("[1, 2]", {"score"})
    assert valid is False
    assert missing == ["score"]


def test_extract_fenced_code() -> None:
    markdown = "Here is the fix:\n```python\nx = 42\nprint(x)\n```\nDone."
    assert extract_fenced_code(markdown) == "x = 42\nprint(x)"
    assert extract_fenced_code("No fences here") is None
    assert extract_fenced_code("```python\nx = 1") is None
