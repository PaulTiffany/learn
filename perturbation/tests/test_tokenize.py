"""
Asserts the conceptual Python bridge for tokenize-text matches the
hand-judged oracle fixtures.
"""

import json
import pathlib
import sys

import pytest

# Make the bridges package importable without installing the package.
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bridges.tokenize import tokenize_text  # noqa: E402


FIXTURE_PATH = ROOT / "oracles" / "tokenize_fixtures.json"


def _load_fixtures():
    with FIXTURE_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data["fixtures"]


FIXTURES = _load_fixtures()


@pytest.mark.parametrize(
    "fixture",
    FIXTURES,
    ids=[f["id"] for f in FIXTURES],
)
def test_tokenize_matches_oracle(fixture):
    actual = tokenize_text(fixture["input"])
    assert actual == fixture["expected"], (
        f"Bridge output diverged from oracle for fixture '{fixture['id']}'.\n"
        f"  rationale: {fixture['rationale']}\n"
        f"  input:    {fixture['input']!r}\n"
        f"  expected: {fixture['expected']!r}\n"
        f"  actual:   {actual!r}"
    )
