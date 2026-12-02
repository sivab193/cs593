"""Format Python source strings with Black from the selected checkout."""
import argparse
import ast
import json
import subprocess
import sys
from pathlib import Path


def format_source(source):
    try:
        ast.parse(source)
    except (SyntaxError, ValueError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}
    try:
        result = subprocess.run(
            [sys.executable, str(Path.cwd() / "black.py"), "-q", "-"],
            input=source, capture_output=True, text=True, timeout=10,
        )
    except subprocess.TimeoutExpired:
        return {"stage": "format", "status": "timeout"}
    if result.returncode:
        return {"stage": "format", "status": "error",
                "exit_code": result.returncode, "message": result.stderr.strip()}
    return {"stage": "format", "status": "returned", "value": result.stdout}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": source, **format_source(source)} for source in inputs]}))


if __name__ == "__main__":
    main()
