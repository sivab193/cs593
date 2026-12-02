"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "lib"))

def observe(p):
    import numpy as np
    from matplotlib import pyplot as plt
    if not isinstance(p, list) or len(p) != 2 or any(type(x) is not int or not -32768 <= x <= 32767 for x in p):
        raise ValueError("expected two int16 endpoints")
    fig, ax = plt.subplots()
    try:
        image = ax.imshow([np.asarray(p, dtype=np.int16)])
        fig.colorbar(image)
        return [float(image.norm.vmin), float(image.norm.vmax)]
    finally:
        plt.close(fig)


def run(value):
    try:
        payload = json.loads(value)
    except (TypeError, ValueError) as error:
        return dict(stage="input validation", status="raised", exception=type(error).__name__, message=str(error))
    try:
        return dict(stage="benchmark behavior", status="returned", value=observe(payload))
    except Exception as error:
        return dict(stage="benchmark behavior", status="raised", exception=type(error).__name__, message=str(error))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    values = json.loads(parser.parse_args().inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **run(value)} for value in values]}, allow_nan=False))
