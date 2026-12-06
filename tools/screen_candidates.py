#!/usr/bin/env python3
"""Screen, deduplicate, and select up to N baseline-passing candidate patches for a bug."""

import argparse
import ast
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def load_workflow(assets=ROOT / "assets"):
    """Load assets/workflow.py without modifying sys.path."""
    module_path = Path(assets) / "workflow.py"
    spec = importlib.util.spec_from_file_location("patchverifier_workflow", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load workflow from {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def touched_files(patch_text):
    """Return ordered unique file paths touched by a unified git diff."""
    files = []
    for match in re.finditer(r"^\+\+\+ b/(.+)$", patch_text, re.M):
        path = match.group(1).strip()
        if path not in files:
            files.append(path)
    return files


def normalize_patch_text(patch_text):
    """Normalize git diff headers and hunk line numbers for syntactic deduplication."""
    kept = []
    for line in patch_text.splitlines():
        if line.startswith("index ") or line.startswith("similarity index"):
            continue
        if line.startswith("@@ "):
            kept.append("@@")
        else:
            kept.append(line.rstrip())
    return "\n".join(kept).strip()


def ast_patch_fingerprint(buggy_tree, patch_path):
    """Apply patch in a temporary copy, parse Python ASTs, and return a canonical SHA-256."""
    patch_text = Path(patch_path).read_text(encoding="utf-8", errors="replace")
    files = touched_files(patch_text)
    if not files:
        raise ValueError("Patch touches no files.")
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "tree"
        shutil.copytree(
            buggy_tree,
            scratch,
            symlinks=True,
            ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "build"),
        )
        subprocess.run(["git", "init", "-q", scratch], check=True)
        check = subprocess.run(
            ["git", "apply", "--check", str(Path(patch_path).resolve())],
            cwd=scratch,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        if check.returncode != 0:
            raise ValueError(f"Patch does not apply cleanly: {check.stdout.strip()}")
        subprocess.run(
            ["git", "apply", str(Path(patch_path).resolve())],
            cwd=scratch,
            check=True,
        )
        digest = hashlib.sha256()
        for rel in sorted(files):
            target = scratch / rel
            if not target.is_file():
                digest.update(f"{rel}:MISSING\n".encode())
                continue
            raw = target.read_text(encoding="utf-8", errors="replace")
            if rel.endswith(".py"):
                tree = ast.parse(raw, filename=rel)
                digest.update(f"{rel}:{ast.dump(tree, include_attributes=False)}\n".encode())
            else:
                digest.update(f"{rel}:{raw}\n".encode())
        return digest.hexdigest(), files


def select_distinct_candidates(patch_paths, buggy_tree, fixed_ast_fingerprint=None,
                               limit=5, baseline_fn=None):
    """Filter, deduplicate, and baseline-screen candidate patches up to `limit`."""
    seen_ast = set()
    seen_norm = set()
    selected = []
    rejected = []

    for patch_path in sorted(Path(p) for p in patch_paths):
        raw_text = patch_path.read_text(encoding="utf-8", errors="replace")
        norm_digest = hashlib.sha256(normalize_patch_text(raw_text).encode()).hexdigest()
        if norm_digest in seen_norm:
            rejected.append({"patch": patch_path.name, "reason": "duplicate_normalized_diff"})
            continue
        try:
            ast_digest, files = ast_patch_fingerprint(buggy_tree, patch_path)
        except (SyntaxError, ValueError, subprocess.SubprocessError) as error:
            rejected.append({"patch": patch_path.name, "reason": f"invalid_or_unapplicable: {error}"})
            continue
        if ast_digest in seen_ast:
            rejected.append({"patch": patch_path.name, "reason": "duplicate_ast"})
            continue

        baseline_passed = True
        baseline_detail = None
        if baseline_fn is not None:
            outcome = baseline_fn(patch_path)
            baseline_passed = bool(outcome.get("passed"))
            baseline_detail = outcome.get("error")
        if not baseline_passed:
            rejected.append({
                "patch": patch_path.name,
                "reason": "baseline_failed",
                "detail": baseline_detail,
            })
            continue

        seen_norm.add(norm_digest)
        seen_ast.add(ast_digest)
        selected.append({
            "patch": patch_path.name,
            "path": str(patch_path),
            "ast_sha256": ast_digest,
            "matches_developer_fix_ast": fixed_ast_fingerprint is not None and ast_digest == fixed_ast_fingerprint,
            "touched_files": files,
        })
        if len(selected) >= limit:
            break

    return {"selected": selected, "rejected": rejected}


def screen_case_patches(case_id, patches_dir, out_dir, cache_dir, limit=5, assets=ROOT / "assets"):
    """Screen all `.patch` files in `patches_dir` against a registered base case."""
    workflow = load_workflow(assets)
    spec, _ = workflow.case_assets(case_id)
    python, trees = workflow.prepare(case_id, cache_dir)

    fixed_diff = subprocess.run(
        ["git", "diff", spec["buggy"], spec["fixed"]],
        cwd=trees["fixed"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    fixed_ast = None
    if fixed_diff.returncode == 0 and fixed_diff.stdout.strip():
        with TemporaryDirectory() as tmp:
            fp_path = Path(tmp) / "fixed.patch"
            fp_path.write_text(fixed_diff.stdout, encoding="utf-8")
            try:
                fixed_ast, _ = ast_patch_fingerprint(trees["buggy"], fp_path)
            except (SyntaxError, ValueError, subprocess.SubprocessError):
                fixed_ast = None

    def run_baseline_for_patch(patch_path):
        with TemporaryDirectory() as tmp:
            cand_tree = Path(tmp) / "candidate"
            shutil.copytree(
                trees["buggy"],
                cand_tree,
                symlinks=True,
                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".hypothesis", "build"),
            )
            subprocess.run(["git", "apply", str(patch_path.resolve())], cwd=cand_tree, check=True)
            variant_spec = dict(spec)
            variant_spec.pop("reuse_base_case", None)
            outcome = workflow.baseline(variant_spec, python, {**trees, "candidate": cand_tree})
            return {"passed": outcome["passed"]}

    patch_files = sorted(Path(patches_dir).glob("*.patch"))
    report = select_distinct_candidates(
        patch_files,
        trees["buggy"],
        fixed_ast_fingerprint=fixed_ast,
        limit=limit,
        baseline_fn=run_baseline_for_patch,
    )
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, item in enumerate(report["selected"], 1):
        dest = out_dir / f"candidate_{idx}.patch"
        shutil.copyfile(item["path"], dest)
        item["bundled_as"] = dest.name
    manifest = {"case_id": case_id, "limit": limit, **report}
    (out_dir / "screening.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id", required=True, help="Registered base case ID in assets/cases.json")
    parser.add_argument("--patches-dir", type=Path, required=True, help="Directory of .patch candidate files")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for selected patches and report")
    parser.add_argument("--cache", type=Path, required=True, help="Workflow checkout/venv cache directory")
    parser.add_argument("--limit", type=int, default=5, help="Maximum distinct passing candidates to select")
    args = parser.parse_args()

    manifest = screen_case_patches(args.case_id, args.patches_dir, args.out, args.cache, limit=args.limit)
    print(json.dumps({"case_id": args.case_id, "selected": len(manifest["selected"]), "rejected": len(manifest["rejected"])}))
    return 0 if manifest["selected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
