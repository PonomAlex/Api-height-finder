"""Тесты для hero_finder.find_tallest_hero."""

from __future__ import annotations

import json
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

from hero_finder import (
    API_ALL_URL,
    _gender_matches,
    _occupation_has_job,
    _parse_height_cm,
    find_tallest_hero,
)


def _fake_urlopen(body: bytes):
    cm = MagicMock()
    cm.read.return_value = body
    cm.__enter__.return_value = cm
    cm.__exit__.return_value = False

    def opener(*_args, **_kwargs):
        return cm

    return opener


MINIMAL_HEROES = [
    {
        "id": 1,
        "name": "Short Male Worker",
        "appearance": {"gender": "Male", "height": ["5'6", "167 cm"]},
        "work": {"occupation": "Teacher"},
    },
    {
        "id": 2,
        "name": "Tall Male Worker",
        "appearance": {"gender": "Male", "height": ["6'11", "211 cm"]},
        "work": {"occupation": "Pilot"},
    },
    {
        "id": 3,
        "name": "Tallest Male No Job",
        "appearance": {"gender": "Male", "height": ["32'9", "999 cm"]},
        "work": {"occupation": "-"},
    },
    {
        "id": 4,
        "name": "Female Job",
        "appearance": {"gender": "Female", "height": ["5'10", "178 cm"]},
        "work": {"occupation": "Scientist"},
    },
    {
        "id": 5,
        "name": "Female No Job",
        "appearance": {"gender": "Female", "height": ["6'0", "183 cm"]},
        "work": {"occupation": "-"},
    },
    {
        "id": 6,
        "name": "Unknown Height Male Job",
        "appearance": {"gender": "Male", "height": ["-", "-"]},
        "work": {"occupation": "Spy"},
    },
]


@pytest.fixture
def patched_fetch():
    body = json.dumps(MINIMAL_HEROES).encode("utf-8")

    with patch("hero_finder.urlopen", side_effect=_fake_urlopen(body)):
        yield


def test_returns_tallest_among_matching_gender_and_job(patched_fetch):
    hero = find_tallest_hero("Male", True)
    assert hero is not None
    assert hero["name"] == "Tall Male Worker"
    assert hero["id"] == 2


def test_case_insensitive_gender(patched_fetch):
    hero = find_tallest_hero("mAlE", True)
    assert hero is not None and hero["id"] == 2


def test_has_job_false_prefers_no_occupation_not_dash_worker(patched_fetch):
    hero = find_tallest_hero("Male", False)
    assert hero is not None
    assert hero["name"] == "Tallest Male No Job"


def test_female_branch(patched_fetch):
    assert find_tallest_hero("Female", True)["id"] == 4
    assert find_tallest_hero("Female", False)["id"] == 5


def test_returns_none_when_no_one_matches_filters():
    heroes = [
        {
            "appearance": {"gender": "Male", "height": ["6'0", "183 cm"]},
            "work": {"occupation": "x"},
        },
    ]
    body = json.dumps(heroes).encode("utf-8")
    with patch("hero_finder.urlopen", side_effect=_fake_urlopen(body)):
        assert find_tallest_hero("Female", True) is None


def test_returns_none_when_heights_unknown():
    heroes = [
        {
            "appearance": {"gender": "Male", "height": ["-", "0 cm"]},
            "work": {"occupation": "Boss"},
        },
    ]
    body = json.dumps(heroes).encode("utf-8")
    with patch("hero_finder.urlopen", side_effect=_fake_urlopen(body)):
        assert find_tallest_hero("Male", True) is None


def test_parse_height_cm_valid():
    assert _parse_height_cm({"height": ["6'2", "188 cm"]}) == 188.0
    assert _parse_height_cm({"height": ["-", "203.5 cm"]}) == 203.5


@pytest.mark.parametrize(
    "appearance",
    [
        {},
        {"height": []},
        {"height": ["-", "-"]},
        {"height": ["x", "0 cm"]},
        {"height": ["x", "invalid"]},
    ],
)
def test_parse_height_cm_invalid(appearance):
    assert _parse_height_cm(appearance) is None


@pytest.mark.parametrize(
    "work,expected",
    [
        ({}, False),
        ({"occupation": ""}, False),
        ({"occupation": "   "}, False),
        ({"occupation": "-"}, False),
        ({"occupation": "Hero"}, True),
        ({"occupation": "-"}, False),
    ],
)
def test_occupation_has_job(work, expected):
    assert _occupation_has_job(work) is expected


@pytest.mark.parametrize(
    "hero_gender,requested,expected",
    [
        ("Male", "Male", True),
        ("Female", "female", True),
        ("-", "Male", False),
        (None, "Male", False),
    ],
)
def test_gender_matches(hero_gender, requested, expected):
    assert _gender_matches(hero_gender, requested) is expected


@pytest.mark.integration
def test_live_api_smoke():
    """Опционально: реальный запрос к API (pytest по умолчанию её не запускает)."""
    hero = find_tallest_hero("Male", True)
    assert hero is not None
    assert "appearance" in hero


def pytest_collection_modifyitems(config, items):
    if config.getoption("-m"):
        return
    skip_int = pytest.mark.skip(reason="нужно явно: pytest -m integration")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_int)
