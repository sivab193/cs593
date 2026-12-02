import json


def sample(rng, budget):
    cases = [
        {"freq": "12H", "closed": None, "label": None, "agg": "sum"},
        {"freq": "1D", "closed": "right", "label": "right", "agg": "min"},
        {"freq": "2D", "closed": None, "label": None, "agg": "max"},
        {"freq": "6H", "closed": "left", "label": None, "agg": "count"},
        {"freq": "1D", "closed": None, "label": "right", "agg": "mean"},
        {"freq": "12H", "closed": "right", "label": "left", "agg": "mean"},
        {"freq": "2D", "closed": "left", "label": "right", "agg": "sum"},
        {"freq": "6H", "closed": None, "label": "right", "agg": "max"},
        {"freq": "1D", "closed": "left", "label": "left", "agg": "count"},
        {"freq": "2D", "closed": "right", "label": None, "agg": "min"},
    ]
    return [json.dumps(item) for item in rng.sample(cases, min(budget, len(cases)))]
