import json


def sample(rng, budget):
    options = ("", " --quiet", " --verbose", " --set-upstream", " -u", " -u origin")
    return [
        json.dumps(["git push" + rng.choice(options), rng.choice(("origin", "upstream")), f"feature-{i}"])
        for i in range(budget)
    ]
