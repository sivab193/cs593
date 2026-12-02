"""Exercise built-in collection annotations submitted as form data."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from fastapi import FastAPI, Form
from starlette.testclient import TestClient

app = FastAPI()


@app.post("/list")
def accept_list(items: list = Form(...)):
    return items


@app.post("/set")
def accept_set(items: set = Form(...)):
    return sorted(items)


@app.post("/tuple")
def accept_tuple(items: tuple = Form(...)):
    return list(items)


client = TestClient(app)


def evaluate_input(value):
    try:
        fields = json.loads(value)
        if not isinstance(fields, dict) or set(fields) != {"kind", "items"}:
            raise ValueError("expected kind and items")
        if fields["kind"] not in ("list", "set", "tuple"):
            raise ValueError("kind must be list, set, or tuple")
        if not isinstance(fields["items"], list) or not fields["items"] or not all(
            isinstance(item, str) and item for item in fields["items"]
        ):
            raise ValueError("items must be a nonempty list of strings")
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        return {"stage": "input validation", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}
    try:
        response = client.post("/" + fields["kind"], data={"items": fields["items"]})
        return {"stage": "form request", "status": "returned",
                "value": {"status_code": response.status_code, "json": response.json()}}
    except Exception as error:
        return {"stage": "form request", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate_input(value)} for value in inputs]}))


if __name__ == "__main__":
    main()
