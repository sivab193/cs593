"""Sample loop-construction sequences independently of the candidate patch."""

from itertools import product
import json


def sample(rng, budget):
    excluded = {(None, None), (False,), (True, True)}
    pool = [modes for size in range(1, 5) for modes in product((None, False, True), repeat=size)
            if modes not in excluded]
    return [json.dumps(modes) for modes in rng.sample(pool, budget)]
