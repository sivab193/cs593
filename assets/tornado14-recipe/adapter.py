"""Exercise IOLoop construction and current-loop behavior without I/O."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from tornado.ioloop import IOLoop


def evaluate(value):
    try:
        modes = json.loads(value)
        if not isinstance(modes, list) or not 1 <= len(modes) <= 4 or any(
            mode is not None and type(mode) is not bool for mode in modes
        ):
            raise ValueError("expected one to four null or boolean values")
        if modes in ([None, None], [False], [True, True]):
            raise ValueError("input duplicates an existing test scenario")
    except (TypeError, ValueError) as error:
        return {"stage": "input validation", "status": "raised", "exception": type(error).__name__, "message": str(error)}

    loops = []
    observations = []
    IOLoop.clear_current()
    try:
        for mode in modes:
            try:
                loop = IOLoop(make_current=mode)
            except Exception as error:
                outcome = {"result": type(error).__name__}
            else:
                loops.append(loop)
                outcome = {"result": "created"}
            current = IOLoop.current(instance=False)
            outcome["current"] = next((i for i, loop in enumerate(loops, 1) if loop is current), None)
            observations.append(outcome)
    finally:
        for loop in reversed(loops):
            loop.close()
        IOLoop.clear_current()
    return {"stage": "construct IO loops", "status": "returned", "value": observations}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    inputs = json.loads(parser.parse_args().inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate(value)} for value in inputs]}))
