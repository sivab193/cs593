import json


def sample(rng, budget):
    cases = [
        {"groups": [1, 1, 2, 2], "values": [1, None, 3, 5], "dtype": "Int64", "function": "sum", "form": "direct"},
        {"groups": [1, 1, 1, 2], "values": [2, None, 4, 7], "dtype": "Int32", "function": "mean", "form": "agg"},
        {"groups": [1, 2, 3, 3, 3], "values": [1, 2, None, 4, 6], "dtype": "Int64", "function": "max", "form": "list"},
        {"groups": [5, 5, 5, 5], "values": [1, 2, 3, None], "dtype": "Int8", "function": "std", "form": "direct"},
        {"groups": [1, 1, 2, 2], "values": [None, None, 1, 1], "dtype": "UInt8", "function": "min", "form": "agg"},
        {"groups": [0, 0, 0, 1, 1], "values": [3, None, 9, 2, 2], "dtype": "Int64", "function": "median", "form": "list"},
        {"groups": [7, 7, 8, 8], "values": [4, 4, None, None], "dtype": "Int64", "function": "var", "form": "agg"},
        {"groups": [1, 1, 1, 1, 2, 2], "values": [5, 1, None, 3, 2, 2], "dtype": "Int32", "function": "mean", "form": "list"},
        {"groups": [3, 3, 4, 4], "values": [8, 2, 1, None], "dtype": "Int64", "function": "sum", "form": "list"},
        {"groups": [2, 2, 2, 9, 9, 9], "values": [1, None, 1, 6, 4, 5], "dtype": "Int64", "function": "max", "form": "direct"},
    ]
    return [json.dumps(item) for item in rng.sample(cases, min(budget, len(cases)))]
