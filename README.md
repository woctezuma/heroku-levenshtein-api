# Heroku Levenshtein API

Deploy an API built with Flask on Heroku, in order to match game names with normalized Levenshtein distance or `difflib` similarity.

## Data

Data consists of app ids and names from the Steam store (~30k games) downloaded [on January 9, 2021][data-snapshot].

## Usage

To create the database of game names in lower case:

```bash
python app/file_utils.py
```

To run locally:

```bash
python run.py
```

Debug mode is disabled by default. To enable it locally:

```bash
FLASK_DEBUG=1 python run.py
```

To deploy:

```bash
heroku login
heroku create
git push heroku main
```

The Python runtime and direct dependencies are pinned in `runtime.txt` and `requirements.txt`.

To run the tests:

```bash
pip install -r requirements-dev.txt
python -m pytest tests/
```

## Web App

The web app can be accessed at this URL:

> https://arcane-springs-42307.herokuapp.com/

To ask for results about "Cyberpunk 2077", and constrain the response to 10 matches:

> [https://arcane-springs-42307.herokuapp.com/find/?name=\"Cyberpunk 2077\"&n=10][api-example]

### Endpoints

All endpoints are GET and accept two query parameters:

- `name` (required): the game name to look up. Leading and trailing whitespace is removed; blank names and names longer than 200 characters are rejected.
- `n` (optional, default: 5, max: 100): the maximum number of matches to return.

| Endpoint | Matching method |
| --- | --- |
| `/find/`, `/lv/`, `/levenshtein/` | Normalized Levenshtein distance |
| `/dl/`, `/difflib/` | `difflib` similarity |

Missing or invalid parameters return a `400` error with a JSON error message.

Responses contain up to `n` matches, ordered by decreasing confidence:

```json
[
  {
    "id": 1091500,
    "name": "Cyberpunk 2077",
    "score": 1.0
  }
]
```

`score` ranges from 0 to 1, with higher values indicating better matches. Matches below `0.6` are omitted, so a response can contain fewer than `n` results or an empty list.

## CORS and rate-limits

CORS origins and rate limits are configured in `app/__init__.py`. CORS is enabled for every matching endpoint alias for `https://woctezuma.github.io` and `http://localhost:5000`.

## Results

Edit distance and sequence similarity do not always match user intuition.

For instance, when looking for "The Witcher 3", which has a longer title on the Steam store, either method can favor a shorter title with a superficially similar name. Normalizing and exposing scores makes confidence visible, but does not guarantee a semantically correct match.

![Wrong match][wiki-witcher-match-wrong] ![Correct match][wiki-witcher-match]

Try both matching methods for your use case. See the [`difflib` documentation][difflib-doc] for details about sequence similarity.

## References

- [`heroku-flask-api`][flask-clip-api]
- [`heroku-levenshtein-api`][flask-levenshtein-api]

<!-- Definitions -->

[data-snapshot]: <https://github.com/woctezuma/steam-store-snapshots>

[flask-clip-api]: <https://github.com/woctezuma/heroku-flask-api>

[flask-levenshtein-api]: <https://github.com/woctezuma/heroku-levenshtein-api>

[api-example]: <https://arcane-springs-42307.herokuapp.com/find/?name="Cyberpunk 2077"&n=10>

[wiki-witcher-match-wrong]: <https://github.com/woctezuma/heroku-levenshtein-api/wiki/img/witcher_match_wrong.png>
[wiki-witcher-match]: <https://github.com/woctezuma/heroku-levenshtein-api/wiki/img/witcher_match.png>

[difflib-doc]: <https://docs.python.org/library/difflib>
