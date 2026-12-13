# PatchVerifier

PatchVerifier is an empirical study of whether an LLM can generate more effective regression inputs when shown a candidate patch. It compares three equal-budget conditions: patch-blind generation, patch-aware generation, and a seeded-random baseline. Each input runs against both the candidate and developer-fixed implementations; mismatches are evidence for review, not automatic faults.

## Research workflow

```text
bug catalog + patch -> recipe/input generation -> candidate vs. fixed execution
                                      -> flagged differences -> reviewer verdicts
```

The repository contains the notebook, case adapters, catalogs, runner utilities, tests, and final evaluation summaries needed to reproduce or audit this workflow.

## Repository guide

| Path | Purpose |
| --- | --- |
| [`notebooks/PatchVerifier.ipynb`](notebooks/PatchVerifier.ipynb) | Interactive Colab experiment and review/export workflow |
| [`assets/`](assets/) | Bug recipes, adapters, samplers, prompts, and bundled metadata |
| [`catalog/`](catalog/) | Patch IDs, bug metadata, assignments, and dataset notes |
| [`assets/workflow.py`](assets/workflow.py) | Shared preparation, execution, and result-recording runner |
| [`tools/`](tools/) | Catalog import, SHA resolution, preflight, validation, and screening utilities |
| [`tests/`](tests/) | Automated checks for workflow helpers |
| [`results/`](results/) | Final evaluation summaries and interpretation notes |
| [`docs/workflow.md`](docs/workflow.md) | Detailed result format and recipe workflow |
| [`docs/reproducibility.md`](docs/reproducibility.md) | End-to-end reproduction instructions |

## Setup

The supported execution path is Google Colab using the tested assets archive:

1. Open [`notebooks/PatchVerifier.ipynb`](notebooks/PatchVerifier.ipynb) in Colab.
2. Upload [`dist/patchverifier_colab_assets.zip`](dist/patchverifier_colab_assets.zip) in Section 1 and load the assets.
3. Configure the model in Section 2. The evaluation used the **`qwen3.8:27b` LLM** via **Purdue GenAI Studio**, with seed `42`. Store the provider key in Colab Secrets as `GENAI_API_KEY`; never place credentials in source files or outputs.
4. Use `PREPARE_ONLY = True` first. This checks out versions, applies the patch, runs baseline tests, and validates a smoke input without calling the LLM.

For local inspection, use Python 3.10+ in an isolated environment:

```bash
python3 -m pip install -U pytest
python3 -m pytest -q
python3 tools/validate_recipe.py --help
python3 tools/preflight_recipes.py --help
```

Case-specific dependencies are installed by the adapters or the Colab workflow.

## Reproduce an experiment

1. In Section 7, select the assigned catalog IDs or a reproducibility batch.
2. Give the batch a unique name and run preparation with `PREPARE_ONLY = True`.
3. Set `PREPARE_ONLY = False` and run generation plus candidate/fixed execution.
4. Inspect flagged differences in Section 8 and export the batch ZIP.
5. Merge exported ZIPs in Section 6. Preserve `batch.json` and each `runs/` record so patch IDs, conditions, inputs, outputs, runtimes, and token counts remain auditable.

To sweep clean candidates, set `CLEAN_BUG_ID` and advance `CLEAN_START` by `CLEAN_LIMIT` for every uniquely named batch. Each candidate still passes preflight.

## Final evaluation results

PatchVerifier evaluated **115 AI-generated candidate patches** across **26 BugsInPy bugs**; every candidate passed its original benchmark tests. Independent review labeled **82 patches incorrect, 32 correct, and 1 uncertain**. Each strategy had a fixed budget of up to five generated inputs per patch.

| Strategy | Faulty patches detected | Recall | LLM tokens |
| --- | ---: | ---: | ---: |
| Patch-blind | 15 | 18.3% | 167,242 |
| Patch-aware | 16 | 19.5% | 231,807 |
| Random | 17 | 20.7% | 0 |

Collectively, the methods detected **30 distinct faulty patches** (36.6% combined recall); **52 incorrect patches** remained undetected. None of the methods flagged any of the 32 independently labeled-correct patches. Patch-aware testing consumed **64,565 additional tokens** over patch-blind testing (a **38.6% increase**) for one additional detected patch. The bug-cluster bootstrap 95% confidence interval for the patch-aware versus patch-blind detection difference was **−13.7 to +14.5 percentage points**, providing no statistically clear advantage. Detection was complementary: 8 patches were found only by patch-blind testing, 9 only by patch-aware testing, and 7 by both.

These final results show that passing existing regression tests does not guarantee patch correctness. Candidate-patch context did not provide a clear detection advantage despite higher token use, while case-specific random testing was competitive without LLM generation tokens. Detailed condition-level records are available in [`results/`](results/).

## Data provenance and interpretation

Candidate patches and recipes are bundled from the Maniple replication package; bug metadata and developer fixes are based on BugsInPy. See [`catalog/README.md`](catalog/README.md) for source and eligibility notes. Review flagged differences against the bug report, candidate diff, developer fix, and existing tests. Report confirmed faults, benign differences, ambiguous cases, and invalid experiments separately.

## Reporting and contributions

When reporting results, state the model/provider, seed, input budget, batch IDs, excluded or ambiguous cases, and independent patch-correctness labels used for precision and recall. Keep credentials, caches, and local environments out of commits. Changes to recipes or the runner should include a focused test or an updated reproducibility note.
