# PatchVerifier

PatchVerifier studies whether showing a candidate patch to an LLM helps it generate inputs that expose regressions missed by the original tests. It compares patch-blind generation, patch-aware generation, and seeded random inputs. A separate verifier runs each input on the candidate and developer-fixed versions and records the evidence for each verdict.

## Final report and reproducibility

- [Final report (PDF)](report/PatchVerifier_Final_Report.pdf) and [editable LaTeX source](report/PatchVerifier_Final_Report.tex).
- [Final study data](results/final/) includes the 115-patch cohort, the reviewed run archive, and the final correctness labels.
- [Analysis script](tools/reproduce_final_report.py) recomputes the tables and the paired bootstrap interval from saved evidence.

From the repository root, run:

```sh
python3 tools/reproduce_final_report.py
```

The command needs only Python 3. It uses the saved run archive and adjudicated verdicts without calling an API or executing the archived candidate code. The expected results and data layout are documented in the [final evaluation README](results/final/README.md). For a fresh experiment, use the notebook workflow below and the exact candidate IDs in [cohort.csv](results/final/cohort.csv).

## Run the four-case pilot in Google Colab

1. Download [PatchVerifier.ipynb](notebooks/PatchVerifier.ipynb) and the matching [assets ZIP](dist/patchverifier_colab_assets.zip).
2. Upload the notebook to Colab and use a standard CPU runtime. Run section 1 and upload the assets ZIP. Set `REPLACE_ASSETS = True` if the runtime still has an earlier archive.
3. Run section 2. The team configuration uses Purdue GenAI Studio, `qwen3.8:27b`, seed `42`, and up to five inputs per condition. Add your own Purdue key in Colab Secrets as `GENAI_API_KEY` and enable notebook access. Keep keys out of files and cell outputs.
4. In section 7, keep the four prefilled catalog IDs for the pilot or paste your assigned IDs. Set a unique batch name and run with `PREPARE_ONLY = True`. This checks out the versions, applies the patch, runs the baseline tests, and tries a smoke input without using the API.
5. Set `PREPARE_ONLY = False` and rerun section 7. Review flagged groups in section 8 and export the batch ZIP. Send the ZIP to the coordinator, who merges reviewed runs in section 6.

To sweep a bug's bundled clean candidates, set `CLEAN_BUG_ID` in Section 7
and advance `CLEAN_START` by `CLEAN_LIMIT` after each batch. Use a unique
batch name for every slice. This option selects 711 clean IDs across the 26
bugs with recipes. The tracker also lists catalog entries that still need
patch files. Each selected patch still goes through preflight.

## What’s available

- [Runner and case assets](assets/) include recipes for 29 bugs. The bundle supports **772 Maniple patch IDs**. Preflight and independent correctness evidence determine eligibility for evaluation.
- [Workflow documentation](docs/workflow.md) describes the notebook, result format, and how to add case recipes.
- [Reviewed four-case pilot summary](results/four-case-types-1-results.csv) contains 12 condition rows. The [results notes](results/README.md) explain which summaries are comparable.
- [Catalog notes](catalog/README.md) describe the dataset sources and the pending cleaned catalog.

The repository contains the tested ZIP-based notebook. The ZIP and unpacked assets match. When changing a recipe or the runner, update the archive and confirm that a fresh Colab session passes preparation by catalog ID.

## Dataset sources

Bug metadata and developer reference fixes come from [BugsInPy](https://github.com/soarsmu/BugsInPy). Bundled candidate patches come from [Maniple BGP32](https://github.com/PyRepair/maniple). The full catalog also indexes developer fixes from Defects4J and SWE-bench Lite.
