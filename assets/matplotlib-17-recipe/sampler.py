"""Sample from valid input variations for this recipe."""
import json

INPUTS = [[-32760, 17000], [-30000, 30000], [32760, 32767], [-1, 0], [10, 10]]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
