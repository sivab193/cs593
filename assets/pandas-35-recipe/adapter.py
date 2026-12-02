"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import pandas as pd
    if p["freq"] not in ("M", "Q", "D") or not 1 <= len(p["periods"]) <= 8:
        raise ValueError("unsupported periods or frequency")
    periods = pd.PeriodIndex(p["periods"], freq=p["freq"], name="month")
    index = pd.MultiIndex.from_arrays([periods])
    rebuilt = pd.MultiIndex.from_arrays([index._get_level_values(0)])
    return {"values": [str(x) for x in rebuilt._get_level_values(0)], "sorted": bool(rebuilt.levels[0].is_monotonic)}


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
