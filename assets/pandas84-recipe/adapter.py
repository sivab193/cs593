"""Exercise MultiIndex DataFrame/Series unstack with tuple and multi-level names."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import pandas as pd


def _is_scalar_name(value):
    return value is None or isinstance(value, str) or (isinstance(value, int) and not isinstance(value, bool))


def _parse_name(value):
    if _is_scalar_name(value):
        return value
    if isinstance(value, list) and value and all(_is_scalar_name(item) for item in value):
        return tuple(value)
    raise ValueError("each level name must be null, str, int, or a nonempty list of str/int")


def _serialize_atom(value):
    if hasattr(value, "item"):
        value = value.item()
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    if isinstance(value, tuple):
        return [_serialize_atom(item) for item in value]
    return value


def _serialize_seq(values):
    return [_serialize_seq(item) if isinstance(item, list) else _serialize_atom(item) for item in values]


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"kind", "names", "level_type", "level"}:
            raise ValueError("expected kind, names, level_type, and level")
        kind = fields["kind"]
        if kind not in ("dataframe", "series"):
            raise ValueError("kind must be dataframe or series")
        raw_names = fields["names"]
        if not isinstance(raw_names, list) or len(raw_names) not in (2, 3):
            raise ValueError("names must be a list of 2 or 3 level names")
        names = [_parse_name(item) for item in raw_names]
        level_type = fields["level_type"]
        raw_level = fields["level"]
        if level_type == "scalar":
            if not _is_scalar_name(raw_level):
                raise ValueError("scalar level must be null, str, or int")
            level = raw_level
        elif level_type in ("list", "tuple"):
            if not isinstance(raw_level, list):
                raise ValueError("list or tuple level_type requires a list value")
            parsed = [_parse_name(item) for item in raw_level]
            level = tuple(parsed) if level_type == "tuple" else parsed
        else:
            raise ValueError("level_type must be scalar, list, or tuple")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}

    levels = [["a", "b"], [1, 2]] if len(names) == 2 else [["a", "b"], [1, 2], [3, 4]]
    idx = pd.MultiIndex.from_product(levels, names=names)
    if kind == "dataframe":
        obj = pd.DataFrame(
            {"d": list(range(1, len(idx) + 1)), "e": list(range(10, 10 + len(idx)))},
            index=idx,
        )
    else:
        obj = pd.Series(list(range(1, len(idx) + 1)), index=idx, name="s")

    try:
        result = obj.unstack(level)
        if isinstance(result, pd.DataFrame):
            payload = {
                "type": "DataFrame",
                "index_names": _serialize_seq(list(result.index.names)),
                "index": _serialize_seq(result.index.tolist()),
                "columns_names": _serialize_seq(list(result.columns.names)),
                "columns": _serialize_seq(result.columns.tolist()),
                "data": _serialize_seq(result.values.tolist()),
            }
        else:
            payload = {
                "type": "Series",
                "name": _serialize_atom(result.name),
                "index_names": _serialize_seq(list(result.index.names)),
                "index": _serialize_seq(result.index.tolist()),
                "data": _serialize_seq(result.tolist()),
            }
        return {"stage": "unstack", "status": "returned", "value": payload}
    except Exception as error:
        return {"stage": "unstack", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
