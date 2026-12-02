def sample(rng, budget):
    versions = ("3.1.2", "3.5.9", "4.0b1", "4.1.0-rc1", "9.9.9")
    return [f"fish, version {rng.choice(versions)}\n" for _ in range(budget)]
