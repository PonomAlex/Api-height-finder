import re
import requests

URL = "https://akabab.github.io/superhero-api/api/all.json"


def load_all_heroes():
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    return resp.json()


def same_gender(hero, needed_gender):
    gender = hero.get("appearance", {}).get("gender")
    if gender is None:
        return False
    return gender.lower() == needed_gender.lower()


def has_work_status(hero, need_job):
    occupation = hero.get("work", {}).get("occupation", "-")
    actually_has_job = occupation != "-"
    return actually_has_job == need_job


def get_height_cm(hero):
    height = hero.get("appearance", {}).get("height")
    if not height or len(height) < 2:
        return None
    raw = height[1]

    match_cm = re.match(r"^([\d.]+)\s*cm$", raw)
    if match_cm:
        return float(match_cm.group(1))

    match_m = re.match(r"^([\d.]+)\s*meters$", raw)
    if match_m:
        return float(match_m.group(1)) * 100

    return None


def find_tallest_hero(gender, need_job):
    heroes = load_all_heroes()
    tallest = None
    tallest_cm = -1.0
    for h in heroes:
        if not same_gender(h, gender):
            continue
        if not has_work_status(h, need_job):
            continue
        h_cm = get_height_cm(h)
        if h_cm is None:
            continue
        if h_cm > tallest_cm:
            tallest_cm = h_cm
            tallest = h
    return tallest