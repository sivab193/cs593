"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import numpy as np
    from keras.applications.imagenet_utils import preprocess_input
    x = np.array(p["rgb"], dtype=p["dtype"])
    if x.shape != (3,) or p["mode"] not in ("tf", "torch", "caffe") or p["format"] not in ("channels_first", "channels_last"):
        raise ValueError("expected three RGB channels, a valid mode and format")
    shape = (3, 1, 1) if p["format"] == "channels_first" else (1, 1, 3)
    result = preprocess_input(x.reshape(shape), data_format=p["format"], mode=p["mode"])
    return {"values": result.reshape(-1).tolist(), "dtype": str(result.dtype)}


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
