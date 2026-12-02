"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import pandas as pd
    if not 1 <= len(p["values"]) <= 8 or p["digits"] not in range(4):
        raise ValueError("expected up to eight values and digits from zero to three")
    columns = pd.CategoricalIndex(pd.interval_range(0, len(p["values"])))
    result = pd.DataFrame([p["values"]], columns=columns).round(p["digits"])
    return {"columns": [str(x) for x in result.columns], "values": result.values.tolist()}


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
