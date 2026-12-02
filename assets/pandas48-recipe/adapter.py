"""Aggregate a nullable-integer column with DataFrameGroupBy."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import pandas as pd

FUNCTIONS = {"mean", "median", "var", "std", "sum", "min", "max"}
FORMS = {"direct", "agg", "list"}
DTYPES = {"Int64", "Int32", "Int8", "UInt8"}


def _is_int(item):
    return isinstance(item, int) and not isinstance(item, bool)


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"groups", "values", "dtype", "function", "form"}:
            raise ValueError("expected groups, values, dtype, function, and form")
        groups, values = fields["groups"], fields["values"]
        if (not isinstance(groups, list) or not isinstance(values, list)
                or not 2 <= len(groups) <= 12 or len(groups) != len(values)):
            raise ValueError("groups and values must be lists of the same length (2 to 12 items)")
        if not all(_is_int(item) for item in groups):
            raise ValueError("groups must contain integers")
        if not all(item is None or _is_int(item) for item in values):
            raise ValueError("values must contain integers or null")
        dtype, function, form = fields["dtype"], fields["function"], fields["form"]
        if dtype not in DTYPES:
            raise ValueError("dtype must be one of " + ", ".join(sorted(DTYPES)))
        if function not in FUNCTIONS:
            raise ValueError("function must be one of " + ", ".join(sorted(FUNCTIONS)))
        if form not in FORMS:
            raise ValueError("form must be direct, agg, or list")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}

    frame = pd.DataFrame({"a": pd.array(groups, dtype=dtype), "b": pd.array(values, dtype=dtype)})
    try:
        grouped = frame.groupby("a")
        if form == "direct":
            result = getattr(grouped, function)()
        elif form == "agg":
            result = grouped.agg(function)
        else:
            result = grouped.agg([function])
        return {
            "stage": "groupby aggregation", "status": "returned",
            "value": {
                "index": [int(item) for item in result.index],
                "index_name": result.index.name,
                "columns": [list(item) if isinstance(item, tuple) else item for item in result.columns],
                "data": [[None if pd.isna(cell) else float(cell) for cell in row]
                         for row in result.itertuples(index=False, name=None)],
            },
        }
    except Exception as error:
        return {"stage": "groupby aggregation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
