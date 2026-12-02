"""Exercise pivot_table with columns only and multiple column levels."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import pandas as pd


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"columns", "records"}:
            raise ValueError("expected columns and records")
        if fields["columns"] != ["a", "b"]:
            raise ValueError("columns must be ['a', 'b']")
        records = fields["records"]
        if not isinstance(records, list) or len(records) != 3:
            raise ValueError("records must contain three rows")
        for number, row in enumerate(records, start=1):
            if (
                not isinstance(row, list)
                or len(row) != 3
                or row[:2] != [number, number]
                or not isinstance(row[2], (int, float))
                or isinstance(row[2], bool)
            ):
                raise ValueError("records must contain [n, n, numeric_value] rows for n=1..3")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {
            "stage": "input validation",
            "status": "raised",
            "exception": type(error).__name__,
            "message": str(error),
        }

    try:
        data = pd.DataFrame(fields["records"], columns=["a", "b", "v"])
        result = pd.pivot_table(data, values="v", columns=fields["columns"])
        columns = [
            list(map(str, column)) if isinstance(column, tuple) else [str(column)]
            for column in result.columns
        ]
        return {
            "stage": "pivot_table",
            "status": "returned",
            "value": {
                "index": [str(index) for index in result.index],
                "columns": columns,
                "values": result.values.tolist(),
            },
        }
    except Exception as error:
        return {
            "stage": "pivot_table",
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
