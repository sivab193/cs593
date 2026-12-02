"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import pandas as pd
    rows = p["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 8 or p["columns"] not in ("group", None):
        raise ValueError("expected a short table and valid columns option")
    frame = pd.DataFrame(rows, columns=["key", "group", "amount"])
    result = frame.pivot(index="key", columns=p["columns"], values="amount")
    return json.loads(result.to_json(orient="split"))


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
