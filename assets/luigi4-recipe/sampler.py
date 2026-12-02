import json


def sample(rng, budget):
    choices = [None, [], [["name", "varchar(64)"]], [["id", "integer"], ["flag", "boolean"]]]
    return [json.dumps({"columns": rng.choice(choices)}) for _ in range(budget)]
