import pytest

from app import app, limiter
from app.file_utils import load_app_names_lower_case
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


def test_find_with_levenshtein():
    data = find_most_similar_game_names(
        "Cyberpunk 2077", num_matches=5, use_levenshtein=True
    )
    assert len(data) == 5
    assert all(set(d.keys()) == {"id", "name"} for d in data)
    assert data[0]["name"] == "Cyberpunk 2077"


def test_find_with_difflib():
    data = find_most_similar_game_names(
        "Cyberpunk 2077", num_matches=5, use_levenshtein=False
    )
    assert len(data) == 5
    assert data[0]["name"] == "Cyberpunk 2077"


def test_route_find_ok(client):
    resp = client.get("/find/?name=Cyberpunk 2077&n=10")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) == 10


def test_route_difflib_alias(client):
    resp = client.get("/difflib/?name=The Witcher 3&n=3")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 3


def test_route_missing_name(client):
    resp = client.get("/find/?n=5")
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
