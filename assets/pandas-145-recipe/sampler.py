"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'frame': [[2, 3], [4, 7]], 'delta': [None, '2 days']}, {'frame': [[0, 2]], 'delta': ['1 day', None]}, {'frame': [[5], [2]], 'delta': [None]}, {'frame': [[1, 3], [2, 4]], 'delta': ['1 day', '2 days']}, {'frame': [[8, 0]], 'delta': [None, None]}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
