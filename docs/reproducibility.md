# Reproducing the PatchVerifier experiments

This repository contains the PatchVerifier notebook, case recipes, catalog metadata,
runner scripts, tests, and final evaluation summaries.

## Fastest path: Google Colab

1. Open [`notebooks/PatchVerifier.ipynb`](../notebooks/PatchVerifier.ipynb) in Colab.
2. Upload [`dist/patchverifier_colab_assets.zip`](../dist/patchverifier_colab_assets.zip)
   in Section 1 and load the assets.
3. Configure the model in Section 2. Supply the API key through Colab Secrets as
   `GENAI_API_KEY`; never commit credentials.
4. Use Section 7 with `PREPARE_ONLY = True` to validate the selected catalog IDs.
5. Set `PREPARE_ONLY = False` to run generation and verification. Section 8
   inspects flagged differences and exports a batch ZIP.
6. Merge exported batch ZIPs in Section 6 and retain them with the experiment
   record for auditability.

The evaluation configuration uses the `qwen3.8:27b` LLM through Purdue GenAI Studio,
seed `42`, and up to five inputs per condition. Use a unique batch name for every
run and retain the exported ZIP for auditability.

## Local checks and analysis

Use Python 3.10+ in an isolated environment, install the dependencies required by
the selected case adapter, then run:

```bash
python -m pytest -q
# Or with the standard library if pytest is not installed:
python -m unittest discover -s tests -q
python tools/validate_recipe.py --help
python tools/preflight_recipes.py --help
```

The catalog and recipe sources are in [`assets/`](../assets/) and
[`catalog/`](../catalog/). The scripts in [`tools/`](../tools/) import and resolve
catalog data, run preflight checks, and screen candidates. Existing CSV summaries
in [`results/`](../results/) are reviewed condition-level outputs; they should not be mixed
across providers or configurations without recording the difference.

## Reproducibility and provenance

- Candidate patches and case metadata are bundled in the assets archive.
- Developer fixes and bug metadata are sourced from BugsInPy and the Maniple
  replication package; see the root README and `catalog/README.md`.
- Keep raw batch ZIPs and the generated `batch.json`/`runs/` files with each
  experiment. These contain the patch ID, condition, inputs, candidate output,
  reference output, and observations needed for independent review.
- Do not commit API keys, local virtual environments, caches, or generated secrets.
