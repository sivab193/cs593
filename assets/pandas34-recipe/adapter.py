"""Resample an hourly series across a DST transition that lands at midnight."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import pandas as pd

FREQS = {"1D", "2D", "12H", "6H"}
SIDES = {"left", "right"}
AGGS = {"mean", "sum", "min", "max", "count"}


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"freq", "closed", "label", "agg"}:
            raise ValueError("expected freq, closed, label, and agg")
        freq, agg = fields["freq"], fields["agg"]
        closed, label = fields["closed"], fields["label"]
        if freq not in FREQS:
            raise ValueError("freq must be one of " + ", ".join(sorted(FREQS)))
        if agg not in AGGS:
            raise ValueError("agg must be one of " + ", ".join(sorted(AGGS)))
        for name, side in (("closed", closed), ("label", label)):
            if side is not None and side not in SIDES:
                raise ValueError(f"{name} must be null, left, or right")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}

    # America/Havana leaves daylight saving time at midnight on 2018-11-04, so the
    # hourly series contains the ambiguous hour 00:00-01:00 twice.
    index = pd.date_range("2018-11-03 12:00", "2018-11-05 12:00", freq="1H", tz="UTC")
    index = index.tz_convert("America/Havana")
    frame = pd.DataFrame({"v": range(len(index))}, index=index)
    try:
        grouped = frame.groupby(pd.Grouper(freq=freq, closed=closed, label=label))
        result = getattr(grouped, agg)()
        return {
            "stage": "resample", "status": "returned",
            "value": {
                "index": [stamp.isoformat() for stamp in result.index],
                "v": [None if pd.isna(item) else float(item) for item in result["v"]],
            },
        }
    except Exception as error:
        return {"stage": "resample", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
