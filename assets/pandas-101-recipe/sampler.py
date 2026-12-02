import json


def sample(rng, budget):
    kinds = ("datetime", "timedelta")
    return [json.dumps({"kind": kinds[i % len(kinds)]}) for i in range(budget)]
