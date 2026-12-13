"""Resolve exact archived patch IDs using bundled bug recipes."""
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RECIPES = {
    "scrapy-29": ("scrapy29-response23", "scrapy/utils/request.py"),
    "black-10": ("black10-response2", "blib2to3/pgen2/driver.py"),
    "black-19": ("black19-recipe", "black.py"),
    "thefuck-9": ("thefuck9-recipe", "thefuck/rules/git_push.py"),
    "thefuck-3": ("thefuck3-recipe", "thefuck/shells/fish.py"),
    "luigi-4": ("luigi4-recipe", "luigi/contrib/redshift.py"),
    "fastapi-6": ("fastapi6-recipe", "fastapi/dependencies/utils.py"),
    "luigi-24": ("luigi24-recipe", "luigi/contrib/spark.py"),
    "matplotlib-3": ("matplotlib3-recipe", "lib/matplotlib/markers.py"),
    "pandas-21": ("pandas21-recipe", "pandas/core/series.py"),
    "pandas-84": ("pandas84-recipe", "pandas/core/reshape/reshape.py"),
    "pandas-88": ("pandas-88-recipe", "pandas/core/reshape/pivot.py"),
    "pandas-101": ("pandas-101-recipe", "pandas/core/dtypes/cast.py"),
    "pandas-122": ("pandas-122-recipe", "pandas/core/internals/managers.py"),
    "pandas-34": ("pandas34-recipe", "pandas/core/resample.py"),
    "pandas-48": ("pandas48-recipe", "pandas/core/groupby/generic.py"),
    "keras-3": ("keras3-recipe", "keras/models.py"),
    "luigi-22": ("luigi22-recipe", "luigi/scheduler.py"),
    "scrapy-6": ("scrapy6-recipe", "scrapy/pipelines/images.py"),
    "tornado-14": ("tornado14-recipe", "tornado/ioloop.py"),
    "thefuck-21": ("thefuck21-recipe", "thefuck/rules/git_fix_stash.py"),
}
KNOWN = {
    "black-19/developer-fix": "black19-recipe",
    "BGP32/thefuck-9/cfg-100011001/response_6": "thefuck9-recipe",
    "BGP32/scrapy-29/cfg-100110001/response_23": "scrapy29-response23",
    "BGP32/scrapy-29/cfg-100000001/response_30": "scrapy29-response30",
    "BGP32/black-10/cfg-110110111/response_2": "black10-response2",
    "BGP32/thefuck-3/cfg-100010101/response_1": "thefuck3-recipe",
    "BGP32/luigi-4/cfg-110000011/response_15": "luigi4-recipe",
    "BGP32/fastapi-6/cfg-100101001/response_14": "fastapi6-recipe",
    "BGP32/luigi-24/cfg-110111001/response_15": "luigi24-recipe",
    "BGP32/matplotlib-3/cfg-110111111/response_2": "matplotlib3-recipe",
    "BGP32/pandas-21/cfg-101110111/response_16": "pandas21-recipe",
    "BGP32/pandas-84/cfg-100111111/response_29": "pandas84-recipe",
    "BGP32/pandas-88/cfg-101000111/response_6": "pandas-88-recipe",
    "BGP32/pandas-101/cfg-100010001/response_16": "pandas-101-recipe",
    "BGP32/pandas-122/cfg-101111001/response_28": "pandas-122-recipe",
    "BGP32/pandas-34/cfg-111110101/response_10": "pandas34-recipe",
    "BGP32/pandas-48/cfg-110010011/response_14": "pandas48-recipe",
    "BGP32/keras-3/cfg-100000011/response_15": "keras3-recipe",
    "BGP32/luigi-22/cfg-110110101/response_14": "luigi22-recipe",
    "BGP32/scrapy-6/cfg-110010101/response_25": "scrapy6-recipe",
    "BGP32/tornado-14/cfg-100000001/response_1": "tornado14-recipe",
    "BGP32/thefuck-21/cfg-100000001/response_1": "thefuck21-recipe",
}


def clean_patch_ids(bug_id):
    """Return the bundled clean IDs for a bug, in stable order."""
    clean = json.loads((ROOT / "clean_catalog_subset.json").read_text())
    if bug_id not in clean:
        raise ValueError(f"No bundled clean patch IDs for {bug_id!r}. Supported bugs: {', '.join(clean)}.")
    return clean[bug_id]


def resolve(patch_id, cases):
    """Resolve a case or catalog patch ID, materializing a case directory if needed."""
    if patch_id in cases:
        return patch_id
    if patch_id in KNOWN:
        return KNOWN[patch_id]
    for case_id, spec in cases.items():
        if spec.get("catalog_patch_id") == patch_id:
            return case_id
    index = json.loads((ROOT / "catalog_subset.json").read_text())
    entry = index.get(patch_id)
    if entry and entry.get("base_case_id"):
        base_id, target = entry["base_case_id"], None
    else:
        parts = patch_id.split("/")
        if len(parts) != 4 or parts[0] != "BGP32" or parts[1] not in RECIPES:
            raise ValueError(f"No preparation recipe for {patch_id!r}. Supported BGP32 bugs: {', '.join(RECIPES)}.")
        base_id, target = RECIPES[parts[1]]
    if patch_id not in index:
        raise ValueError(f"No extracted .patch file was bundled for {patch_id!r}.")
    base = cases[base_id]
    short = f"{patch_id.split('/')[1]}-{hashlib.sha256(patch_id.encode()).hexdigest()[:16]}"
    directory = ROOT / "resolved" / short
    directory.mkdir(parents=True, exist_ok=True)
    recipe = ROOT / base["directory"]
    for name in ("adapter.py", "sampler.py", "description.txt", "original.py.txt",
                 "existing-tests.py.txt", "requirements.lock", "unittest_launcher.py"):
        if (recipe / name).is_file():
            shutil.copyfile(recipe / name, directory / name)
    (directory / "candidate.patch").write_text(entry["text"])
    cases[short] = {
        **base, "directory": str(directory.relative_to(ROOT)), "catalog_patch_id": patch_id,
        "patch_source": "Maniple " + entry["path"], "function_patch_target": target,
        "label": "uncertain", "label_evidence": "Independent review is pending.",
    }
    if entry.get("base_case_id"):
        cases[short]["reuse_base_case"] = base_id
    return short


def apply_function_patch(source, patch):
    """Apply function-relative hunks with uniquely matching old lines."""
    lines = patch.splitlines()
    hunks = [i for i, line in enumerate(lines) if line.startswith("@@ ")]
    if not hunks or lines[:2] != ["--- Original", "+++ Replacement"]:
        raise ValueError("Unsupported Maniple patch format. Supply a verified Git diff.")
    for start, end in zip(hunks, hunks[1:] + [len(lines)]):
        source = _apply_hunk(source, lines[start], lines[start + 1:end])
    return source


def _apply_hunk(source, header_line, body):
    """Apply a single Maniple function-relative hunk to `source`."""
    header = re.fullmatch(r"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@.*", header_line)
    if not header or any(not line or line[0] not in " +-" for line in body):
        raise ValueError("Malformed Maniple hunk. Supply a verified Git diff.")
    old = [line[1:] for line in body if line[0] in " -"]
    new = [line[1:] for line in body if line[0] in " +"]
    if (not old or len(old) != int(header[1] or 1)
            or len(new) != int(header[2] or 1) or old == new):
        raise ValueError("Inconsistent or empty Maniple hunk. Supply a verified Git diff.")
    text = source.splitlines()
    anchor = next((i for i, line in enumerate(old) if line.strip()), None)
    if anchor is None:
        raise ValueError("Maniple hunk has no source anchor.")
    matches = []
    for i in range(len(text) - len(old) + 1):
        actual = text[i + anchor]
        if not actual.endswith(old[anchor]):
            continue
        prefix = actual[:len(actual) - len(old[anchor])]
        if prefix.strip() or any(text[i+j] != prefix + line if line.strip()
                                 else text[i+j].strip() for j, line in enumerate(old)):
            continue
        matches.append((i, prefix))
    if len(matches) != 1:
        raise ValueError(f"Maniple hunk matched {len(matches)} locations. Supply a verified Git diff.")
    i, prefix = matches[0]
    replacement = [prefix + line if line.strip() else line for line in new]
    return "\n".join(text[:i] + replacement + text[i+len(old):]) + ("\n" if source.endswith("\n") else "")
