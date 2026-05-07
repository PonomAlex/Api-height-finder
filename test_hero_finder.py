import pytest

import hero_finder

SAMPLE_HEROES = [
    {
        "id": 1,
        "name": "Spider-Man",
        "appearance": {"gender": "Male", "height": ["5'10", "178 cm"]},
        "work": {"occupation": "Photographer"},
    },
    {
        "id": 2,
        "name": "Superman",
        "appearance": {"gender": "Male", "height": ["6'3", "191 cm"]},
        "work": {"occupation": "Journalist"},
    },
    {
        "id": 3,
        "name": "Batman",
        "appearance": {"gender": "Male", "height": ["6'2", "188 cm"]},
        "work": {"occupation": "-"},
    },
    {
        "id": 4,
        "name": "Wonder Woman",
        "appearance": {"gender": "Female", "height": ["6'0", "183 cm"]},
        "work": {"occupation": "Ambassador"},
    },
    {
        "id": 5,
        "name": "Black Widow",
        "appearance": {"gender": "Female", "height": ["5'7", "170 cm"]},
        "work": {"occupation": "-"},
    },
    {
        "id": 6,
        "name": "Hulk",
        "appearance": {"gender": "Male", "height": ["8'0", "244 cm"]},
        "work": {"occupation": "Scientist"},
    },
    {
        "id": 7,
        "name": "Abraxas",
        "appearance": {"gender": "Male", "height": ["-", "0 cm"]},
        "work": {"occupation": "Dimensional destroyer"},
    },
    {
        "id": 8,
        "name": "Giant Guy",
        "appearance": {"gender": "Male", "height": ["200", "61.0 meters"]},
        "work": {"occupation": "Destroyer"},
    },
]


class TestLoadAllHeroes:
    def test_calls_requests_get(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = []
        mock_get = mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        hero_finder.load_all_heroes()
        mock_get.assert_called_once()

    def test_raises_for_status(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.side_effect = RuntimeError()
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        with pytest.raises(RuntimeError):
            hero_finder.load_all_heroes()

    def test_returns_json(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.load_all_heroes()
        assert result == SAMPLE_HEROES


class TestSameGender:
    def test_male_matches_male(self):
        h = {"appearance": {"gender": "Male"}}
        assert hero_finder.same_gender(h, "Male") is True

    def test_male_matches_male_lowercase(self):
        h = {"appearance": {"gender": "Male"}}
        assert hero_finder.same_gender(h, "male") is True

    def test_female_matches_female(self):
        h = {"appearance": {"gender": "Female"}}
        assert hero_finder.same_gender(h, "Female") is True

    def test_female_matches_female_lowercase(self):
        h = {"appearance": {"gender": "Female"}}
        assert hero_finder.same_gender(h, "female") is True

    def test_male_does_not_match_female(self):
        h = {"appearance": {"gender": "Male"}}
        assert hero_finder.same_gender(h, "Female") is False

    def test_female_does_not_match_male(self):
        h = {"appearance": {"gender": "Female"}}
        assert hero_finder.same_gender(h, "Male") is False

class TestHasWorkStatus:
    def test_has_job_returns_true(self):
        h = {"work": {"occupation": "Teacher"}}
        assert hero_finder.has_work_status(h, True) is True

    def test_has_job_returns_false_when_need_job_false(self):
        h = {"work": {"occupation": "Teacher"}}
        assert hero_finder.has_work_status(h, False) is False

    def test_dash_means_no_job(self):
        h = {"work": {"occupation": "-"}}
        assert hero_finder.has_work_status(h, False) is True

    def test_dash_means_no_job_need_true(self):
        h = {"work": {"occupation": "-"}}
        assert hero_finder.has_work_status(h, True) is False


class TestGetHeightCm:
    def test_normal_cm(self):
        h = {"appearance": {"height": ["6'0", "183 cm"]}}
        assert hero_finder.get_height_cm(h) == 183.0

    def test_decimal_cm(self):
        h = {"appearance": {"height": ["5'11.5", "181.5 cm"]}}
        assert hero_finder.get_height_cm(h) == 181.5

    def test_zero_cm_returns_zero(self):
        h = {"appearance": {"height": ["-", "0 cm"]}}
        assert hero_finder.get_height_cm(h) == 0.0

    def test_meters_converts_to_cm(self):
        h = {"appearance": {"height": ["200", "61.0 meters"]}}
        assert hero_finder.get_height_cm(h) == 6100.0


class TestFindTallestHero:
    def test_tallest_male_with_job(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Male", True)
        assert result["id"] == 8

    def test_tallest_male_without_job(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Male", False)
        assert result["id"] == 3

    def test_tallest_female_with_job(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Female", True)
        assert result["id"] == 4

    def test_tallest_female_without_job(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Female", False)
        assert result["id"] == 5

    def test_no_match_returns_none(self, mocker):
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = SAMPLE_HEROES
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Nonexistent", True)
        assert result is None

    def test_same_height_picks_first(self, mocker):
        heroes = [
            {"id": 100, "appearance": {"gender": "Male", "height": ["6'0", "183 cm"]}, "work": {"occupation": "A"}},
            {"id": 101, "appearance": {"gender": "Male", "height": ["6'0", "183 cm"]}, "work": {"occupation": "B"}},
        ]
        mock_resp = mocker.Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = heroes
        mocker.patch("hero_finder.requests.get", return_value=mock_resp)
        result = hero_finder.find_tallest_hero("Male", True)
        assert result["id"] == 100

    def test_network_error_bubbles(self, mocker):
        mocker.patch("hero_finder.requests.get", side_effect=OSError())
        with pytest.raises(OSError):
            hero_finder.find_tallest_hero("Male", True)


class TestRealAPI:
    @pytest.mark.integration
    def test_find_tallest_male_with_job(self):
        result = hero_finder.find_tallest_hero("Male", True)
        assert result is not None
        assert result["appearance"]["gender"] == "Male"
        assert result["work"]["occupation"] != "-"

    @pytest.mark.integration
    def test_find_tallest_female_without_job(self):
        result = hero_finder.find_tallest_hero("Female", False)
        assert result is not None
        assert result["appearance"]["gender"] == "Female"
        assert result["work"]["occupation"] == "-"

    @pytest.mark.integration
    def test_no_crash_on_wrong_input(self):
        result = hero_finder.find_tallest_hero("Nonexistent", True)
        assert result is None