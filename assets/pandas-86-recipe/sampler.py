"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'rows': [['x', 'g', 3], ['x', 'h', 7]], 'columns': 'group'}, {'rows': [['b', 'x', 1], ['a', 'y', 2]], 'columns': None}, {'rows': [['k', 'k', 9]], 'columns': 'group'}, {'rows': [['b', 'x', 2], ['a', 'x', 5]], 'columns': 'group'}, {'rows': [['t', 'r', 4]], 'columns': None}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
