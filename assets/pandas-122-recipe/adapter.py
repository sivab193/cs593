"""Compare DataFrames with the same axes and unlike per-column dtypes."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import pandas as pd


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"left", "right"}:
            raise ValueError("expected left and right")
        for key in ("left", "right"):
            if not isinstance(fields[key], dict) or set(fields[key]) != {"a", "b"}:
                raise ValueError(f"{key} must contain columns a and b")
            if len(fields[key]["a"]) != 2 or len(fields[key]["b"]) != 2:
                raise ValueError(f"{key} columns must each contain two values")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {
            "stage": "input validation",
            "status": "raised",
            "exception": type(error).__name__,
            "message": str(error),
        }

    try:
        left = pd.DataFrame(fields["left"])
        right = pd.DataFrame(fields["right"])
        return {"stage": "DataFrame.equals", "status": "returned", "value": left.equals(right)}
    except Exception as error:
        return {
            "stage": "DataFrame.equals",
            "status": "raised",
            "exception": type(error).__name__,
            "message": str(error),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
