"""Observe the benchmark behavior for this recipe's structured inputs."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

def observe(p):
    import pandas as pd
    if not 1 <= len(p["frame"]) <= 8 or not 1 <= len(p["delta"]) <= 8:
        raise ValueError("expected a small dataframe and one or more durations")
    frame = pd.DataFrame(p["frame"])
    series = pd.Series(p["delta"], dtype="timedelta64[ns]")
    if len(series) != len(frame.columns):
        raise ValueError("every column needs a duration")
    result = frame * series
    return {"dtypes": [str(x) for x in result.dtypes], "values": [[str(x) for x in row] for row in result.itertuples(index=False, name=None)]}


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
