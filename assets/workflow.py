"""Shared PatchVerifier runner. The notebook is its interactive front end."""
import ast
import csv
import hashlib
import importlib.util
import json
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parent
CASES = json.loads((ASSETS / "cases.json").read_text())
CONDITIONS = ("blind", "aware", "random")
BUDGET = 5
VERSION = "3"
# Keep the replay model explicit so archived runs remain interpretable.
REPLAY_MODEL = "GPT-6.1 Sol Light (midpoint chat)"
ENDPOINTS = {
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "rcac": "https://genai.rcac.purdue.edu/api/chat/completions",
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
}


_catalog_spec = importlib.util.spec_from_file_location("patchverifier_catalog", ASSETS / "catalog.py")
catalog = importlib.util.module_from_spec(_catalog_spec)
_catalog_spec.loader.exec_module(catalog)


def resolve_case_ids(patch_ids):
    """Resolve each catalog or case patch ID into a runnable case ID."""
    return [catalog.resolve(patch_id, CASES) for patch_id in patch_ids]


def prepare_cases(case_ids, directory, cache):
    """Prepare checkouts, run baseline gates, and execute smoke inputs for each case."""
    directory = Path(directory)
    report = {}
    for case_id in case_ids:
        try:
            python, trees = prepare(case_id, cache)
            outcome = baseline(CASES[case_id], python, trees)
            save(directory / case_id / "baseline.json", outcome)
            if not outcome["passed"]:
                report[case_id] = {"status": "baseline_failed"}
                continue
            spec, folder = case_assets(case_id)
            smoke = spec.get("smoke_input", {
                "scrapy-host-v1": "https://example.com/patchverifier",
                "formatting-review-v1": "def sample():\n    # A comment\n    return 1\n",
                "git-suggestion-review-v1": '["git push --quiet", "origin", "feature"]',
            }.get(spec["policy"]))
            if smoke is not None:
                scratch = directory / case_id
                inputs = (scratch / "smoke.inputs.json").resolve()
                save(inputs, [smoke])
                for side in ("candidate", "fixed"):
                    rows = execute(folder, python, trees[side], inputs, scratch / f"smoke.{side}.json",
                                   spec.get("environment"))
                    if len(rows) != 1 or rows[0]["status"] != "returned":
                        raise ValueError(f"{side} did not return an outcome for the smoke input.")
            report[case_id] = {"status": "ready"}
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            report[case_id] = {"status": "setup_failed", "error": str(error)[-1500:]}
    save(directory / "preflight.json", report)
    return report


def case_assets(case_id):
    """Return the case specification dict and its asset folder path."""
    spec = CASES[case_id]
    return spec, ASSETS / spec["directory"]


def save(path, value):
    """Atomically write `value` as formatted JSON to `path`."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def load(path):
    """Read and parse a JSON file from `path`."""
    return json.loads(Path(path).read_text())


def source_excerpt(path, match):
    """Extract the shortest function definition in `path` containing `match`."""
    source = path.read_text()
    functions = [
        ast.get_source_segment(source, node)
        for node in ast.walk(ast.parse(source))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    matching = [function for function in functions if function and match in function]
    if not matching:
        raise ValueError(f"Could not find the requested prompt excerpt in {path}.")
    return min(matching, key=len)


def prompt(folder, condition, spec=None, trees=None):
    """Assemble the LLM generation prompt for the given case folder and condition."""
    context = (folder / "description.txt").read_text().strip()
    if spec and "prompt_source_excerpts" in spec:
        parts = []
        for entry in spec["prompt_source_excerpts"]:
            excerpt = source_excerpt(trees["buggy"] / entry["file"], entry["marker"])
            parts.append(f"# --- {entry['file']} ---\n{excerpt}")
        original = "\n\n".join(parts)
        test_path = trees["fixed"] / spec["test_file"]
        if spec["bug_test"] == spec["test_file"]:
            tests = test_path.read_text().strip()
        else:
            test_name = spec["bug_test"].rsplit("::", 1)[-1].rsplit(".", 1)[-1]
            tests = source_excerpt(test_path, "def " + test_name + "(")
    elif spec and "prompt_source_file" in spec:
        original = source_excerpt(trees["buggy"] / spec["prompt_source_file"], spec["prompt_source_marker"])
        test_path = trees["fixed"] / spec["test_file"]
        if spec["bug_test"] == spec["test_file"]:
            tests = test_path.read_text().strip()
        else:
            test_name = spec["bug_test"].rsplit("::", 1)[-1].rsplit(".", 1)[-1]
            tests = source_excerpt(test_path, "def " + test_name + "(")
    else:
        original = (folder / "original.py.txt").read_text().strip()
        tests = (folder / "existing-tests.py.txt").read_text().strip()
    instructions = (ASSETS / "generator_prompt.txt").read_text().strip().format(budget=BUDGET)
    shared = (
        f"{instructions}\n\nCase description and interface:\n{context}\n\n"
        f"Original code excerpt:\n{original}\n\nExisting tests:\n{tests}"
    )
    if condition == "aware":
        return shared + "\n\nCandidate diff:\n" + (folder / "candidate.patch").read_text()
    return shared


def parse_inputs(content):
    content = content.strip()
    if content.startswith("```") and content.endswith("```") and "\n" in content:
        content = content.split("\n", 1)[1][:-3].strip()
    value = json.loads(content)
    if not isinstance(value, list) or len(value) > BUDGET:
        raise ValueError(f"Expected a JSON array with at most {BUDGET} entries")
    return value


def parse_generated_tests(content):
    content = content.strip()
    if content.startswith("```") and content.endswith("```") and "\n" in content:
        content = content.split("\n", 1)[1][:-3].strip()
    obj = json.loads(content)
    if not isinstance(obj, dict) or "tests" not in obj:
        raise ValueError("Expected a JSON object with a tests array.")
    tests = obj["tests"]
    if not isinstance(tests, list) or len(tests) > BUDGET:
        raise ValueError(f"Expected at most {BUDGET} tests.")
    for test in tests:
        if not isinstance(test, dict) or not all(field in test for field in ("input", "category", "rationale")):
            raise ValueError("Each test must include input, category, and rationale.")
    return [test["input"] for test in tests]


def api_call(provider, model, message, key):
    if provider == "openrouter" and not model.endswith(":free"):
        raise ValueError("Choose a specific OpenRouter :free model; avoid automatic routing.")
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": message}],
        "max_completion_tokens": 2048,
        "temperature": 0.2,
    }
    if provider == "groq":
        from groq import APIStatusError, Groq

        if model.startswith("openai/gpt-oss-"):
            payload["reasoning_effort"] = "low"
        started = time.perf_counter()
        try:
            with Groq(api_key=key, timeout=90.0, max_retries=2) as client:
                raw = client.chat.completions.create(**payload).model_dump(mode="json")
        except APIStatusError as error:
            if error.status_code == 403 and "1010" in error.response.text:
                raise RuntimeError(
                    "Groq denied this Colab request (HTTP 403 / Cloudflare 1010). "
                    "Try the supported OpenRouter provider with a specific :free model, "
                    "or ask Groq support about access from this runtime."
                ) from None
            raise RuntimeError(f"Groq API HTTP {error.status_code}: {str(error)[:300]}") from None
        return payload, raw, time.perf_counter() - started, None

    payload["max_tokens"] = payload.pop("max_completion_tokens")
    if provider == "openrouter":
        payload["provider"] = {"allow_fallbacks": False}
    elif provider == "rcac":
        payload.update({"temperature": 0.0, "stream": False})
        if model == "qwen3.8:27b":
            payload["chat_template_kwargs"] = {"enable_thinking": False}
            payload["max_tokens"] = 8192
            fields = ("input", "category", "rationale")
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "patchverifier_tests",
                    "schema": {
                        "type": "object",
                        "required": ["tests"],
                        "properties": {
                            "tests": {
                                "type": "array",
                                "maxItems": BUDGET,
                                "items": {
                                    "type": "object",
                                    "required": list(fields),
                                    "properties": {field: {"type": "string"} for field in fields},
                                },
                            },
                        },
                    },
                },
            }
    request = Request(
        ENDPOINTS[provider],
        data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    started = time.perf_counter()
    for attempt in range(3):
        try:
            with urlopen(request, timeout=90) as response:
                raw = json.load(response)
            if provider == "rcac" and raw is None:
                if attempt < 2:
                    time.sleep(5 * (2 ** attempt))
                    continue
                raise RuntimeError("rcac API HTTP 429: empty response after backoff")
            return payload, raw, time.perf_counter() - started, attempt + 1
        except HTTPError as error:
            retry_after = error.headers.get("Retry-After", "")
            if error.code in (429, 502, 503, 504) and attempt < 2:
                seconds = int(retry_after) if retry_after.isdigit() else 5 * (2 ** attempt)
                if seconds <= 30:
                    time.sleep(seconds)
                    continue
            detail = error.read().decode(errors="replace")[:300]
            raise RuntimeError(f"{provider} API HTTP {error.code}: {detail}") from None


def command(args, cwd=None, timeout=180, check=True, merge_stderr=True, env=None):
    result = subprocess.run(
        [str(arg) for arg in args], cwd=cwd, text=True, timeout=timeout,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merge_stderr else subprocess.PIPE,
        env={**os.environ, **env} if env else None,
    )
    if check and result.returncode:
        logs = result.stdout + (result.stderr or "")
        raise RuntimeError(f"{args[0]} exited with {result.returncode}\n{logs[-4000:]}")
    return result


def prepare(case_id, cache):
    spec, folder = case_assets(case_id)
    if spec.get("reuse_base_case"):
        return prepare_variant(case_id, spec, folder, cache)
    fingerprint = hashlib.sha256(
        json.dumps(spec, sort_keys=True).encode()
        + (folder / "candidate.patch").read_bytes()
        + (folder / "requirements.lock").read_bytes()
    ).hexdigest()[:12]
    work = Path(cache).resolve() / f"{case_id}-{fingerprint}"
    work.mkdir(parents=True, exist_ok=True)
    python = work / "venv" / "bin" / "python"
    checkouts = {name: work / name for name in ("buggy", "candidate", "fixed")}
    ready = work / "READY"
    if ready.exists():
        return python, checkouts
    if any(path.exists() for path in checkouts.values()):
        raise RuntimeError(f"An earlier setup was interrupted. Choose a new cache folder (current: {cache}).")
    if spec.get("python_bootstrap"):
        interpreter = Path(cache).resolve() / ("python-" + spec["python"]) / "bin" / "python"
        if not interpreter.is_file():
            command([sys.executable, folder / spec["python_bootstrap"], interpreter.parent.parent], timeout=600)
        command(["uv", "--no-config", "venv", "--no-managed-python", "--python", interpreter,
                 work / "venv"], timeout=300)
    else:
        command(["uv", "--no-config", "venv", "--managed-python", "--python", spec["python"], work / "venv"], timeout=300)
    command(["uv", "--no-config", "pip", "sync", "--python", python, folder / "requirements.lock"], timeout=300)
    for name, checkout in checkouts.items():
        revision = spec["fixed"] if name == "fixed" else spec["buggy"]
        command(["git", "init", "-q", checkout])
        command(["git", "fetch", "-q", "--depth=1", spec["repository"], revision], cwd=checkout, timeout=300)
        command(["git", "checkout", "-q", "--detach", "FETCH_HEAD"], cwd=checkout)
        actual = command(["git", "rev-parse", "HEAD"], cwd=checkout).stdout.strip()
        if actual != revision:
            raise RuntimeError(f"Expected revision {revision}, got {actual}")
    for checkout in checkouts.values():
        for filename in spec.get("touch_files", []):
            (checkout / filename).touch()
    for name in ("buggy", "candidate"):
        for test_file in spec.get("test_files", [spec["test_file"]]):
            destination = checkouts[name] / test_file
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes((checkouts["fixed"] / test_file).read_bytes())
    if spec.get("function_patch_target"):
        target = checkouts["candidate"] / spec["function_patch_target"]
        raw = (folder / "candidate.patch").read_text()
        target.write_text(catalog.apply_function_patch(target.read_text(), raw))
        diff = command(["git", "diff", "--", spec["function_patch_target"]], cwd=checkouts["candidate"])
        if not diff.stdout:
            raise ValueError("The applied patch produced no change.")
    else:
        command(["git", "apply", "--check", folder / "candidate.patch"], cwd=checkouts["candidate"])
        command(["git", "apply", folder / "candidate.patch"], cwd=checkouts["candidate"])
    build_trees(spec, python, checkouts)
    ready.touch()
    return python, checkouts


def prepare_variant(case_id, spec, folder, cache):
    """Apply a Python-only variant to an isolated copy of the pinned buggy checkout."""
    base_id = spec["reuse_base_case"]
    base, _ = case_assets(base_id)
    python, trees = prepare(base_id, cache)
    patch = folder / "candidate.patch"
    digest = hashlib.sha256(patch.read_bytes()).hexdigest()[:12]
    candidate = python.parent.parent.parent / f"{case_id}-{digest}"
    marker = candidate.with_suffix(".ready")
    if not marker.is_file():
        if candidate.exists():
            raise RuntimeError(f"Earlier variant setup was interrupted. Choose a fresh cache: {candidate}")
        shutil.copytree(trees["buggy"], candidate, symlinks=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".hypothesis", "build"))
        stats = command(["git", "apply", "--numstat", patch], cwd=candidate).stdout.splitlines()
        changed = [line.split("\t")[-1] for line in stats if line.strip()]
        allowed = spec.get("allowed_patch_targets")
        if (not changed
                or any(not path.endswith(".py") or Path(path).name in BUILD_CONFIG for path in changed)
                or (allowed is not None and not set(changed).issubset(allowed))):
            raise ValueError("Variant must change only allowed Python source files.")
        command(["git", "apply", "--check", patch], cwd=candidate)
        command(["git", "apply", patch], cwd=candidate)
        marker.touch()
    return python, {**trees, "candidate": candidate}


BUILD_INPUTS = {".pyx", ".pxd", ".pxi", ".c", ".cc", ".cpp", ".h", ".hpp", ".f", ".f90"}
BUILD_CONFIG = {"setup.py", "setup.cfg", "Makefile", "meson.build", "CMakeLists.txt", "pyproject.toml"}


def build_trees(spec, python, checkouts):
    """Run the recipe's native build commands for each checkout."""
    commands = spec.get("build_commands", [])
    if not commands:
        return
    timeout = spec.get("build_timeout", 900)

    def run(cwd):
        for args in commands:
            command([python if arg == "{python}" else arg for arg in args], cwd=cwd, timeout=timeout,
                    env=spec.get("environment"))

    if spec.get("share_build_artifacts") and not any(
        compiled_inputs_differ(checkouts["fixed"], checkouts[name]) for name in ("buggy", "candidate")
    ):
        # The candidate patch and the developer fix change Python sources only, so the
        # developer-fixed build produces the same build outputs for every checkout.
        run(checkouts["fixed"])
        for name in ("buggy", "candidate"):
            for artifact in build_artifacts(checkouts["fixed"]):
                target = checkouts[name] / artifact.relative_to(checkouts["fixed"])
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(artifact, target)
        return
    for checkout in checkouts.values():
        run(checkout)


BUILD_SCRATCH = {"build", "dist", "tmp", "__pycache__", ".pytest_cache", ".eggs", ".tox", ".hypothesis"}


def build_artifacts(tree):
    """List files that an in-place build wrote into the source tree, outside scratch folders."""
    names = command(["git", "ls-files", "--others", "-z"], cwd=tree).stdout.split("\0")
    return sorted(
        tree / name for name in filter(None, names)
        if Path(name).parts[0] not in BUILD_SCRATCH and Path(name).suffix not in (".pyc", ".pyo")
    )


def compiled_inputs_differ(left, right):
    """Compare tracked compiled sources and build configuration of two git checkouts."""
    def digest(tree):
        names = command(["git", "ls-files", "-z"], cwd=tree).stdout.split("\0")
        return {
            name: hashlib.sha256((tree / name).read_bytes()).hexdigest()
            for name in filter(None, names)
            if Path(name).suffix in BUILD_INPUTS or Path(name).name in BUILD_CONFIG
        }
    return digest(left) != digest(right)


def baseline(spec, python, trees):
    cases = {"buggy": spec["bug_test"], "candidate": spec["test_module"], "fixed": spec["test_module"]}
    results = {}
    for name, target in cases.items():
        started = time.perf_counter()
        runner = spec.get("test_runner", "unittest")
        if runner == "unittest":
            args = [python, "-m", "unittest", "-v", target]
            launcher = ASSETS / spec["directory"] / "unittest_launcher.py"
            if launcher.is_file():
                args = [python, launcher, target]
        elif runner == "pytest":
            targets = [target] if isinstance(target, str) else target
            args = [python, "-m", "pytest", "--assert=plain", "-v", *spec.get("test_runner_args", []), *targets]
        else:
            raise ValueError(f"Unsupported test runner: {runner}")
        outcome = command(args, cwd=trees[name], check=False, env=spec.get("environment"),
                          timeout=spec.get("test_timeout", 180))
        results[name] = {
            "target": target, "exit_code": outcome.returncode, "log": outcome.stdout,
            "seconds": time.perf_counter() - started,
        }
    buggy_log = results["buggy"]["log"]
    test_name = spec["bug_test"].rsplit("::", 1)[-1].rsplit(".", 1)[-1]
    invalid_test_run = any(
        marker in result["log"]
        for result in results.values()
        for marker in ("INTERNALERROR>", "ERROR at setup", "collected 0 items")
    )
    passed = (
        not invalid_test_run
        and results["candidate"]["exit_code"] == results["fixed"]["exit_code"] == 0
        and results["buggy"]["exit_code"] != 0
        and (spec.get("buggy_failure_marker", "TypeError") in buggy_log)
        and test_name in buggy_log
        and "Failed to import test module" not in buggy_log
        and "Ran 0 tests" not in results["candidate"]["log"]
        and "Ran 0 tests" not in results["fixed"]["log"]
        and "OK (skipped=" not in results["candidate"]["log"]
        and "OK (skipped=" not in results["fixed"]["log"]
    )
    return {"passed": passed, "records": results}


def random_inputs(spec, folder, seed):
    rng = random.Random(seed)
    sampler = folder / "sampler.py"
    if sampler.exists():
        import runpy
        return runpy.run_path(str(sampler))["sample"](rng, BUDGET)
    if spec["policy"] != "scrapy-host-v1":
        return None
    inputs = []
    while len(inputs) < BUDGET:
        scheme = rng.choice(["http", "https", "ftp", "file"])
        host = "" if scheme == "file" else rng.choice(["example.com", "localhost"])
        value = f"{scheme}://{host}/tmp/item{rng.randrange(100)}.txt"
        if value not in inputs and value not in spec["excluded_inputs"]:
            inputs.append(value)
    return inputs


def screen(raw, excluded, allow_outer_whitespace=False):
    seen = set(excluded)
    usable, skipped = [], []
    for value in raw:
        if not isinstance(value, str) or not value.strip() or (not allow_outer_whitespace and value != value.strip()):
            skipped.append({"input": value, "reason": "expected a nonempty input in the case format"})
        elif value in seen:
            skipped.append({"input": value, "reason": "duplicate or existing test input"})
        else:
            seen.add(value)
            usable.append(value)
    return usable, skipped


def execute(folder, python, tree, inputs_file, output_file, env=None):
    started = time.perf_counter()
    completed = command([python, folder / "adapter.py", "--inputs", inputs_file],
                        cwd=tree, timeout=90, merge_stderr=False, env=env)
    parsed = json.loads(completed.stdout)
    if completed.stderr:
        parsed["stderr"] = completed.stderr
    parsed["seconds"] = time.perf_counter() - started
    save(output_file, parsed)
    return parsed["rows"]


MISSING_HTTPS_HOST_RULE = "scrapy-missing-https-host-v1"


def missing_https_host(candidate, reference):
    """Require the expected Host line to be the only output difference."""
    if candidate["status"] != "returned" or reference["status"] != "returned":
        return False
    hostname = reference.get("parsed_hostname")
    normalized = reference.get("normalized_url")
    if (not hostname or hostname != candidate.get("parsed_hostname")
            or not normalized or normalized != candidate.get("normalized_url")):
        return False
    try:
        url = urlsplit(normalized)
        if url.scheme != "https" or url.hostname != hostname:
            return False
    except ValueError:
        return False
    headers, separator, body = reference["value"].partition("\r\n\r\n")
    lines = headers.split("\r\n")
    if not separator or not lines[0].endswith(" HTTP/1.1"):
        return False
    hits = [i for i, line in enumerate(lines[1:], 1) if line.lower().startswith("host:")]
    if len(hits) != 1:
        return False
    index = hits[0]
    if lines[index].split(":", 1)[1].strip().lower() != hostname.lower():
        return False
    del lines[index]
    return candidate["value"] == "\r\n".join(lines) + separator + body


def classify(policy, candidate, reference):
    if any(row["stage"] in ("Request construction", "input validation") for row in (candidate, reference)):
        return "excluded", "input could not be constructed"
    if candidate["status"] == reference["status"] == "timeout":
        return "ambiguous", "both executions timed out"
    if policy in ("formatting-review-v1", "git-suggestion-review-v1") and reference["status"] != "returned":
        return "ambiguous", "reference could not process the input"
    signature = ("status", "value", "exception", "message", "exit_code")
    if all(candidate.get(field) == reference.get(field) for field in signature):
        return "agreement", "same observed outcome"
    if policy != "scrapy-host-v1":
        return "review", "compare observed outcomes against the case contract"
    scheme = urlsplit(reference["normalized_url"]).scheme
    if scheme not in ("http", "https"):
        if candidate["status"] == reference["status"] == "returned":
            return "allowed", "exact non-HTTP representation is unspecified"
        return "review", "non-HTTP exception requires review"
    if not candidate.get("parsed_hostname") or not reference.get("parsed_hostname"):
        return "ambiguous", "historical URL normalization left hostname undefined"
    if missing_https_host(candidate, reference):
        return "confirmed_fault", "The candidate omits the expected Host header for the same HTTPS URL. The rest of the recorded output matches."
    return "review", "review HTTP(S) difference against behavioral requirements"


def evaluate(mode, case_id, out, cache, provider, model, key, seed):
    if mode not in ("replay", "live"):
        raise ValueError("Choose replay or live.")
    spec, folder = case_assets(case_id)
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    replay = mode == "replay"
    run_metadata = {
        "workflow_version": VERSION, "case_id": case_id, "mode": mode,
        "provider": "midpoint-chat" if replay else provider,
        "model": REPLAY_MODEL if replay else model, "seed": seed, "budget": BUDGET,
        "label": spec["label"], "label_evidence": spec["label_evidence"],
        "case_spec": spec,
        "case_files": {
            file.name: hashlib.sha256(file.read_bytes()).hexdigest()
            for file in sorted(folder.iterdir()) if file.is_file()
        },
    }
    metadata_file = out / "metadata.json"
    if metadata_file.exists() and load(metadata_file) != run_metadata:
        raise ValueError("Output folder already contains a different run. Choose a new run folder.")
    save(metadata_file, run_metadata)
    if replay:
        if case_id != "scrapy29-response23":
            raise ValueError("Saved pilot files are available only for Scrapy 29 response_23.")
        logs = {"buggy": "buggy.txt", "candidate": "candidate23-original-tests.txt", "fixed": "fixed.txt"}
        base = {"passed": True, "saved_pilot": True,
                "records": {name: {"log": (folder / file).read_text()} for name, file in logs.items()}}
    else:
        python, trees = prepare(case_id, cache)
        base = baseline(spec, python, trees)
    save(out / "baseline.json", base)
    if not base["passed"]:
        raise RuntimeError("Baseline gate failed. Read baseline.json before continuing.")
    rows = []
    for condition in CONDITIONS:
        prefix = out / condition
        started = time.perf_counter()
        if replay:
            if condition == "random":
                continue
            values = load(folder / f"{condition}23_urls.json")
        elif condition == "random":
            values = random_inputs(spec, folder, seed)
            if values is None:
                continue
            values = parse_inputs(json.dumps(values))
        else:
            message = prompt(folder, condition, spec, trees)
            generation_path = prefix.with_suffix(".generation.json")
            if generation_path.exists():
                generation = load(generation_path)
            else:
                payload, raw, elapsed, attempts = api_call(provider, model, message, key)
                generation = {"request": payload, "response": raw, "seconds": elapsed, "attempts": attempts}
                save(generation_path, generation)
            response = generation["response"]
            finish_reason = None
            try:
                choice = response["choices"][0]
                finish_reason = choice.get("finish_reason")
                content = choice["message"].get("content")
                if not isinstance(content, str) or not content.strip():
                    raise ValueError("The provider returned no text in message.content.")
                values = parse_generated_tests(content)
            except (ValueError, TypeError, KeyError, IndexError, AttributeError) as error:
                raise ValueError(
                    f"{condition}: unusable generation saved in {generation_path}. "
                    f"Finish reason: {finish_reason!r}. {error} "
                    "Keep the failed run in the record. Use a fresh run or batch name to retry both conditions."
                ) from error
        values_for_test, skipped = screen(values, spec["excluded_inputs"], spec.get("allow_outer_whitespace", False))
        inputs_path = prefix.with_suffix(".inputs.json")
        save(inputs_path, values_for_test)
        if replay:
            candidate = load(folder / f"scrapy29-candidate23-{condition}23-real.json")["rows"]
            reference = load(folder / f"scrapy29-fixed-{condition}23-real.json")["rows"]
        else:
            candidate = execute(folder, python, trees["candidate"], inputs_path, prefix.with_suffix(".candidate.json"),
                                spec.get("environment"))
            reference = execute(folder, python, trees["fixed"], inputs_path, prefix.with_suffix(".reference.json"),
                                spec.get("environment"))
        if [row["input"] for row in candidate] != values_for_test or [row["input"] for row in reference] != values_for_test:
            raise RuntimeError(f"{condition}: adapter output must preserve all input rows and their order.")
        for index, (left, right) in enumerate(zip(candidate, reference), 1):
            status, reason = classify(spec["policy"], left, right)
            row = {"key": f"{condition}-{index}", "condition": condition, "input": left["input"],
                   "status": status, "reason": reason, "candidate": left, "reference": right}
            if status == "confirmed_fault":
                row["rule_id"] = MISSING_HTTPS_HOST_RULE
            rows.append(row)
        save(prefix.with_suffix(".summary.json"), {
            "proposed": len(values), "screened_out": skipped,
            "seconds_this_run": None if replay else time.perf_counter() - started,
        })
    save(out / "observations.json", rows)
    return rows


def run_batch(case_ids, directory, cache, provider, model, key, seed):
    """Run registered cases sequentially and save progress after each case."""
    if not case_ids or len(set(case_ids)) != len(case_ids):
        raise ValueError("Choose a nonempty list of unique case IDs.")
    unknown = set(case_ids) - CASES.keys()
    if unknown:
        raise ValueError(f"Unknown case IDs: {', '.join(sorted(unknown))}")
    directory = Path(directory).resolve()
    config = {"case_ids": list(case_ids), "provider": provider, "model": model,
              "seed": seed, "budget": BUDGET, "workflow_version": VERSION}
    progress_path = directory / "batch.json"
    progress = load(progress_path) if progress_path.exists() else {"config": config, "cases": {}}
    if progress["config"] != config:
        raise ValueError("Choose a new batch name when changing the case list or model settings.")
    save(progress_path, progress)
    for index, case_id in enumerate(case_ids, 1):
        if progress["cases"].get(case_id, {}).get("status") == "complete":
            print(f"[{index}/{len(case_ids)}] {case_id}: already complete", flush=True)
            continue
        print(f"[{index}/{len(case_ids)}] {case_id}: running", flush=True)
        try:
            rows = evaluate("live", case_id, directory / "runs" / case_id,
                            cache, provider, model, key, seed)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            progress["cases"][case_id] = {"status": "failed", "error": str(error)[-1500:]}
            save(progress_path, progress)
            print(f"  stopped this case: {error}", flush=True)
            if "HTTP 429" in str(error):
                print("  Provider rate limit reached. Resume this batch later.", flush=True)
                break
        else:
            progress["cases"][case_id] = {"status": "complete", "observations": len(rows)}
            save(progress_path, progress)
    return progress


def result_folders(directory):
    """Resolve a single run or the completed runs listed in a batch."""
    directory = Path(directory).resolve()
    batch = directory / "batch.json"
    if not batch.exists():
        return [directory]
    progress = load(batch)
    runs = directory / "runs"
    folders = []
    for case_id, state in progress["cases"].items():
        if state["status"] != "complete":
            continue
        folder = (runs / case_id).resolve()
        if folder.parent != runs or load(folder / "metadata.json")["case_id"] != case_id:
            raise ValueError(f"Invalid case folder in batch: {case_id!r}")
        folders.append(folder)
    return folders


def export_batch(directory, archive):
    """Export completed runs and the batch status without environment files."""
    from zipfile import ZIP_DEFLATED, ZipFile

    directory = Path(directory).resolve()
    folders = result_folders(directory)
    if not folders:
        raise ValueError("The batch has no completed cases to export.")
    archive = Path(archive)
    with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
        bundle.write(directory / "batch.json", "batch.json")
        for folder in folders:
            for file in sorted(folder.glob("*.json")):
                bundle.write(file, file.relative_to(directory))
    return archive


def validate_review(observed, key, record):
    if key not in observed or observed[key]["status"] not in ("review", "proposed_fault", "ambiguous"):
        raise ValueError(f"Review {key!r} does not refer to a reviewable mismatch in this run.")
    if (not isinstance(record, dict)
            or record.get("status") not in ("confirmed_fault", "allowed", "ambiguous", "excluded")
            or not isinstance(record.get("evidence"), str)
            or not record["evidence"].strip()):
        raise ValueError(f"Review {key!r} needs a supported verdict and an evidence note.")


def review(out, key, verdict, evidence):
    out = Path(out)
    observed = {row["key"]: row for row in load(out / "observations.json")}
    record = {"status": verdict, "evidence": evidence}
    validate_review(observed, key, record)
    path = out / "reviews.json"
    reviews = load(path) if path.exists() else {}
    reviews[key] = {"status": verdict, "evidence": evidence.strip()}
    save(path, reviews)


def review_groups(out):
    """Group identical output evidence within one case across conditions."""
    out = Path(out)
    rows = load(out / "observations.json")
    path = out / "reviews.json"
    reviews = load(path) if path.exists() else {}
    groups = {}
    for row in rows:
        if row["key"] in reviews or row["status"] not in ("review", "proposed_fault", "ambiguous"):
            continue
        fields = ("stage", "status", "value", "exception", "message", "exit_code", "parsed_hostname")
        evidence = [
            row["status"], row["reason"],
            {key: row["candidate"].get(key) for key in fields},
            {key: row["reference"].get(key) for key in fields},
        ]
        group_id = "group-" + hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()[:16]
        groups.setdefault(group_id, []).append(row)
    return groups


def review_group(out, group_id, verdict, evidence):
    out = Path(out)
    rows = review_groups(out).get(group_id)
    path = out / "reviews.json"
    reviews = load(path) if path.exists() else {}
    record = {"status": verdict, "evidence": evidence}
    if not rows:
        previous = [entry for entry in reviews.values() if entry.get("group_id") == group_id]
        if previous and isinstance(evidence, str) and all(
            entry["status"] == verdict and entry["evidence"] == evidence.strip() for entry in previous
        ):
            return
        raise ValueError(f"Unknown or already reviewed group: {group_id}")
    observed = {row["key"]: row for row in rows}
    for key in observed:
        validate_review(observed, key, record)
    for key in observed:
        reviews[key] = {"status": verdict, "evidence": evidence.strip(), "group_id": group_id}
    save(path, reviews)


def merge(folders, target):
    """Merge extracted result folders; skip replay before scoring."""
    rows, seen, config = [], set(), None
    for folder in folders:
        folder = Path(folder)
        meta = load(folder / "metadata.json")
        if meta["mode"] == "replay":
            continue
        row_id = (meta["case_id"], meta["seed"])
        if row_id in seen:
            raise ValueError(f"Duplicate case/seed: {row_id}")
        seen.add(row_id)
        if not load(folder / "baseline.json")["passed"]:
            raise ValueError(f"Baseline failed: {row_id}")
        settings = [(meta["workflow_version"], meta["provider"], meta["model"], meta["budget"])]
        for treatment in ("blind", "aware"):
            record = load(folder / f"{treatment}.generation.json")
            request = record["request"]
            settings.append((
                {key: value for key, value in request.items() if key != "messages"},
                record["response"].get("model"),
            ))
        if settings[1] != settings[2]:
            raise ValueError(f"The model or generation settings differ within {row_id}.")
        if config is None:
            config = settings
        if config != settings:
            raise ValueError(f"Inconsistent configuration in {folder}")
        observations = load(folder / "observations.json")
        reviews_path = folder / "reviews.json"
        reviews = load(reviews_path) if reviews_path.exists() else {}
        if not isinstance(reviews, dict):
            raise ValueError(f"Expected review records in {reviews_path}.")
        observed_by_key = {row["key"]: row for row in observations}
        for key, record in reviews.items():
            try:
                validate_review(observed_by_key, key, record)
            except ValueError as error:
                raise ValueError(f"Invalid review in {folder} ({row_id}): {error}") from error
        for treatment in CONDITIONS:
            summary_path = folder / f"{treatment}.summary.json"
            if not summary_path.exists():
                if treatment == "random":
                    continue
                raise ValueError(f"Missing {treatment} condition for {row_id}")
            summary = load(summary_path)
            selected = [item for item in observations if item["condition"] == treatment]
            statuses = [reviews.get(item["key"], item)["status"] for item in selected]
            pending = sum(status in ("review", "proposed_fault") for status in statuses)
            fault = "pending" if pending else int("confirmed_fault" in statuses)
            token_path = folder / f"{treatment}.generation.json"
            usage = load(token_path)["response"].get("usage", {}) if token_path.exists() else {}
            rows.append({
                "case": meta["case_id"], "seed": meta["seed"], "label": meta["label"],
                "condition": treatment, "proposed": summary["proposed"],
                "executed": len(selected), "usable": sum(status in ("agreement", "allowed", "confirmed_fault") for status in statuses),
                "excluded": len(summary["screened_out"]) + statuses.count("excluded"),
                "ambiguous": statuses.count("ambiguous"), "pending_reviews": pending, "fault_found": fault,
                "auto_confirmed_inputs": sum(
                    item.get("rule_id") == MISSING_HTTPS_HOST_RULE and status == "confirmed_fault"
                    for item, status in zip(selected, statuses)
                ),
                "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                "execution_seconds": sum(load(folder / f"{treatment}.{side}.json")["seconds"]
                                         for side in ("candidate", "reference")),
                "generation_seconds": load(token_path)["seconds"] if token_path.exists() else None,
            })
    if not rows:
        raise ValueError("No complete live runs to merge.")
    with Path(target).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: (row["case"], row["seed"], row["condition"])))
    return rows
