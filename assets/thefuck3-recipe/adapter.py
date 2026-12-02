"""Observe Fish shell version parsing without requiring Fish to be installed."""
import argparse
import json
import re
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path.cwd()))
from thefuck.shells import Fish


def evaluate_input(value):
    if not isinstance(value, str) or not re.fullmatch(r"fish, version [0-9A-Za-z.+_-]+\n?", value):
        return {"stage": "input validation", "status": "raised",
                "exception": "ValueError", "message": "expected Fish --version output"}
    process = Mock()
    process.stdout.read.return_value = value.encode("utf-8")
    try:
        with patch("thefuck.shells.fish.Popen", return_value=process) as popen:
            result = Fish().info()
        return {"stage": "shell info", "status": "returned", "value": result,
                "command": popen.call_args[0][0]}
    except Exception as error:
        return {"stage": "shell info", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
