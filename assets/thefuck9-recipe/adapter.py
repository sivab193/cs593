"""Compare a correction rule's returned suggestion as data."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from thefuck.rules.git_push import get_new_command
from thefuck.types import Command


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, list) or len(fields) != 3 or not all(isinstance(x, str) for x in fields):
            raise ValueError("expected three strings")
        script, remote, branch = fields
        if not re.fullmatch(r"git push(?: [A-Za-z0-9_./-]+)*", script):
            raise ValueError("unsupported command string")
        if not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]*", name) for name in (remote, branch)):
            raise ValueError("unsupported remote or branch name")
    except ValueError as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}
    error = (
        f"fatal: The current branch {branch} has no upstream branch.\n"
        "To push the current branch and set the remote as upstream, use\n\n"
        f"    git push --set-upstream {remote} {branch}\n\n"
    )
    try:
        suggestion = get_new_command(Command(script, "", error))
        return {"stage": "suggestion", "status": "returned", "value": suggestion}
    except Exception as error:
        return {"stage": "suggestion", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
