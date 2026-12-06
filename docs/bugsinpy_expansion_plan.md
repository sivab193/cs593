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
1. Resolve all 210 abbreviated SHAs to full 40-char SHAs using bare/shallow project mirrors.
2. Generate historical `requirements.lock` files per project-Python-epoch inside Linux x86_64 Docker containers (`uv` for standard wheels; `micromamba` for Python 3.6/3.7 + TF 1.x).
3. Run the **Developer-Fix Baseline Gate** (`buggy` fails expected test marker; `fixed` passes) on all 501 bugs **before** authoring adapters or generating patches.
4. Record every unproducible bug (e.g., live-network `youtube-dl` extractors, withdrawn binary dependencies, flaky tests) in `blocked_bugs.md` with logs.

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

The split balances **bug count**, **environment/build complexity**, and **shared tooling ownership** so teammates are not blocked waiting on each other:

| Member / Role | Owned Scope | Bug Count | Key Deliverables |
| --- | --- | ---: | --- |
| **Person 1 — Infra, Orchestration & Fast Pure-Python Track** | • Harness & Docker/cache runner (`workflow.py`, `screen_candidates.py`, batch GLM patch generator)<br>• SHA resolution & `bugsInPy` baseline runner<br>• Pure-Python bugs: `thefuck` (29), `black` (21) | **50** (+ infra) | • Multi-file variant support, candidate patch generator/screener, shared Linux Docker images<br>• 50 verified recipes × 5 patches (`thefuck`, `black`) |
| **Person 2 — Pure-Python Libraries, Web & CLI Track** | • `scrapy` (38), `luigi` (29), `fastapi` (15), `tornado` (15), `tqdm` (9), `httpie` (5), `sanic` (5), `cookiecutter` (4), `PySnooper` (3)<br>• `youtube-dl` (43): offline vs. live-network triage + offline recipes | **166** (~123 offline + 43 triage) | • HTTP/CLI adapter templates<br>• Verified recipes × 5 patches for all reproducible web/CLI bugs; network-blocked `youtube-dl` report |
| **Person 3 — Compiled Data-Science Stack Track** | • `pandas` (157 remaining), `matplotlib` (28 remaining), `spaCy` (10) | **195** | • 3–4 epoch-pinned Docker build images (`share_build_artifacts`, `-Wno-array-bounds`)<br>• Batch-generated & oracle-checked recipes × 5 patches |
| **Person 4 — Legacy ML/Infra & QA / Review / Analysis Lead** | • `keras` (43 remaining via `micromamba` Py 3.6/3.7 + TF 1.x), `ansible` (18)<br>• **Cross-team QA & Review Lead:** `oracle-check` gate, cross-patch `review_groups`, blinded Pass 1/Pass 2 audit, bootstrap analysis | **61** (+ QA & analysis) | • Legacy ML/ansible recipes & blocker logs<br>• Audited review dataset & final statistical report |

**Why group all `pandas`/`matplotlib`/`spaCy` under Person 3?**  
Building 157 `pandas` commits shares the exact same Cython/compiler flags, `share_build_artifacts` logic, and 3–4 dependency epochs. One owner automating epoch containers avoids 4 people independently debugging `gcc` / Cython / `numpy` pins.

---

## 4. Timeline & Resource Estimates

Assumes **4 people** working in parallel (~12–15 hrs/week course-sprint pace; roughly half the calendar time if full-time). Expected reproducible yield from the 501 bugs is **~360–420 bugs** (after excluding live-network `youtube-dl` bugs and unbuildable legacy `keras`/`ansible` environments), yielding **~1,500–2,000 test-passing candidate patches**.

### A. Preparation Phase (Recipes + 5 Patches per Bug)

| Stage | Timeline | Compute / Engineering Effort | Output |
| --- | --- | --- | --- |
| **Week 1 (Days 1–5):** Infra, SHA resolution, Tier 1–3 Docker base images, automated baseline gate on all 501 bugs | **5 days** | ~10–15 hrs/person; ~4–6 hrs automated Docker baseline sweeps | Complete reproducibility matrix for all 501 bugs |
| **Week 2 (Days 6–12):** Semi-automated recipe authoring (`adapter.py`, `sampler.py`, `description.txt`) + `--oracle-check` | **7 days** | Pure-Python: ~5–10 min/bug (automated draft + spot check); Compiled/Legacy: ~15–25 min/bug amortized via templates (~25–35 person-hrs total across 4 people) | ~360–420 validated, deterministic bug recipes |
| **Week 2–3 (Days 10–15):** Candidate patch generation (`N=20–30`/bug) + `screen_candidates.py` (5 passing patches/bug) | **5 days** (overlaps late Week 2) | ~10,000–12,000 patch-generation API calls (~8–15M tokens, ~4–6 hrs parallelized) + ~8–12 hrs CPU baseline screening | Up to 5 distinct passing patches per reproducible bug (~1,500–2,000 candidates) |

### B. Test Generation & Execution Phase (`blind`, `aware`, `random`)

| Stage | Timeline | Compute / API Cost Estimate | Output |
| --- | --- | --- | --- |
| **Week 3 (Days 15–18):** Run `evaluate()` for `blind`, `aware`, `random` (`BUDGET=5`) | **3–4 days** | • **LLM calls:** ~3,000–4,000 requests (`~3.5k` combined tokens/patch from final study $\rightarrow$ **~5.5M–7.0M total tokens**; ~4–8 hrs wall-clock with 4 concurrent keys/workers)<br>• **Adapter execution:** Pure-Python ~2–3 hrs; Compiled (`prepare_variant` skips rebuilds!) ~4–6 hrs | Raw `observations.json` + generation logs for all candidates |

### C. Review & Statistical Analysis Phase

| Stage | Timeline | Effort Estimate | Output |
| --- | --- | --- | --- |
| **Week 4 (Days 19–21):** Grouped mismatch adjudication (Pass 1) & correctness labeling (Pass 2) | **3 days** | Cross-patch `review_groups` cuts ~75% of duplicate triage; LLM-assisted pre-triage + blinded human review of mismatch groups (~15–20 person-hrs total) | Adjudicated verdicts & evidence-backed patch labels |
| **Week 4 (Days 22–24):** Statistical analysis & report update | **2–3 days** | Run updated `reproduce_final_report.py`, per-project/cohort sensitivity checks, 10k bug-cluster bootstrap, blinded inter-rater check | Final tables, figures, and reproducibility bundle |

**End-to-end calendar duration:** **~3.5 weeks (24 days)** at team sprint pace (or **~12–14 days** full-time), assuming 4 parallel RCAC/LLM API workers and a Linux x86_64 Docker host with >= 100 GB cache disk for compiled `pandas`/`matplotlib`/`keras` environments.
