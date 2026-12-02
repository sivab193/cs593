"""Observe the Redshift COPY statement for optional column definitions."""
import argparse
import json
import logging
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

logging.disable(logging.CRITICAL)
sys.path.insert(0, str(Path.cwd()))
from luigi.contrib.redshift import S3CopyToTable


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"columns"}:
            raise ValueError("expected an object containing only columns")
        columns = fields["columns"]
        if columns is not None and not (
            isinstance(columns, list)
            and all(isinstance(row, list) and len(row) == 2
                    and all(isinstance(item, str) for item in row) for row in columns)
        ):
            raise ValueError("columns must be null or name/type pairs")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}
    cursor = Mock()
    task = SimpleNamespace(
        columns=columns,
        table="events",
        copy_options="",
        _credentials=lambda: "aws_access_key_id=key;aws_secret_access_key=secret",
    )
    try:
        S3CopyToTable.copy(task, cursor, "s3://bucket/events")
        return {"stage": "redshift copy", "status": "returned",
                "value": cursor.execute.call_args[0][0]}
    except Exception as error:
        return {"stage": "redshift copy", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
