#!/usr/bin/env python3
"""Resolve abbreviated git commit SHAs in catalog/bugsinpy_manifest.json to 40-char hashes."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def resolve_repo_shas(repo_url, short_shas, cache_dir):
    """Clone a repository without blobs/checkouts and resolve abbreviated SHAs."""
    slug = repo_url.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git")
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    mirror = cache_dir / f"{slug}.git"
    if not mirror.exists():
        subprocess.run(
            ["git", "clone", "--bare", "--filter=blob:none", repo_url, str(mirror)],
            check=True,
            timeout=600,
        )
    resolved = {}
    for sha in sorted(set(short_shas)):
        out = subprocess.check_output(
            ["git", "-c", "safe.bareRepository=all", "rev-parse", "--verify", f"{sha}^{{commit}}"],
            cwd=mirror,
            text=True,
        ).strip()
        if len(out) != 40:
            raise RuntimeError(f"Expected 40-char SHA for {sha} in {repo_url}, got {out!r}")
        resolved[sha] = out
    return resolved


def resolve_manifest_shas(manifest, cache_dir):
    """Resolve all abbreviated buggy/fixed SHAs in-place and refresh summary counts."""
    needed_by_repo = {}
    for bug in manifest["bugs"]:
        for key in ("buggy_commit", "fixed_commit"):
            val = bug.get(key, "")
            if val and len(val) < 40:
                needed_by_repo.setdefault(bug["repository"], set()).add(val)

    sha_map = {}
    for repo_url, shas in sorted(needed_by_repo.items()):
        sha_map[repo_url] = resolve_repo_shas(repo_url, shas, cache_dir)

    updated = 0
    for bug in manifest["bugs"]:
        repo_map = sha_map.get(bug["repository"], {})
        changed = False
        for key in ("buggy_commit", "fixed_commit"):
            val = bug.get(key, "")
            if val in repo_map:
                bug[key] = repo_map[val]
                changed = True
        bug["short_sha"] = any(
            sha and len(sha) < 40
            for sha in (bug.get("buggy_commit", ""), bug.get("fixed_commit", ""))
        )
        if changed:
            updated += 1

    manifest["summary"]["short_sha_count"] = sum(b["short_sha"] for b in manifest["bugs"])
    manifest["summary"]["missing_commit_count"] = sum(
        not bug.get("buggy_commit") or not bug.get("fixed_commit")
        for bug in manifest["bugs"]
    )
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "catalog" / "bugsinpy_manifest.json")
    parser.add_argument("--cache", type=Path, default=None, help="Optional bare-clone cache directory")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.cache is not None:
        args.cache.mkdir(parents=True, exist_ok=True)
        updated = resolve_manifest_shas(manifest, args.cache)
    else:
        with TemporaryDirectory() as tmp:
            updated = resolve_manifest_shas(manifest, Path(tmp))

    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"updated_bugs": updated, "remaining_short_sha": manifest["summary"]["short_sha_count"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
