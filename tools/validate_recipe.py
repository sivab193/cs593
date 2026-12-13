#!/usr/bin/env python3
"""Validate one PatchVerifier recipe through the notebook's prepare-only path."""

import argparse
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def load_workflow(assets):
    """Load assets/workflow.py dynamically from the extracted assets directory."""
    module_path = assets / "workflow.py"
    spec = importlib.util.spec_from_file_location("patchverifier_workflow", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load workflow from {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_json(path):
    """Read and parse a JSON file if it exists, otherwise return None."""
    return json.loads(path.read_text()) if path.is_file() else None


def result_word(ok):
    """Return a human-readable PASS/FAIL label for boolean checks."""
    return "PASS" if ok else "FAIL"


def compact_error(value, limit=2000):
    """Return the trailing error text truncated to `limit` characters."""
    text = str(value or "").strip()
    return text[-limit:] if text else "No error detail was recorded."


def run_oracle_self_check(workflow, case_id, work_dir, cache_dir, seed=42):
    """Run sampler inputs on `fixed` twice to ensure deterministic adapter output."""
    spec, folder = workflow.case_assets(case_id)
    sampled = workflow.random_inputs(spec, folder, seed)
    if not sampled:
        return {"passed": False, "checked": 0, "error": "Recipe sampler produced no inputs."}
    accepted, _ = workflow.screen(
        sampled, spec.get("excluded_inputs", []), spec.get("allow_outer_whitespace", False)
    )
    if not accepted:
        return {"passed": False, "checked": 0, "error": "All sampled inputs were screened out."}
    python, trees = workflow.prepare(case_id, cache_dir)
    scratch = work_dir / case_id
    inputs_file = (scratch / "oracle.inputs.json").resolve()
    workflow.save(inputs_file, accepted)
    first = workflow.execute(folder, python, trees["fixed"], inputs_file,
                             scratch / "oracle.run1.json", spec.get("environment"))
    second = workflow.execute(folder, python, trees["fixed"], inputs_file,
                              scratch / "oracle.run2.json", spec.get("environment"))
    mismatches = []
    for left, right in zip(first, second):
        status, reason = workflow.classify(spec["policy"], left, right)
        if status not in ("agreement", "excluded"):
            mismatches.append({"input": left.get("input"), "status": status, "reason": reason})
    return {"passed": not mismatches, "checked": len(accepted), "mismatches": mismatches}


def write_report(path, bug_id, patch_id, case_id, status, baseline, candidate_smoke,
                 fixed_smoke, error, elapsed, oracle=None):
    """Write a Markdown preflight summary and return True if all required checks pass."""
    records = baseline.get("records", {}) if baseline else {}
    buggy = records.get("buggy", {})
    candidate = records.get("candidate", {})
    fixed = records.get("fixed", {})
    buggy_ok = bool(baseline and baseline.get("passed")) and buggy.get("exit_code") not in (None, 0)
    candidate_ok = candidate.get("exit_code") == 0
    fixed_ok = fixed.get("exit_code") == 0

    def smoke_ok(value):
        rows = value.get("rows", []) if value else []
        return len(rows) == 1 and rows[0].get("status") == "returned"

    candidate_smoke_ok = smoke_ok(candidate_smoke)
    fixed_smoke_ok = smoke_ok(fixed_smoke)
    oracle_ok = oracle is None or bool(oracle.get("passed"))
    ready = (
        status == "ready"
        and bool(baseline and baseline.get("passed"))
        and buggy_ok
        and candidate_ok
        and fixed_ok
        and candidate_smoke_ok
        and fixed_smoke_ok
        and oracle_ok
    )
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        f"# PatchVerifier preflight: {bug_id}",
        "",
        f"- Patch ID: `{patch_id}`",
        f"- Resolved case: `{case_id}`",
        f"- Generated: {generated}",
        f"- Overall: **{result_word(ready)}**",
        f"- Total elapsed: {elapsed:.2f} seconds",
        "",
        "## Required checks",
        "",
        "| Check | Outcome | Exit/status | Seconds |",
        "| --- | --- | --- | ---: |",
        f"| Buggy version fails benchmark test | {result_word(buggy_ok)} | exit {buggy.get('exit_code', 'n/a')} | {buggy.get('seconds', 0):.2f} |",
        f"| Candidate passes benchmark test | {result_word(candidate_ok)} | exit {candidate.get('exit_code', 'n/a')} | {candidate.get('seconds', 0):.2f} |",
        f"| Developer fix passes benchmark test | {result_word(fixed_ok)} | exit {fixed.get('exit_code', 'n/a')} | {fixed.get('seconds', 0):.2f} |",
        f"| Candidate smoke input returns a result | {result_word(candidate_smoke_ok)} | {((candidate_smoke or {}).get('rows') or [{}])[0].get('status', 'missing')} | {(candidate_smoke or {}).get('seconds', 0):.2f} |",
        f"| Developer-fix smoke input returns a result | {result_word(fixed_smoke_ok)} | {((fixed_smoke or {}).get('rows') or [{}])[0].get('status', 'missing')} | {(fixed_smoke or {}).get('seconds', 0):.2f} |",
        *(
            [f"| Oracle self-check (fixed vs fixed) | {result_word(oracle_ok)} | {oracle.get('checked', 0)} inputs, {len(oracle.get('mismatches', []))} mismatches | — |"]
            if oracle is not None else []
        ),
        "",
        f"Notebook prepare-only baseline gate: **{result_word(bool(baseline and baseline.get('passed')))}**",
    ]
    if not ready:
        lines.extend(["", "## Error", "", "```text", compact_error(error), "```"])
    for name, record in (("buggy", buggy), ("candidate", candidate), ("fixed", fixed)):
        if record.get("log"):
            lines.extend([
                "",
                f"## {name.title()} benchmark log (tail)",
                "",
                "```text",
                compact_error(record["log"], 4000),
                "```",
            ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return ready


def main():
    """CLI entry point for validating a single bundled patch ID."""
    parser = argparse.ArgumentParser(
        description="Run the notebook prepare-only workflow for one bundled patch ID."
    )
    parser.add_argument("--assets", type=Path, required=True, help="Extracted assets directory")
    parser.add_argument("--patch-id", required=True, help="Bundled catalog patch ID")
    parser.add_argument("--bug-id", help="Tracker bug ID; inferred from BGP32 IDs when omitted")
    parser.add_argument("--cache", type=Path, required=True, help="Clean per-recipe cache directory")
    parser.add_argument("--work", type=Path, required=True, help="Preflight artifact directory")
    parser.add_argument("--report", type=Path, required=True, help="Markdown report path")
    parser.add_argument("--oracle-check", action="store_true",
                        help="Run sampler inputs on fixed vs fixed to verify deterministic adapter behavior")
    args = parser.parse_args()

    assets = args.assets.resolve()
    workflow = load_workflow(assets)
    bug_id = args.bug_id
    if not bug_id:
        parts = args.patch_id.split("/")
        bug_id = parts[1] if len(parts) == 4 and parts[0] == "BGP32" else args.patch_id

    import time
    started = time.perf_counter()
    case_id = "unresolved"
    status = "setup_failed"
    error = None
    try:
        case_ids = workflow.resolve_case_ids([args.patch_id])
        case_id = case_ids[0]
        result = workflow.prepare_cases(case_ids, args.work, args.cache)
        status = result[case_id]["status"]
        error = result[case_id].get("error")
    except Exception as exc:  # The report must survive setup/resolution failures.
        error = f"{type(exc).__name__}: {exc}"

    artifact_dir = args.work / case_id
    baseline = read_json(artifact_dir / "baseline.json")
    candidate_smoke = read_json(artifact_dir / "smoke.candidate.json")
    fixed_smoke = read_json(artifact_dir / "smoke.fixed.json")
    oracle = None
    if args.oracle_check and status == "ready":
        try:
            oracle = run_oracle_self_check(workflow, case_id, args.work, args.cache)
        except Exception as exc:
            oracle = {"passed": False, "checked": 0, "mismatches": [], "error": f"{type(exc).__name__}: {exc}"}
            error = error or oracle["error"]
    ready = write_report(
        args.report,
        bug_id,
        args.patch_id,
        case_id,
        status,
        baseline,
        candidate_smoke,
        fixed_smoke,
        error,
        time.perf_counter() - started,
        oracle=oracle,
    )
    print(json.dumps({
        "bug_id": bug_id,
        "patch_id": args.patch_id,
        "case_id": case_id,
        "status": "ready" if ready else "failed",
        "report": str(args.report),
    }))
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
