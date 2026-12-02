"""Sample small RGB, transparent RGBA, and palette image conversions."""

import json


def sample(rng, budget):
    rows = []
    while len(rows) < budget:
        mode = rng.choice(("RGB", "RGBA", "P"))
        color = [rng.randrange(256) for _ in range(3)]
        if mode != "RGB":
            color.append(rng.choice((0, 1, 64, 128, 254, 255)))
        case = {"mode": mode, "color": color, "size": [rng.randint(1, 16), rng.randint(1, 16)]}
        if rng.choice((True, False)):
            case["thumbnail"] = [rng.randint(1, 16), rng.randint(1, 16)]
        value = json.dumps(case)
        if value not in rows:
            rows.append(value)
    return rows
