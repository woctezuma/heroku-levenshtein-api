import heapq

from app.distance_utils import compute_distances
from app.file_utils import (
    load_app_names_lower_case,
    convert_indices_to_ids,
    convert_indices_to_names,
)


def find_indices_of_nsmallest(n, l):
    # Reference: https://stackoverflow.com/a/33623271/
    return heapq.nsmallest(n, range(len(l)), key=l.__getitem__)


def find_candidate_indices(query_name_lower_case, possibilities):
    query_tokens = set(query_name_lower_case.split())
    return [
        ind
        for ind, name in enumerate(possibilities)
        if query_tokens.intersection(name.split())
    ]


def find_most_similar_game_names(query_name, num_matches=None, use_levenshtein=True):
    if num_matches is None:
        num_matches = 5

    num_matches = int(num_matches)

    query_name_lower_case = query_name.lower()

    possibilities = load_app_names_lower_case()

    candidate_indices = find_candidate_indices(query_name_lower_case, possibilities)
    if len(candidate_indices) >= num_matches:
        candidate_names = [possibilities[ind] for ind in candidate_indices]
        distances = compute_distances(
            word=query_name_lower_case,
            possibilities=candidate_names,
            use_levenshtein=use_levenshtein,
        )
        local_indices = find_indices_of_nsmallest(num_matches, distances)
        indices = [candidate_indices[ind] for ind in local_indices]
    else:
        distances = compute_distances(
            word=query_name_lower_case,
            possibilities=possibilities,
            use_levenshtein=use_levenshtein,
        )
        indices = find_indices_of_nsmallest(num_matches, distances)

    ids = convert_indices_to_ids(indices)
    names = convert_indices_to_names(indices)

    data = [{"id": id, "name": name} for (id, name) in zip(ids, names)]

    return data


if __name__ == "__main__":
    q = "Crash Bandicoot"
    n = 5
    d = find_most_similar_game_names(query_name=q, num_matches=n, use_levenshtein=True)
    print(d)
    d = find_most_similar_game_names(query_name=q, num_matches=n, use_levenshtein=False)
    print(d)
