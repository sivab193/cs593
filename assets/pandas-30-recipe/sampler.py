"""Sample from valid input variations for this recipe."""
import json

INPUTS = [[False, True], [True], [False, False], [1, 0, 1], ['2001-01-01', '2001-01-02'], [None, True]]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
