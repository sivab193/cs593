import json
def sample(rng,budget):
    return [json.dumps({"marker":rng.choice(("o","s","x","+")),"fillstyle":rng.choice(("full","none","left"))}) for _ in range(budget)]
