import json


def sample(rng, budget):
    return [
        json.dumps(
            {
                "left": {"a": [number, number + 1], "b": ["s", "d"]},
                "right": {"a": ["s", "d"], "b": [number, number + 1]},
            }
        )
        for number in (rng.randrange(10, 100) for _ in range(budget))
    ]
