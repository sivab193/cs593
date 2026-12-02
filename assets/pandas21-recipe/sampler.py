import json
def sample(rng,budget):return [json.dumps({"values":[1,2,3],"index":["a","b","c"],"key":[rng.choice(("a","z"))]}) for _ in range(budget)]
