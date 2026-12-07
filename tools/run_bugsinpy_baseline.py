#!/usr/bin/env python3
"""Run BugsInPy buggy/fixed baseline gates in disposable Docker containers."""

import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKER_FLAG = "--worker"


def worker(task):
    """Prepare and run one bug's buggy and fixed versions inside its container."""
    import shutil as worker_shutil
    import subprocess as worker_subprocess
    import tempfile as worker_tempfile
    from pathlib import Path as WorkerPath

    def run_phase(command, **kwargs):
        try:
            return worker_subprocess.run(command, **kwargs)
        except worker_subprocess.TimeoutExpired as error:
            stdout = error.stdout or ""
            stderr = error.stderr or ""
            if isinstance(stdout, bytes):
                stdout = stdout.decode(errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode(errors="replace")
            return worker_subprocess.CompletedProcess(
                command, 124, stdout, stderr + "\nTimed out."
            )

    source = WorkerPath(task["source"])
    WorkerPath.home().mkdir(parents=True, exist_ok=True)
    with worker_tempfile.TemporaryDirectory(prefix="bugsinpy-") as tmp:
        variants = {}
        for label, version in (("buggy", "0"), ("fixed", "1")):
            root = WorkerPath(tmp) / f"BugsInPy-{label}"
            project_dir = root / "projects" / task["project"]
            bug_dir = project_dir / "bugs" / str(task["bug_number"])
            project_dir.mkdir(parents=True)
            bug_dir.parent.mkdir(parents=True, exist_ok=True)
            worker_shutil.copy2(source / "projects" / task["project"] / "project.info",
                                project_dir / "project.info")
            worker_shutil.copytree(source / "projects" / task["project"] / "bugs" / str(task["bug_number"]),
                                   bug_dir)
            bug_info = bug_dir / "bug.info"
            text = bug_info.read_text(encoding="utf-8")
            text = re.sub(
                r'(?m)^buggy_commit_id="[^"]*"$',
                f'buggy_commit_id="{task["buggy_commit"]}"', text,
            )
            text = re.sub(
                r'(?m)^fixed_commit_id="[^"]*"$',
                f'fixed_commit_id="{task["fixed_commit"]}"', text,
            )
            bug_info.write_text(text, encoding="utf-8")
            worker_shutil.copytree(source / "framework" / "bin", root / "framework" / "bin")
            work = WorkerPath(tmp) / label
            work.mkdir()
            checkout = run_phase(
                [str(root / "framework" / "bin" / "bugsinpy-checkout"),
                 "-p", task["project"], "-i", str(task["bug_number"]),
                 "-v", version, "-w", str(work)],
                text=True, capture_output=True, timeout=task["phase_timeout"],
            )
            checkout_log = (checkout.stdout + checkout.stderr)[-6000:]
            if checkout.returncode:
                variants[label] = {"passed": False, "stage": "checkout", "exit_code": checkout.returncode,
                                   "log": checkout_log}
                continue
            tree = work / task["project"]
            compile_result = run_phase(
                [str(root / "framework" / "bin" / "bugsinpy-compile"), "-w", str(tree)],
                text=True, capture_output=True, timeout=task["phase_timeout"],
            )
            compile_log = (compile_result.stdout + compile_result.stderr)[-6000:]
            if compile_result.returncode:
                variants[label] = {"passed": False, "stage": "compile",
                                   "exit_code": compile_result.returncode, "log": compile_log}
                continue
            test = run_phase(
                ["bash", "-c",
                 "set -e; source ~/.bashrc >/dev/null 2>&1 || true; "
                 "source env/bin/activate; bash -e bugsinpy_run_test.sh"],
                cwd=tree, text=True, capture_output=True, timeout=task["phase_timeout"],
            )
            test_log = (test.stdout + test.stderr)[-6000:]
            variants[label] = {"passed": test.returncode == 0, "stage": "test",
                               "exit_code": test.returncode, "log": test_log}

    buggy = variants.get("buggy", {})
    fixed = variants.get("fixed", {})
    if any(variant.get("exit_code") == 124 for variant in variants.values()):
        status = "timeout"
    elif buggy.get("stage") != "test" or fixed.get("stage") != "test":
        status = "setup_failed"
    elif buggy["passed"] or not fixed["passed"]:
        status = "baseline_failed"
    else:
        status = "passed"
    return {"bug_id": task["bug_id"], "status": status, "variants": variants}


def run_one(bug, image, source, timeout, memory, cpus):
    container_name = f"bip-{uuid.uuid4().hex[:16]}"
    task = {
        "bug_id": bug["bug_id"],
        "project": bug["project"],
        "bug_number": bug["bug_number"],
        "buggy_commit": bug["buggy_commit"],
        "fixed_commit": bug["fixed_commit"],
        "source": "/source",
        "phase_timeout": timeout,
    }
    script = Path(__file__).resolve()
    command = [
        "docker", "run", "--rm", "--name", container_name,
        "--network", "bridge", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--read-only", "--user", "1000:1000",
        "--tmpfs", "/tmp:rw,nosuid,size=8g", "--env", "HOME=/tmp/home",
        "--pids-limit", "512", "--memory", memory, "--cpus", str(cpus),
        "--volume", f"{source}:/source:ro",
        "--volume", f"{script}:/runner.py:ro",
        "--entrypoint", "python3", image, "/runner.py", WORKER_FLAG,
    ]
    try:
        completed = subprocess.run(
            command, input=json.dumps(task), text=True, capture_output=True,
            timeout=timeout * 2 + 120,
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", container_name],
                       text=True, capture_output=True, check=False)
        return {"bug_id": bug["bug_id"], "status": "timeout"}
    if completed.returncode:
        return {"bug_id": bug["bug_id"], "status": "runner_failed",
                "log": (completed.stdout + completed.stderr)[-6000:]}
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError:
        return {"bug_id": bug["bug_id"], "status": "runner_failed",
                "log": completed.stdout[-6000:]}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == WORKER_FLAG:
        print(json.dumps(worker(json.load(sys.stdin))))
        return 0

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bugsinpy-dir", type=Path, required=True,
                        help="Local BugsInPy checkout containing projects/ and framework/")
    parser.add_argument("--image-map", type=Path, required=True,
                        help="JSON mapping exact Python versions to prepared Docker image names")
    parser.add_argument("--manifest", type=Path, default=ROOT / "catalog" / "bugsinpy_manifest.json")
    parser.add_argument("--results", type=Path, default=ROOT / "catalog" / "bugsinpy_baseline.jsonl")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=1800, help="Timeout per checkout/compile/test phase")
    parser.add_argument("--memory", default="8g")
    parser.add_argument("--cpus", type=float, default=2)
    parser.add_argument("--bug-id", action="append", help="Limit to one or more bug IDs")
    args = parser.parse_args()

    source = args.bugsinpy_dir.resolve()
    if not (source / "projects").is_dir() or not (source / "framework" / "bin").is_dir():
        parser.error("--bugsinpy-dir must be a BugsInPy checkout")
    image_map = json.loads(args.image_map.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    selected = set(args.bug_id or [])
    bugs = [
        bug for bug in manifest["bugs"]
        if (not selected or bug["bug_id"] in selected)
        and bug.get("buggy_commit") and bug.get("fixed_commit")
        and len(bug["buggy_commit"]) == 40 and len(bug["fixed_commit"]) == 40
    ]
    if args.workers < 1:
        parser.error("--workers must be at least 1")
    if args.timeout < 1 or args.cpus <= 0:
        parser.error("--timeout and --cpus must be positive")
    output = args.results
    output.parent.mkdir(parents=True, exist_ok=True)
    counts = {}
    with output.open("w", encoding="utf-8") as handle:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {}
            for bug in bugs:
                image = image_map.get(bug.get("python_version"))
                if not image:
                    result = {"bug_id": bug["bug_id"], "status": "missing_image"}
                    handle.write(json.dumps(result) + "\n")
                    counts[result["status"]] = counts.get(result["status"], 0) + 1
                    continue
                future = pool.submit(
                    run_one, bug, image, source, args.timeout, args.memory, args.cpus,
                )
                futures[future] = bug["bug_id"]
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                handle.write(json.dumps(result) + "\n")
                handle.flush()
                counts[result["status"]] = counts.get(result["status"], 0) + 1
    skipped = sum(
        (not selected or bug["bug_id"] in selected)
        and (not bug.get("buggy_commit") or not bug.get("fixed_commit")
             or len(bug["buggy_commit"]) != 40 or len(bug["fixed_commit"]) != 40)
        for bug in manifest["bugs"]
    )
    print(json.dumps({"selected": len(bugs), "skipped_missing_revision": skipped,
                      "results": str(output), "counts": counts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
