"""Run a wave of PatchVerifier recipe preflights in one Colab CPU session."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile


REMOTE_ROOT = "/content/patchverifier-recipe-wave"
# Preflight stays API-free: it validates checkout, baseline, and smoke runs.


def preflight():
    """Extract uploaded assets inside Colab and run prepare-only checks for each patch ID."""
    root = Path(REMOTE_ROOT)
    assets = root / "assets"
    with ZipFile(root / "assets.zip") as archive:
        if any(not (root / name).resolve().is_relative_to(root) for name in archive.namelist()):
            raise ValueError("Invalid assets archive path")
        archive.extractall(root)
    if shutil.which("uv") is None:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv==0.11.6"], check=True)
    spec = importlib.util.spec_from_file_location("patchverifier", assets / "workflow.py")
    workflow = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(workflow)
    requested = workflow.load(root / "patch-ids.json")
    summary = {}
    run_dir = root / "results"
    for position, patch_id in enumerate(requested, 1):
        case_dir = run_dir / str(position)
        try:
            case_id, = workflow.resolve_case_ids([patch_id])
            result = workflow.prepare_cases([case_id], case_dir, root / "cache")[case_id]
            record = {"case_id": case_id, **result}
            if record["status"] == "ready" and not all(
                (case_dir / case_id / f"smoke.{side}.json").is_file()
                for side in ("candidate", "fixed")
            ):
                record.update(status="missing_smoke", error="Recipe needs a smoke input.")
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as error:
            record = {"status": "failed", "error": str(error)[-2000:]}
        summary[patch_id] = record
        workflow.save(run_dir / "summary.json", summary)
        shutil.make_archive(str(root / "evidence"), "zip", run_dir)
        print(f"[{position}/{len(requested)}] {patch_id}: {record['status']}", flush=True)


def launch():
    """CLI entry point that provisions a Colab session, runs preflight, and collects evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patch_ids", nargs="+", help="One representative patch ID per recipe.")
    parser.add_argument("--assets", type=Path, required=True, help="Packaged assets ZIP to verify.")
    parser.add_argument("--out", type=Path, required=True, help="New directory for logs and evidence.")
    parser.add_argument("--session", required=True, help="Unique name for the new CPU session.")
    parser.add_argument("--colab", default="colab", help="Path to the official Colab CLI.")
    args = parser.parse_args()
    if len(set(args.patch_ids)) != len(args.patch_ids):
        parser.error("Patch IDs must be unique.")
    if not args.assets.is_file():
        parser.error(f"Missing assets ZIP: {args.assets}")
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = args.out / "patch-ids.json"
    manifest.write_text(json.dumps(args.patch_ids, indent=2) + "\n")
    (args.out / "assets-sha256.txt").write_text(hashlib.sha256(args.assets.read_bytes()).hexdigest() + "\n")

    def colab(action, *extra, check=True, timeout=300):
        return subprocess.run(
            [args.colab, action, "-s", args.session, *map(str, extra)],
            check=check,
            timeout=timeout,
        )

    colab("new")
    try:
        create = args.out / "create-work-area.py"
        create.write_text(f"from pathlib import Path\nPath({REMOTE_ROOT!r}).mkdir()\n")
        colab("exec", "-f", create)
        colab("upload", args.assets.resolve(), f"{REMOTE_ROOT}/assets.zip")
        colab("upload", manifest.resolve(), f"{REMOTE_ROOT}/patch-ids.json")
        source = args.out / "run-preflight.py"
        code = Path(__file__).read_text().split('\nif __name__ == "__main__":', 1)[0]
        source.write_text(code + "\npreflight()\n")
        try:
            timeout = max(1800, 1200 * len(args.patch_ids))
            run = colab("exec", "--timeout", timeout, "-f", source, check=False, timeout=timeout + 60)
        finally:
            colab("download", f"{REMOTE_ROOT}/evidence.zip", args.out / "evidence.zip", check=False)
        evidence = args.out / "evidence.zip"
        if not evidence.is_file():
            raise RuntimeError("Colab did not produce evidence.")
        with ZipFile(evidence) as archive:
            results = json.loads(archive.read("summary.json"))
        print(json.dumps(results, indent=2))
        if run.returncode or set(results) != set(args.patch_ids) or any(
            result["status"] != "ready" for result in results.values()
        ):
            return 1
    finally:
        colab("stop", check=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(launch())
