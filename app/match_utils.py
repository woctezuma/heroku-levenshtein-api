import heapq

from app.distance_utils import MIN_MATCH_SCORE, compute_distances
from app.file_utils import (
    convert_indices_to_ids,
    convert_indices_to_names,
    load_app_names_lower_case,
)


def find_indices_of_nsmallest(n, l):
    # Reference: https://stackoverflow.com/a/33623271/
    return heapq.nsmallest(n, range(len(l)), key=l.__getitem__)


def find_most_similar_game_names(query_name, num_matches=None, use_levenshtein=True):
    if num_matches is None:
        num_matches = 5

    num_matches = int(num_matches)

    query_name_lower_case = query_name.strip().lower()

    possibilities = load_app_names_lower_case()
    distances = compute_distances(
        word=query_name_lower_case,
        possibilities=possibilities,
        use_levenshtein=use_levenshtein,
    )
    scored_indices = [
        (ind, 1.0 - distances[ind])
        for ind in find_indices_of_nsmallest(num_matches, distances)
    ]
    scored_indices = [item for item in scored_indices if item[1] >= MIN_MATCH_SCORE]

    indices = [ind for ind, _ in scored_indices]
    scores = [score for _, score in scored_indices]
    ids = convert_indices_to_ids(indices)
    names = convert_indices_to_names(indices)

    data = [
        {"id": id, "name": name, "score": round(score, 6)}
        for (id, name, score) in zip(ids, names, scores)
    ]

    return data


if __name__ == "__main__":
    q = "Crash Bandicoot"
    n = 5
    d = find_most_similar_game_names(query_name=q, num_matches=n, use_levenshtein=True)
    print(d)
    d = find_most_similar_game_names(query_name=q, num_matches=n, use_levenshtein=False)
    print(d)
