"""Exercise NaT-to-integer conversion for datetime and timedelta arrays."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import numpy as np
from pandas.core.dtypes.cast import astype_nansafe


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"kind"}:
            raise ValueError("expected kind")
        if fields["kind"] not in ("datetime", "timedelta"):
            raise ValueError("kind must be datetime or timedelta")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {
            "stage": "input validation",
            "status": "raised",
            "exception": type(error).__name__,
            "message": str(error),
        }

    try:
        nat = np.datetime64("NaT") if fields["kind"] == "datetime" else np.timedelta64("NaT")
        result = astype_nansafe(np.array([nat]), dtype=np.int64)
        return {
            "stage": "astype_nansafe",
            "status": "returned",
            "value": {"operation_status": "returned", "result": result.tolist()},
        }
    except Exception as error:
        return {
            "stage": "astype_nansafe",
            "status": "returned",
            "value": {
                "operation_status": "raised",
                "exception": type(error).__name__,
                "message": str(error),
            },
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
