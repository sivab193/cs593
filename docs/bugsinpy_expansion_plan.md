# BugsInPy Full-Benchmark Expansion Plan (501 Bugs × 5 Patches)

**Branch:** `bugsinpy`  
**Baseline:** 29 supported BugsInPy recipes in [assets/cases.json](../assets/cases.json) (26 bugs / 115 patches in the completed Maniple study on `origin/pradhan`).  
**Target:** Executable PatchVerifier recipes for all reproducible bugs in `soarsmu/BugsInPy` (**501 bugs across 17 projects**) with **5 distinct, baseline-passing candidate patches per bug** (up to 2,505 candidates), followed by `blind`, `aware`, and `random` test generation, grouped mismatch review, and statistical analysis.

---

## 1. Empirical Inventory of `soarsmu/BugsInPy`

Inspection of `soarsmu/BugsInPy` shows **501 bugs** across **17 projects** (the original ESEC/FSE 2020 paper reported 493; `black` bugs 16–23 were added later):

| Tier | Project | Total Bugs | Already in `cases.json` | Remaining | Primary Technical Characteristics |
| --- | --- | ---: | ---: | ---: | --- |
| Tier 1 (Pure Python) | `thefuck` | 32 | 3 | 29 | `pytest`, Python 3.7.0, pure Python |
| Tier 1 (Pure Python) | `black` | 23 | 2 | 21 | `unittest`, Python 3.8.3 / 3.7, `tests/__init__.py` touch |
| Tier 1 (Pure Python) | `luigi` | 33 | 4 | 29 | `pytest`, Python 3.8.3, pure Python |
| Tier 1 (Pure Python) | `scrapy` | 40 | 2 | 38 | `unittest`, Python 3.8.3, optional launcher |
| Tier 1 (Pure Python) | `fastapi` | 16 | 1 | 15 | `pytest`, Python 3.8.3, Starlette `TestClient` |
| Tier 1 (Pure Python) | `tornado` | 16 | 1 | 15 | `unittest`, Python 3.7.0, async/IOLoop helpers |
| Tier 1 (Pure Python) | `tqdm` | 9 | 0 | 9 | `pytest`, Python 3.6.9 / 3.7, pure Python |
| Tier 1 (Pure Python) | `httpie` | 5 | 0 | 5 | `pytest`, Python 3.7.3, HTTP CLI/request parsing |
| Tier 1 (Pure Python) | `sanic` | 5 | 0 | 5 | `pytest`, Python 3.8.3, ASGI test client |
| Tier 1 (Pure Python) | `cookiecutter` | 4 | 0 | 4 | `tox`/`pytest`, Python 3.6.9, temp-dir CLI |
| Tier 1 (Pure Python) | `PySnooper` | 3 | 0 | 3 | `pytest`, Python 3.8.1, tracing output |
| Tier 1b (Network triage) | `youtube-dl` | 43 | 0 | 43 | `unittest`, Python 3.7/3.8; many tests hit live URLs |
| Tier 2 (Compiled C/Cython) | `pandas` | 169 | 12 | 157 | `pytest`, `setup.py build_ext`, `CFLAGS=-Wno-array-bounds` |
| Tier 2 (Compiled C/Cython) | `matplotlib` | 30 | 2 | 28 | `pytest`, serial `build_ext`, `MPLBACKEND=Agg` |
| Tier 2 (Compiled C/Cython) | `spaCy` | 10 | 0 | 10 | `py.test`, Cython/C++ extensions (`cymem`/`thinc`) |
| Tier 3 (Legacy ML / Infra) | `keras` | 45 | 2 | 43 | `pytest`, Python 3.6.9/3.7.3, TF 1.x via `micromamba` |
| Tier 3 (Legacy ML / Infra) | `ansible` | 18 | 0 | 18 | `pytest`, system/env paths & module utilities |
| **Total** | **17 projects** | **501** | **29** | **472** | |

### Key Structural Findings from All 501 Bugs
1. **210 bugs use short SHAs (< 40 chars)** in `bug.info`: `workflow.py` runs `git fetch --depth=1 <repo> <rev>`, which fails on GitHub with abbreviated SHAs. All SHAs must be resolved to full 40-character commit hashes during manifest import.
2. **90 bugs touch multiple Python files** (2–8 files; 0 touch non-`.py` files in `bug_patch.txt`, and `keras-12` has an empty `bug_patch.txt`). `workflow.prepare_variant` and `workflow.prompt` must support multi-file `.py` patches and multi-file source excerpts.
3. **298 bugs include `setup.sh`**, and **7 historical Python versions** appear (`3.8.3`: 287, `3.7.0`: 58, `3.7.3`: 50, `3.8.1`: 33, `3.7.4`: 33, `3.6.9`: 31, `3.7.7`: 9). Older versions (`3.6.9`, `3.7.x` with TF 1.x) require Linux x86_64 Docker/`micromamba` environments rather than Colab-only defaults.
4. **Test runners:** `pytest` (365), `unittest` (122), `py.test` (`spacy`, 10), `tox` (`cookiecutter`, 4).

---

## 2. Technical Architecture & Phased Workflow

### Phase 0 — Base Setup & Harness Generalization (This Branch)
- **Manifest importer** (`tools/import_bugsinpy.py`): Parses `soarsmu/BugsInPy` into `catalog/bugsinpy_manifest.json` and `catalog/bugsinpy_triage.csv`, linking existing recipes in `assets/cases.json` and prior blocks in `blocked_bugs.md`.
- **Multi-file variant & prompt support** (`assets/workflow.py`):
  - `prepare_variant()` allows any patch modifying `.py` files only (excluding `BUILD_CONFIG` files like `setup.py`), reusing the prebuilt `buggy` tree without re-compiling Cython extensions.
  - `prompt()` supports `prompt_source_excerpts` (multiple `(file, marker)` pairs) while preserving `prompt_source_file` and `original.py.txt` compatibility.
- **Oracle self-consistency check** (`tools/validate_recipe.py --oracle-check`): Runs `sampler.py` on `fixed` vs `fixed` to guarantee deterministic adapters (0 false mismatches before any candidate is run).
- **Candidate patch screener** (`tools/screen_candidates.py`): Validates `git apply --check`, `ast.parse`, AST/diff deduplication, exact developer-fix detection, and `workflow.baseline()` pass status, selecting up to **5** distinct passing candidates per bug.

### Phase 1 — Automated Baseline Reproduction Gate (All 501 Bugs)
1. Resolve abbreviated SHAs to full 40-char SHAs using bare project mirrors; separate missing commit metadata from genuinely abbreviated SHAs.
2. Build Python-version-matched Docker images with Bash, Git, `dos2unix`, and the compiler/system dependencies required by each project epoch. The runner uses a read-only container root and an unprivileged user, so OS-level dependencies must already be in the image.
3. Run `tools/run_bugsinpy_baseline.py` with an `--image-map` from exact Python versions to those images. It runs the official BugsInPy checkout/compile setup and regression commands for buggy and fixed revisions in disposable containers; write each result to the JSONL results file.
4. Record every unproducible bug (e.g., absent revisions, live-network `youtube-dl` extractors, withdrawn binary dependencies, flaky tests) in the baseline matrix with logs. The current manifest has 42 youtube-dl rows missing fixed revisions; these are not abbreviated SHAs and cannot pass this gate without recovering their metadata.

### Phase 2 — Semi-Automated Recipe Authoring (`adapter.py`, `sampler.py`, `description.txt`)
Standardize adapters into three reusable archetypes:
1. **Direct Python call / data structure** (`pandas`, `black`, `thefuck`, `matplotlib`, `spaCy`, `tqdm`): JSON args -> function call -> serialized return/exception.
2. **In-process HTTP / request construction** (`fastapi`, `sanic`, `httpie`, `scrapy`, `tornado`): JSON request spec -> `TestClient`/request repr -> normalized status/headers/body.
3. **Sandboxed temp-dir / CLI / workflow call** (`cookiecutter`, `PySnooper`, `luigi`, `ansible`): isolated temp workspace -> deterministic output capture.

Every authored recipe must pass:
- `workflow.prepare_cases` (baseline gate + `smoke_input` returns `"returned"` on both versions).
- `validate_recipe.py --oracle-check` (`fixed` vs `fixed` produces 0 mismatches across all sampled inputs).

### Phase 3 — Generating & Screening 5 Distinct Passing Patches per Bug
- **Cohort separation:** Keep newly generated patches (e.g., GLM/Qwen/etc.) tagged separately from Maniple `BGP32` so both cohorts can be analyzed independently and combined.
- **Generating diverse candidates:** For each reproducible bug without 5 clean archived candidates, sample `N = 20–30` repair attempts from the buggy context + failing test (never showing `fixed`) across varied temperatures (`T=0.0` + `T=0.7–0.8`) and context slices so the passing set naturally contains both correct fixes and subtle test-overfitting patches.
- **Screening (`tools/screen_candidates.py`):**
  1. `git apply --check` against `buggy`
  2. `ast.parse` on modified `.py` files
  3. Baseline gate (`buggy` fails, `candidate` passes, `fixed` passes)
  4. AST/normalized-diff deduplication (retain up to **5** distinct passing patches; log exact count if `<5` survive out of `N` attempts).

### Phase 4 — Test Generation, Execution, Review & Statistical Analysis
1. **Experimental execution:** Run `blind`, `aware`, and `random` (`BUDGET = 5`, deterministic seed `42`, fixed model config) across all qualifying `(bug, candidate)` pairs using `workflow.run_batch` / Docker worker pools.
2. **Scaled review:**
   - Extend `review_groups()` to cluster identical `(candidate, reference)` outcome signatures across all 5 patches of the same bug.
   - Apply audited deterministic rules only where mathematically sound (like `scrapy-missing-https-host-v1`).
   - Run **blinded** Pass 1 mismatch adjudication and Pass 2 correctness labeling (with stratified dual review on a pre-registered sample to address the single-unblinded-reviewer limitation in the first study).
3. **Analysis:** Recompute per-method detection, recall, precision, false rejection, usable input yield, token overhead, and 10,000-draw bug-cluster bootstrap intervals via `tools/reproduce_final_report.py` (stratified by cohort, project, and bug tier).

---

## 3. Team Work Split (4 People)

The four-way queue is generated in `catalog/bugsinpy_assignments.csv` by `tools/import_bugsinpy.py`. It contains the **472 bugs not already supported in `cases.json`**, assigned 118 per person; the 35 tracker-blocked bugs remain visible so their blocker status can be confirmed or cleared. Assignments are balanced by count, not environment complexity, so use shared Docker images, adapter templates, and cross-person handoffs for compiled/legacy projects.

| Member / Role | Owned Scope | Bug Count | Key Deliverables |
| --- | --- | ---: | --- |
| **Person 1** | Assignment CSV rows owned by Person 1; lead SHA resolver, baseline-runner and shared cache support | **118** | Resolve missing/short revisions; publish reusable runner and setup images |
| **Person 2** | Assignment CSV rows owned by Person 2; lead pure-Python and web/CLI adapter templates | **118** | Validate network-dependent tests and record reproducibility blockers |
| **Person 3** | Assignment CSV rows owned by Person 3; lead compiled-project build templates | **118** | Share epoch-pinned pandas/matplotlib/spaCy build images and caches |
| **Person 4** | Assignment CSV rows owned by Person 4; lead legacy environments and cross-team QA | **118** | Keras/Ansible triage, oracle checks, grouped review and final analysis |

The generated queue is the source of truth for individual bug ownership. Owners should still share environment fixes and adapters instead of independently solving the same project setup.

---

## 4. Five-Day Sprint Plan

The target is to finish the base setup and push all pending bugs through the automated pipeline in **five days**, with four people working in parallel. Each person has access to Colab Pro and a 1B-token allowance; use those as parallel compute/generation capacity, not as a reason to skip reproducibility checks. The day-by-day targets are aggressive: historical dependency builds, missing revisions, and network-bound tests can still reduce the reproducible set. Keep run logs and mark blockers rather than silently counting failed environments as completed.

| Stage | Timeline | Compute / Engineering Effort | Output |
| --- | --- | --- | --- |
| Day | Parallel work | Exit criteria |
| --- | --- | --- |
| **1 — Base gate** | Finish SHA resolution and baseline-runner setup; verify one representative bug per project and establish shared Docker/Colab caches. Generate the 118-bug/person assignment CSV. | Revisions and setup status recorded; smoke-tested runner; queues usable by all four people. |
| **2 — Baselines** | Run the developer-fix baseline gate in parallel by assignment, prioritizing pure-Python projects while compiled/legacy images build. | Every bug has a baseline result or an explicit blocker with logs. |
| **3 — Recipes** | Draft adapters/samplers/descriptions from shared archetypes; run prepare and `--oracle-check` continuously as each recipe lands. | Recipe status is independently recorded; deterministic recipes are ready for candidate generation. |
| **4 — Candidates** | Use parallel LLM batches from each person's allowance (20–30 attempts per eligible bug as a starting batch); screen with `screen_candidates.py`, then top up only bugs with fewer than five distinct passing candidates. | Candidate patches have apply, syntax, baseline and deduplication results. |
| **5 — Closeout** | Complete remaining baseline/oracle checks, rerun failures, aggregate blocker and candidate counts, and start blind/aware/random evaluation on all eligible candidates. | Reproducibility matrix, ownership status and prioritized carryover are published; no failed item is labeled complete. |

Use the four-person token and Colab capacity to run independent project/bug jobs concurrently. Share pinned environments and build caches, cap concurrency per image to avoid resource contention, and keep each run's inputs, model settings, outputs and logs reproducible. Token capacity can accelerate recipe and candidate drafting; it does not remove the need for baseline execution, oracle checks, or human review.
