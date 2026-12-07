"""Unit tests for BugsInPy expansion base setup and workflow extensions."""

import importlib.util
import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


workflow = load_module("patchverifier_workflow", ROOT / "assets" / "workflow.py")
importer = load_module("import_bugsinpy", ROOT / "tools" / "import_bugsinpy.py")
screener = load_module("screen_candidates", ROOT / "tools" / "screen_candidates.py")
sha_resolver = load_module("resolve_shas", ROOT / "tools" / "resolve_shas.py")


def make_git_repo(repo_dir, files):
    repo_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", repo_dir], check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo_dir, check=True)
    for rel, content in files.items():
        path = repo_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=repo_dir, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo_dir, check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_dir, text=True).strip()


def make_patch(repo_dir, updates):
    for rel, content in updates.items():
        path = repo_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    diff = subprocess.check_output(["git", "diff"], cwd=repo_dir, text=True)
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=repo_dir, check=True)
    return diff


class ExpansionToolsTest(unittest.TestCase):
    def test_sha_resolver_expands_abbreviated_commit_from_local_repository(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repository = root / "repository"
            full_sha = make_git_repo(repository, {"module.py": "value = 1\n"})
            resolved = sha_resolver.resolve_repo_shas(
                str(repository), [full_sha[:8]], root / "mirrors"
            )
            self.assertEqual(resolved[full_sha[:8]], full_sha)

    def test_prompt_supports_multiple_source_excerpts(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            folder = tmp_path / "case"
            folder.mkdir()
            (folder / "description.txt").write_text("Check helper_a and helper_b.", encoding="utf-8")
            buggy = tmp_path / "buggy"
            fixed = tmp_path / "fixed"
            (buggy / "pkg").mkdir(parents=True)
            (fixed / "tests").mkdir(parents=True)
            (buggy / "pkg" / "a.py").write_text("def helper_a(x):\n    return x + 1\n", encoding="utf-8")
            (buggy / "pkg" / "b.py").write_text("def helper_b(y):\n    return y * 2\n", encoding="utf-8")
            (fixed / "tests" / "test_pkg.py").write_text("def test_both():\n    assert True\n", encoding="utf-8")
            spec = {
                "prompt_source_excerpts": [
                    {"file": "pkg/a.py", "marker": "def helper_a("},
                    {"file": "pkg/b.py", "marker": "def helper_b("},
                ],
                "test_file": "tests/test_pkg.py",
                "bug_test": "tests/test_pkg.py::test_both",
            }
            text = workflow.prompt(folder, "blind", spec=spec, trees={"buggy": buggy, "fixed": fixed})
            self.assertIn("# --- pkg/a.py ---", text)
            self.assertIn("def helper_a(x):", text)
            self.assertIn("# --- pkg/b.py ---", text)
            self.assertIn("def helper_b(y):", text)
            self.assertIn("def test_both():", text)

    def test_prepare_variant_multifile_and_build_guard(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            base_id = "test-multifile-base"
            variant_id = "test-multifile-variant"
            bad_id = "test-multifile-bad"
            repo = tmp_path / "repo"
            sha = make_git_repo(repo, {
                "pkg/a.py": "def fa():\n    return 1\n",
                "pkg/b.py": "def fb():\n    return 2\n",
                "setup.py": "from setuptools import setup\n",
            })
            multi_patch = make_patch(repo, {
                "pkg/a.py": "def fa():\n    return 10\n",
                "pkg/b.py": "def fb():\n    return 20\n",
            })
            bad_patch = make_patch(repo, {
                "setup.py": "from setuptools import setup\n# modified\n",
            })

            cache = tmp_path / "cache"
            base_work = cache / f"{base_id}-stub"
            buggy_tree = base_work / "buggy"
            fixed_tree = base_work / "fixed"
            cand_tree = base_work / "candidate"
            for t in (buggy_tree, fixed_tree, cand_tree):
                make_git_repo(t, {
                    "pkg/a.py": "def fa():\n    return 1\n",
                    "pkg/b.py": "def fb():\n    return 2\n",
                    "setup.py": "from setuptools import setup\n",
                })
            fake_python = base_work / "venv" / "bin" / "python"
            fake_python.parent.mkdir(parents=True, exist_ok=True)
            fake_python.write_text("", encoding="utf-8")

            var_dir = tmp_path / "var_dir"
            var_dir.mkdir()
            (var_dir / "candidate.patch").write_text(multi_patch, encoding="utf-8")
            bad_dir = tmp_path / "bad_dir"
            bad_dir.mkdir()
            (bad_dir / "candidate.patch").write_text(bad_patch, encoding="utf-8")

            orig_prepare = workflow.prepare
            orig_case_assets = workflow.case_assets
            try:
                base_spec = {"prompt_source_file": "pkg/a.py", "buggy": sha, "fixed": sha}
                var_spec = {"reuse_base_case": base_id}
                bad_spec = {"reuse_base_case": base_id}
                workflow.prepare = lambda cid, c: (
                    fake_python,
                    {"buggy": buggy_tree, "candidate": cand_tree, "fixed": fixed_tree},
                )
                workflow.case_assets = lambda cid: {
                    base_id: (base_spec, tmp_path),
                    variant_id: (var_spec, var_dir),
                    bad_id: (bad_spec, bad_dir),
                }[cid]

                py_out, trees = workflow.prepare_variant(variant_id, var_spec, var_dir, cache)
                self.assertEqual(py_out, fake_python)
                self.assertIn("return 10", (trees["candidate"] / "pkg" / "a.py").read_text())
                self.assertIn("return 20", (trees["candidate"] / "pkg" / "b.py").read_text())

                with self.assertRaises(ValueError):
                    workflow.prepare_variant(bad_id, bad_spec, bad_dir, cache)
            finally:
                workflow.prepare = orig_prepare
                workflow.case_assets = orig_case_assets

    def test_import_bugsinpy_parses_metadata_and_skips_non_numeric(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bip = tmp_path / "BugsInPy"
            proj = bip / "projects" / "demo"
            (proj / "bugs" / "1").mkdir(parents=True)
            (proj / "bugs" / "~$Bugs info.xlsx").write_text("junk", encoding="utf-8")
            (proj / "project.info").write_text('github_url="https://github.com/org/demo"\n', encoding="utf-8")
            (proj / "bugs" / "1" / "bug.info").write_text(
                'python_version="3.8.3"\n'
                'buggy_commit_id="1234567"\n'
                'fixed_commit_id="' + ("a" * 40) + '"\n'
                'test_file="tests/test_demo.py"\n',
                encoding="utf-8",
            )
            (proj / "bugs" / "1" / "run_test.sh").write_text(
                "py.test tests/test_demo.py::test_one\n", encoding="utf-8"
            )
            (proj / "bugs" / "1" / "bug_patch.txt").write_text(
                "+++ b/demo/a.py\n@@ -1 +1 @@\n-x\n+y\n+++ b/demo/b.py\n@@ -1 +1 @@\n-a\n+b\n",
                encoding="utf-8",
            )
            cases_file = tmp_path / "cases.json"
            cases_file.write_text(json.dumps({
                "demo-1-recipe": {
                    "repository": "https://github.com/renamed-org/demo.git",
                    "buggy": "1234567" + ("0" * 33),
                    "fixed": "a" * 40,
                }
            }), encoding="utf-8")
            tracker_file = tmp_path / "tracker.csv"
            tracker_file.write_text("Bug ID,Selected?,Recipe status,Intake stage\n", encoding="utf-8")

            manifest = importer.build_manifest(bip, cases_path=cases_file, tracker_path=tracker_file)
            self.assertEqual(manifest["summary"]["total_bugs"], 1)
            bug = manifest["bugs"][0]
            self.assertEqual(bug["bug_id"], "demo-1")
            self.assertEqual(bug["recipe_status"], "ready_in_cases")
            self.assertEqual(bug["existing_case_ids"], ["demo-1-recipe"])
            self.assertEqual(bug["test_runner"], "pytest")
            self.assertEqual(bug["test_targets"], ["tests/test_demo.py::test_one"])
            self.assertTrue(bug["short_sha"])
            self.assertEqual(manifest["summary"]["missing_commit_count"], 0)
            self.assertTrue(bug["multi_file"])
            self.assertEqual(bug["touched_files"], ["demo/a.py", "demo/b.py"])
            self.assertEqual(bug["target_patches"], 5)

    def test_missing_revision_is_not_counted_as_short_sha_and_queue_is_balanced(self):
        manifest = {
            "summary": {},
            "bugs": [
                {
                    "bug_id": f"demo-{index}",
                    "project": "demo",
                    "bug_number": index,
                    "tier": "tier1_pure_python",
                    "python_version": "3.8.3",
                    "test_runner": "pytest",
                    "repository": "https://github.com/org/demo",
                    "buggy_commit": "a" * 40,
                    "fixed_commit": "",
                    "short_sha": True,
                    "multi_file": False,
                    "empty_patch": False,
                    "has_setup_sh": False,
                    "recipe_status": "needs_recipe",
                    "existing_case_ids": [],
                    "target_patches": 5,
                    "touched_files": [],
                }
                for index in range(5)
            ],
        }
        sha_resolver.resolve_manifest_shas(manifest, Path("/unused"))
        self.assertEqual(manifest["summary"]["short_sha_count"], 0)
        self.assertEqual(manifest["summary"]["missing_commit_count"], 5)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "assignments.csv"
            importer.write_outputs(manifest, Path(tmp) / "manifest.json", Path(tmp) / "triage.csv", path)
            with path.open(encoding="utf-8", newline="") as handle:
                counts = {}
                for row in csv.DictReader(handle):
                    counts[row["owner"]] = counts.get(row["owner"], 0) + 1
            self.assertEqual(sorted(counts.values()), [1, 1, 1, 2])

    def test_screen_candidates_deduplicates_ast_and_respects_limit(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            make_git_repo(repo, {"mod.py": "def f(x):\n    return x\n"})

            p1 = tmp_path / "p1.patch"
            p2 = tmp_path / "p2.patch"
            p3 = tmp_path / "p3.patch"
            p4 = tmp_path / "p4.patch"
            p1.write_text(make_patch(repo, {"mod.py": "def f(x):\n    return x + 1\n"}), encoding="utf-8")
            # Comment-only variant produces the exact same AST as p1.
            p2.write_text(make_patch(repo, {"mod.py": "def f(x):\n    # equivalent AST\n    return x + 1\n"}), encoding="utf-8")
            p3.write_text(make_patch(repo, {"mod.py": "def f(x):\n    return x + 2\n"}), encoding="utf-8")
            p4.write_text(make_patch(repo, {"mod.py": "def f(x):\n    return (\n"}), encoding="utf-8")

            fixed_ast, _ = screener.ast_patch_fingerprint(repo, p3)
            result = screener.select_distinct_candidates(
                [p1, p2, p3, p4],
                repo,
                fixed_ast_fingerprint=fixed_ast,
                limit=5,
                baseline_fn=lambda path: {"passed": True},
            )
            self.assertEqual(len(result["selected"]), 2)
            self.assertEqual(result["selected"][0]["patch"], "p1.patch")
            self.assertFalse(result["selected"][0]["matches_developer_fix_ast"])
            self.assertEqual(result["selected"][1]["patch"], "p3.patch")
            self.assertTrue(result["selected"][1]["matches_developer_fix_ast"])
            reasons = {row["patch"]: row["reason"] for row in result["rejected"]}
            self.assertEqual(reasons["p2.patch"], "duplicate_ast")
            self.assertTrue(reasons["p4.patch"].startswith("invalid_or_unapplicable:"))


if __name__ == "__main__":
    unittest.main()
