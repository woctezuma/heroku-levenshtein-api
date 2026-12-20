from flask import jsonify, request

from app import app
from app.match_utils import find_most_similar_game_names

MAX_NUM_MATCHES = 100
MAX_QUERY_LENGTH = 200


def parse_query_params():
    query_name = request.args.get("name", "").strip()
    if not query_name:
        return None, None, (
            jsonify({"error": "Missing or blank required query parameter: name"}),
            400,
        )
    if len(query_name) > MAX_QUERY_LENGTH:
        return None, None, (
            jsonify(
                {
                    "error": (
                        f"Query parameter 'name' must be at most {MAX_QUERY_LENGTH} characters"
                    )
                }
            ),
            400,
        )

    num_matches = request.args.get("n", None)
    if num_matches is not None:
        try:
            num_matches = int(num_matches)
        except ValueError:
            return None, None, (jsonify({"error": "Query parameter 'n' must be an integer"}), 400)
        if not 1 <= num_matches <= MAX_NUM_MATCHES:
            return None, None, (
                jsonify({"error": f"Query parameter 'n' must be between 1 and {MAX_NUM_MATCHES}"}),
                400,
            )

    return query_name, num_matches, None


@app.route("/")
def main():
    return "Welcome to my app!"


@app.route("/find/")
@app.route("/lv/")
@app.route("/levenshtein/")
def find_game_name_with_lv():
    query_name, num_matches, error = parse_query_params()
    if error is not None:
        return error
    data = find_most_similar_game_names(
        query_name,
        num_matches,
        use_levenshtein=True,
    )
    return jsonify(data)


@app.route("/dl/")
@app.route("/difflib/")
def find_game_name_with_difflib():
    query_name, num_matches, error = parse_query_params()
    if error is not None:
        return error
    data = find_most_similar_game_names(
        query_name,
        num_matches,
        use_levenshtein=False,
    )
    return jsonify(data)
