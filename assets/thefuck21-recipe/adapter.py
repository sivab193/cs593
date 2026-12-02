"""Compare whether the Git stash correction rule matches an invocation."""

import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path.cwd()))
from thefuck.rules.git_fix_stash import match
from thefuck.types import Command


def observe(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, list) or len(fields) != 2:
            raise ValueError("expected a command and stderr text")
        script, stderr = fields
        if not isinstance(script, str) or not re.fullmatch(r"(?:git|hub)(?: [A-Za-z0-9_.-]+)*", script):
            raise ValueError("expected a plain git or hub invocation")
        if not isinstance(stderr, str) or len(stderr) > 500:
            raise ValueError("expected at most 500 characters of stderr text")
        traces = [line for line in stderr.splitlines() if "trace: alias expansion:" in line]
        if len(traces) > 1 or any(
            not re.fullmatch(r"trace: alias expansion: [A-Za-z0-9_-]+ => 'stash'", line)
            for line in traces
        ):
            raise ValueError("expected at most one valid stash alias trace")
        if script in ("git", "git stash opp", "git stash Some message", "git stash saev Some message") and "usage:" in stderr:
            raise ValueError("duplicates the benchmark match examples")
    except (TypeError, ValueError) as error:
        return {"stage": "input validation", "status": "raised", "exception": type(error).__name__, "message": str(error)}
    try:
        return {"stage": "match", "status": "returned", "value": bool(match(Command(script, "", stderr)))}
    except Exception as error:
        return {"stage": "match", "status": "raised", "exception": type(error).__name__, "message": str(error)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    values = json.loads(parser.parse_args().inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **observe(value)} for value in values]}))
