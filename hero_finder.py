"""Поиск самого высокого супергероя по полу и наличию работы (данные superhero-api)."""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen

API_ALL_URL = "https://akabab.github.io/superhero-api/api/all.json"


def _parse_height_cm(appearance: dict[str, Any]) -> float | None:
    parts = appearance.get("height") or []
    if len(parts) < 2:
        return None
    cm_raw = str(parts[1]).strip()
    if cm_raw in {"", "-", "0 cm"}:
        return None
    m = re.match(r"^([\d.]+)\s*cm$", cm_raw)
    return float(m.group(1)) if m else None


def _occupation_has_job(work: dict[str, Any]) -> bool:
    occ = str(work.get("occupation") or "").strip()
    return occ not in {"", "-"}


def _gender_matches(hero_gender: str | None, requested: str) -> bool:
    if hero_gender is None:
        return False
    return hero_gender.strip().lower() == requested.strip().lower()


def find_tallest_hero(gender: str, has_job: bool, *, api_url: str = API_ALL_URL) -> dict[str, Any] | None:
    """
    Загружает каталог героев и возвращает самого высокого по росту (см из поля appearance.height),
    удовлетворяющего фильтрам.

    Пол сравнивается без учёта регистра (как в API: Male, Female).

    Работа: True — occupation не пустое и не '-'; False — пустое или '-'.

    Если подходящих героев с известным ростом нет, возвращает None.
    """
    try:
        with urlopen(api_url, timeout=30) as resp:
            payload = resp.read()
    except URLError:
        raise

    heroes: list[dict[str, Any]] = json.loads(payload.decode("utf-8"))

    best: dict[str, Any] | None = None
    best_cm: float | None = None

    for hero in heroes:
        appearance = hero.get("appearance") or {}
        work = hero.get("work") or {}

        if not _gender_matches(appearance.get("gender"), gender):
            continue
        if _occupation_has_job(work) != has_job:
            continue

        cm = _parse_height_cm(appearance)
        if cm is None:
            continue

        if best_cm is None or cm > best_cm:
            best_cm = cm
            best = hero

    return best
