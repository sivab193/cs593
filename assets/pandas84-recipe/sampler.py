import json


def sample(rng, budget):
    cases = [
        {"kind": "series", "names": [["A", "a"], ["B", "b"]], "level_type": "tuple", "level": ["A", "a"]},
        {"kind": "dataframe", "names": [["A", "a"], "B", "C"], "level_type": "list", "level": ["B", "C"]},
        {"kind": "dataframe", "names": [["A", "a"], "B", "C"], "level_type": "tuple", "level": ["B", "C"]},
        {"kind": "dataframe", "names": [["A", "a"], "B", "C"], "level_type": "list", "level": [0, 1]},
        {"kind": "series", "names": ["A", "B", "C"], "level_type": "scalar", "level": "B"},
        {"kind": "dataframe", "names": ["A", ["B", "b"], "C"], "level_type": "tuple", "level": ["A", ["B", "b"]]},
        {"kind": "dataframe", "names": [["A", "a"], "B", "C"], "level_type": "list", "level": []},
        {"kind": "series", "names": [["A", "a"], "B", "C"], "level_type": "tuple", "level": ["B", ["A", "a"]]},
    ]
    return [json.dumps(item) for item in rng.sample(cases, min(budget, len(cases)))]
