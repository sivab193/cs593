"""Observe how a Luigi scheduler worker stores a timestamp and handles pruning."""

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


CLOCK = 1_000_000

sys.path.insert(0, str(Path.cwd()))
with patch("time.time", return_value=CLOCK):
    import luigi.scheduler as scheduler


def valid_seconds(value):
    return type(value) in (int, float) and 0 <= value <= 2**53


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) - {"last_active", "disconnect_delay"}:
            raise ValueError("expected last_active (optional) and disconnect_delay")
        if not valid_seconds(fields.get("disconnect_delay")):
            raise ValueError("disconnect_delay must be a finite nonnegative number")
        kwargs = {}
        if "last_active" in fields:
            if not valid_seconds(fields["last_active"]):
                raise ValueError("last_active must be a finite nonnegative number")
            kwargs["last_active"] = fields["last_active"]
        elif fields["disconnect_delay"] == 10:
            raise ValueError("input duplicates the benchmark regression test")
    except (TypeError, ValueError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}

    try:
        config = SimpleNamespace(worker_disconnect_delay=fields["disconnect_delay"])
        with patch.object(scheduler, "time", SimpleNamespace(time=lambda: CLOCK)):
            worker = scheduler.Worker(123, **kwargs)
            result = {"last_active": worker.last_active, "pruned": bool(worker.prune(config))}
        return {"stage": "worker pruning", "status": "returned", "value": result}
    except Exception as error:
        return {"stage": "worker pruning", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
