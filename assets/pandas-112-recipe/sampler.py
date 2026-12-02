"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'values': [2.45, -1.26], 'digits': 1}, {'values': [0.25, 1.35, 3.04], 'digits': 2}, {'values': [-2.6, 1.49], 'digits': 0}, {'values': [4.45], 'digits': 1}, {'values': [1.234, 2.876], 'digits': 3}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
