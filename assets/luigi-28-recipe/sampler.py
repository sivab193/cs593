"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'table': 'Data', 'reply': 'OK\ndata'}, {'table': 'log', 'reply': 'OK\nLOG'}, {'table': 'x', 'reply': ''}, {'table': 'y', 'reply': 'OK\nyesterday'}, {'table': 'z', 'reply': 'z'}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
