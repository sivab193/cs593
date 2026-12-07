#!/usr/bin/env python3
"""Parse soarsmu/BugsInPy metadata into a PatchVerifier manifest and triage CSV."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TIER_BY_PROJECT = {
    "pandas": "tier2_compiled",
    "matplotlib": "tier2_compiled",
    "spacy": "tier2_compiled",
    "keras": "tier3_legacy_infra",
    "ansible": "tier3_legacy_infra",
    "youtube-dl": "tier1b_network_triage",
}

RUNNER_MAP = {
    "pytest": "pytest",
    "py.test": "pytest",
    "unittest": "unittest",
    "tox": "pytest",
}


def parse_kv_file(path):
    """Parse KEY=\"VALUE\" lines from BugsInPy project.info or bug.info."""
    text = path.read_text(encoding="utf-8", errors="replace")
    return dict(re.findall(r'^([A-Za-z0-9_]+)="([^"]*)"', text, re.M))


def parse_run_test(text):
    """Extract normalized runner and test target lines from run_test.sh."""
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    runner = "unknown"
    targets = []
    for line in lines:
        tokens = line.split()
        if not tokens:
            continue
        if "unittest" in tokens:
            runner = "unittest"
            for tok in reversed(tokens):
                if not tok.startswith("-"):
                    targets.append(tok)
                    break
        elif any(tok in ("pytest", "py.test", "tox") for tok in tokens) or "pytest" in line:
            runner = "pytest"
            for tok in tokens:
                if tok in ("python", "python3", "-m", "pytest", "py.test", "tox", "-q", "-s", "-v"):
                    continue
                if tok.startswith("-"):
                    continue
                targets.append(tok)
    return runner, targets, lines


def parse_touched_files(patch_text):
    """Return unique file paths touched by a unified git diff."""
    files = []
    for match in re.finditer(r"^\+\+\+ b/(.+)$", patch_text, re.M):
        path = match.group(1).strip()
        if path not in files:
            files.append(path)
    return files


def repo_name(url):
    """Normalize a GitHub repository URL to its lowercase repository name."""
    cleaned = url.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    return cleaned.split("/")[-1].lower()


def load_existing_cases(cases_path):
    """Index existing PatchVerifier recipes by repo name and commit pair."""
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    by_commits = {}
    for case_id, spec in cases.items():
        name = repo_name(spec["repository"])
        by_commits.setdefault((name, spec["buggy"], spec["fixed"]), []).append(case_id)
    return cases, by_commits


def load_tracker_status(tracker_path):
    """Read existing tracker_updates.csv statuses keyed by lowercase bug ID."""
    if not tracker_path.is_file():
        return {}
    with tracker_path.open(encoding="utf-8", newline="") as handle:
        return {
            row["Bug ID"].strip().lower(): row
            for row in csv.DictReader(handle)
            if row.get("Bug ID")
        }


def build_manifest(bugsinpy_dir, cases_path=ROOT / "assets" / "cases.json",
                   tracker_path=ROOT / "tracker_updates.csv", target_patches=5):
    """Scan BugsInPy projects and return structured records for every numeric bug."""
    projects_dir = Path(bugsinpy_dir) / "projects"
    if not projects_dir.is_dir():
        raise FileNotFoundError(f"Expected BugsInPy projects directory at {projects_dir}")

    _, cases_by_commits = load_existing_cases(cases_path)
    tracker = load_tracker_status(tracker_path)
    records = []

    for project_dir in sorted(p for p in projects_dir.iterdir() if p.is_dir()):
        project_info = parse_kv_file(project_dir / "project.info")
        repo_url = project_info.get("github_url", "")
        name = repo_name(repo_url)
        bugs_dir = project_dir / "bugs"
        if not bugs_dir.is_dir():
            continue

        bug_dirs = sorted(
            (b for b in bugs_dir.iterdir() if b.is_dir() and b.name.isdigit()),
            key=lambda b: int(b.name),
        )
        for bug_dir in bug_dirs:
            bug_num = int(bug_dir.name)
            bug_id = f"{project_dir.name}-{bug_num}"
            info = parse_kv_file(bug_dir / "bug.info")
            buggy_sha = info.get("buggy_commit_id", "")
            fixed_sha = info.get("fixed_commit_id", "")
            run_test_raw = (bug_dir / "run_test.sh").read_text(encoding="utf-8", errors="replace")
            runner, targets, run_lines = parse_run_test(run_test_raw)
            patch_raw = (bug_dir / "bug_patch.txt").read_text(encoding="utf-8", errors="replace")
            touched = parse_touched_files(patch_raw)

            matched_cases = []
            if buggy_sha and fixed_sha:
                for (c_name, c_buggy, c_fixed), c_ids in cases_by_commits.items():
                    if c_name == name and c_buggy.startswith(buggy_sha) and c_fixed.startswith(fixed_sha):
                        matched_cases.extend(c_ids)

            tracker_row = tracker.get(bug_id.lower())
            if matched_cases:
                recipe_status = "ready_in_cases"
            elif tracker_row and tracker_row.get("Recipe status", "").strip().lower() == "blocked":
                recipe_status = "blocked_in_tracker"
            else:
                recipe_status = "needs_recipe"

            records.append({
                "bug_id": bug_id,
                "project": project_dir.name,
                "bug_number": bug_num,
                "tier": TIER_BY_PROJECT.get(project_dir.name.lower(), "tier1_pure_python"),
                "repository": repo_url,
                "python_version": info.get("python_version", ""),
                "buggy_commit": buggy_sha,
                "fixed_commit": fixed_sha,
                "short_sha": any(sha and len(sha) < 40 for sha in (buggy_sha, fixed_sha)),
                "test_file": info.get("test_file", ""),
                "test_runner": runner,
                "test_targets": targets,
                "run_test_commands": run_lines,
                "has_setup_sh": (bug_dir / "setup.sh").is_file(),
                "has_requirements": (bug_dir / "requirements.txt").is_file(),
                "touched_files": touched,
                "multi_file": len(touched) > 1,
                "empty_patch": len(touched) == 0,
                "recipe_status": recipe_status,
                "existing_case_ids": sorted(matched_cases),
                "tracker_stage": tracker_row.get("Intake stage", "") if tracker_row else "",
                "target_patches": target_patches,
            })

    summary = {
        "total_bugs": len(records),
        "projects": len({r["project"] for r in records}),
        "by_tier": dict(Counter(r["tier"] for r in records)),
        "by_recipe_status": dict(Counter(r["recipe_status"] for r in records)),
        "short_sha_count": sum(r["short_sha"] for r in records),
        "missing_commit_count": sum(
            not r["buggy_commit"] or not r["fixed_commit"] for r in records
        ),
        "multi_file_count": sum(r["multi_file"] for r in records),
        "empty_patch_count": sum(r["empty_patch"] for r in records),
        "has_setup_sh_count": sum(r["has_setup_sh"] for r in records),
    }
    return {"summary": summary, "bugs": records}


def write_outputs(manifest, json_path, csv_path, assignments_path=None):
    """Write the manifest, triage CSV, and optional balanced work queue."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "bug_id", "project", "bug_number", "tier", "python_version",
        "test_runner", "short_sha", "multi_file", "empty_patch",
        "has_setup_sh", "recipe_status", "existing_case_ids",
        "target_patches", "touched_files",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in manifest["bugs"]:
            writer.writerow({
                **{k: row[k] for k in fieldnames if k not in ("existing_case_ids", "touched_files")},
                "existing_case_ids": ";".join(row["existing_case_ids"]),
                "touched_files": ";".join(row["touched_files"]),
            })

    if assignments_path is not None:
        assignments_path.parent.mkdir(parents=True, exist_ok=True)
        pending = sorted(
            (row for row in manifest["bugs"] if row["recipe_status"] != "ready_in_cases"),
            key=lambda row: row["bug_id"],
        )
        with assignments_path.open("w", encoding="utf-8", newline="") as handle:
            fields = ["bug_id", "project", "recipe_status", "owner"]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            for index, row in enumerate(pending):
                writer.writerow({
                    "bug_id": row["bug_id"],
                    "project": row["project"],
                    "recipe_status": row["recipe_status"],
                    "owner": f"Person {index % 4 + 1}",
                })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bugsinpy-dir", type=Path, required=True, help="Path to local soarsmu/BugsInPy checkout")
    parser.add_argument("--manifest", type=Path, default=ROOT / "catalog" / "bugsinpy_manifest.json")
    parser.add_argument("--csv", type=Path, default=ROOT / "catalog" / "bugsinpy_triage.csv")
    parser.add_argument(
        "--assignments", type=Path,
        default=ROOT / "catalog" / "bugsinpy_assignments.csv",
        help="Balanced four-person queue for bugs not already supported in cases.json",
    )
    parser.add_argument("--target-patches", type=int, default=5)
    args = parser.parse_args()

    manifest = build_manifest(args.bugsinpy_dir, target_patches=args.target_patches)
    write_outputs(manifest, args.manifest, args.csv, args.assignments)
    print(json.dumps(manifest["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
