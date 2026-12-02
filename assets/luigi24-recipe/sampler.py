import json
def sample(rng,budget): return [json.dumps({"spark.executor.memory":f"{rng.randrange(1,9)}g"}) for _ in range(budget)]
