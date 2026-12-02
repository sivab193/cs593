import json


def sample(rng, budget):
    return [
        json.dumps(
            {
                "columns": ["a", "b"],
                "records": [
                    [1, 1, rng.randrange(1, 10)],
                    [2, 2, rng.randrange(10, 20)],
                    [3, 3, rng.randrange(20, 30)],
                ],
            }
        )
        for _ in range(budget)
    ]
