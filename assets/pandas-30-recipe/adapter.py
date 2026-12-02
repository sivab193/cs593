"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import pandas as pd
    if not isinstance(p, list) or not 1 <= len(p) <= 8 or p == [True, True, False] or any(type(x) not in (bool, int, str, type(None)) for x in p):
        raise ValueError("expected a short array of scalar values")
    result = pd.read_json(json.dumps(p), typ="series")
    return {"dtype": str(result.dtype), "values": json.loads(result.to_json(orient="values"))}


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
