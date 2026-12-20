import pytest

from app import app, limiter
from app.distance_utils import MIN_MATCH_SCORE, compute_distance_with_lv
from app.file_utils import (
    load_app_ids,
    load_app_names,
    load_app_names_lower_case,
)
from app.match_utils import find_most_similar_game_names


@pytest.fixture
def client():
    limiter.enabled = False
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
    limiter.enabled = True


def test_load_app_names_lower_case_is_cached():
    assert load_app_names_lower_case() is load_app_names_lower_case()


def test_data_loading_outside_repository_root(monkeypatch, tmp_path):
    loaders = (load_app_ids, load_app_names, load_app_names_lower_case)
    for loader in loaders:
        loader.cache_clear()

    monkeypatch.chdir(tmp_path)

    for loader in loaders:
        assert loader()


def test_levenshtein_distance_is_normalized():
    assert compute_distance_with_lv("ab", ["ab", "abcd", ""]) == [0.0, 0.5, 1.0]
    assert compute_distance_with_lv("", [""]) == [0.0]


def test_find_with_levenshtein():
    data = find_most_similar_game_names(
        "Cyberpunk 2077", num_matches=5, use_levenshtein=True
    )
    assert len(data) == 5
    assert all(set(d.keys()) == {"id", "name", "score"} for d in data)
    assert all(MIN_MATCH_SCORE <= d["score"] <= 1.0 for d in data)
    assert data[0]["name"] == "Cyberpunk 2077"
    assert data[0]["score"] == 1.0


def test_find_with_difflib():
    data = find_most_similar_game_names(
        "Cyberpunk 2077", num_matches=5, use_levenshtein=False
    )
    assert len(data) == 5
    assert all(MIN_MATCH_SCORE <= d["score"] <= 1.0 for d in data)
    assert data[0]["name"] == "Cyberpunk 2077"
    assert data[0]["score"] == 1.0


def test_find_does_not_prefilter_better_matches():
    data = find_most_similar_game_names(
        "Witcher 3", num_matches=1, use_levenshtein=True
    )
    assert data[0]["name"] == "Watchers"


@pytest.mark.parametrize("use_levenshtein", [True, False])
def test_find_filters_low_confidence_matches(use_levenshtein):
    data = find_most_similar_game_names(
        "zzzzzz qqqqqq", num_matches=5, use_levenshtein=use_levenshtein
    )
    assert data == []


def test_route_find_ok(client):
    resp = client.get(
        "/find/", query_string={"name": "Cyberpunk 2077", "n": 5}
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) == 5
    assert all(set(d.keys()) == {"id", "name", "score"} for d in data)


@pytest.mark.parametrize(
    "endpoint", ["/find/", "/lv/", "/levenshtein/", "/dl/", "/difflib/"]
)
def test_route_aliases_ok_with_cors(client, endpoint):
    origin = "https://woctezuma.github.io"
    resp = client.get(
        endpoint,
        query_string={"name": "Cyberpunk 2077", "n": 1},
        headers={"Origin": origin},
    )
    assert resp.status_code == 200
    assert resp.get_json()[0]["name"] == "Cyberpunk 2077"
    assert resp.headers["Access-Control-Allow-Origin"] == origin


@pytest.mark.parametrize("query_string", [{"n": 5}, {"name": "   "}])
def test_route_missing_or_blank_name(client, query_string):
    resp = client.get("/find/", query_string=query_string)
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_route_non_integer_n(client):
    resp = client.get("/find/?name=abc&n=xyz")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_route_n_out_of_range(client):
    for n in ("0", "-1", "101"):
        resp = client.get(f"/find/?name=abc&n={n}")
        assert resp.status_code == 400
        assert "error" in resp.get_json()


def test_route_name_too_long(client):
    resp = client.get("/find/", query_string={"name": "a" * 201})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_route_strips_query_name(client):
    resp = client.get(
        "/find/", query_string={"name": "  Cyberpunk 2077  ", "n": 1}
    )
    assert resp.status_code == 200
    assert resp.get_json()[0]["name"] == "Cyberpunk 2077"


def test_route_filters_low_confidence_matches(client):
    resp = client.get("/find/", query_string={"name": "zzzzzz qqqqqq"})
    assert resp.status_code == 200
    assert resp.get_json() == []
