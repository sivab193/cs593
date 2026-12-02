def sample(rng, budget):
    scenarios = ("swap", "single", "identity_multi")
    return [rng.choice(scenarios) for _ in range(budget)]
