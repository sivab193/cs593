import json


def sample(rng, budget):
    kinds = ("list", "set", "tuple")
    return [json.dumps({"kind": rng.choice(kinds), "items": [f"item-{i}", f"value-{rng.randrange(100)}"]})
            for i in range(budget)]
