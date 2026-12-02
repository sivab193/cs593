"""Sample default timestamps and explicit timestamps near pruning boundaries."""

import json
import random


def sample(rng: random.Random, budget):
    inputs = []
    while len(inputs) < budget:
        delay = rng.randrange(3601)
        fields = {"disconnect_delay": delay}
        group = rng.choice(("default", "epoch", "boundary", "past"))
        if group == "default" and delay == 10:
            continue
        if group == "epoch":
            fields["last_active"] = 0
        elif group == "boundary":
            fields["last_active"] = 1_000_000 - delay + rng.choice((-1, 0, 1))
        elif group == "past":
            fields["last_active"] = rng.randrange(1_000_000)
        value = json.dumps(fields, sort_keys=True)
        if value not in inputs:
            inputs.append(value)
    return inputs
