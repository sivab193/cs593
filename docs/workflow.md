# PatchVerifier team setup

Share PatchVerifier.ipynb and patchverifier_colab_assets.zip. Each person opens
their own notebook copy and uploads the same asset archive in the first cell.

## First run

1. Open Google Colab, upload the notebook, and use a standard CPU runtime.
2. Run the setup and configuration cells in replay mode. Run the workflow cell
   to see the saved midpoint inputs, real Scrapy observations, and baseline
   logs. Replay skips dependency installation, API calls, and new execution.
3. Create a Groq Free API key, check the account's limits, and add it as a
   Colab secret named GROQ_API_KEY. Grant notebook access to that secret.
4. Set MODE = "live" and run the configuration and workflow cells. The
   notebook installs uv, creates the pinned Python environment, checks out the
   two Scrapy revisions, applies the candidate diff, and runs the baseline.
   Once the baseline passes, it calls Groq twice and runs all three input sets
   in the candidate and developer-fixed checkouts. Save the output promptly.
5. Review any proposed fault or unresolved mismatch using its row key. For
   Scrapy, inspect the normalized URL, parsed hostname, and returned header
   block. Compare the preserved behavior against the requirements. An
   environment-sensitive IPv6 result is ambiguous by default. Review verdicts
   require an evidence note. Export the run with the download cell.

OpenRouter is a backup. Set PROVIDER to "openrouter", set MODEL to a specific
available :free model ID, and add OPENROUTER_API_KEY to Colab secrets. Each
live batch should use one configuration. If switching, rerun both treatments
for all cases that will be included in the same comparison.

If a request fails after the first condition succeeds, rerunning the same
folder uses the stored successful response. If a model returns malformed
output, the response is saved and the run stops. Record the failure before
starting a fresh run ID for a full pair. The seed controls the random sampler.
Hosted LLM responses may vary on repeat calls. Keep the raw responses.

The shared generation prompt is in assets/generator_prompt.txt. It adapts
the team’s PatchVerifier prompt to the five-input budget. Each model test
includes an input, category and rationale. The verifier computes expected
behavior independently. Version 3 runs must be collected as a new batch
because the inputs and instructions differ from the earlier workflow version.

## Add a case

Use assets/cases.json and assets/scrapy29 as templates. Add a new case ID for
each patch. Include the pinned repository revisions, test file and unittest
targets, verified patch provenance, supported label and evidence, and a
Python/dependency lock. If the buggy test raises a different exception,
set buggy_failure_marker to the expected diagnostic. Keep original.py.txt
and existing-tests.py.txt suitable for the shared prompt, and put the task
contract in description.txt. Inputs use strings, including encoded strings if
a case needs structured data. Use a generic policy name for a new case so
differences require manual review.

The case adapter runs in a checkout, reads a JSON array using --inputs,
and writes JSON with a rows array in input order. Each row includes input,
stage, and status, plus an observed value or exception. Mark rejected inputs
with the stage "Request construction". For a random baseline, provide
sampler.py with sample(rng, budget) returning strings from a documented
distribution. The bundled Scrapy sampler samples schemes uniformly and
varies hostname and path. Record this distribution when presenting results.

The starter targets Python cases with unittest or pytest. A case with different setup or
tests needs its own adapter and baseline changes. Check every new case before
assigning it. If Colab cannot reproduce the historical environment, preserve
the pinned environment in a verified local Linux/Docker run. The packaged
runner can also be called in a local Linux environment with git and uv, via
workflow.evaluate with explicit parameters. Windows users can use WSL.

Projects with compiled extensions (pandas, matplotlib) list `build_commands`
in their case entry. The runner substitutes `{python}` with the pinned
interpreter and runs each command in every checkout. Set `build_timeout` in
seconds when a build needs longer than the default 900. With
`share_build_artifacts` set, the runner builds the developer-fixed checkout
once and copies the untracked files that the build wrote into the source tree
(shared objects and generated data files, outside `build/` and cache folders)
into the buggy and candidate checkouts; it first verifies that the tracked
compiled sources and build files are identical, and otherwise builds each
checkout separately. Avoid parallel builds (`-j`) for numpy.distutils
projects whose extensions define different macros (for example matplotlib),
because the parallel build can mix per-extension macros.
A case entry may also set an `environment` map of extra variables for the
build commands, the baseline tests and the adapter, for example
`MPLBACKEND=Agg` or `CFLAGS=-Wno-array-bounds` (pandas compiles with
`-Werror`, which newer compilers trip on Cython-generated sources), and
`test_runner_args`, a list of extra arguments inserted before the test target
when the runner is pytest, for example `["-W", "ignore:invalid escape sequence"]`.

## Run in parallel and merge

Distribute one version of the assets archive and one assignment list. Run
both conditions for each assigned patch. Use a separate output folder for
each case/seed and export its zip. The coordinator uploads the exported zips
in the notebook's merge cell. Replay runs are kept out of the experiment;
missing pairs, duplicate case/seed combinations, and configuration mismatch
are reported. An unresolved review produces a pending verdict in the CSV.

Use one trial per case for a straightforward patch-level summary. If you
repeat trials, decide how to aggregate them by patch before reporting recall.
Report detection recall and false rejection only for independently labeled
patches. A developer fix run against itself can check the runner but does
not establish a false-rejection rate on independent correct patches. The
bundled starter has one incorrect candidate and no correct-candidate set.

## Provenance

BugsInPy Scrapy 29 supplies the buggy and fixed revisions and the regression
test selection. The candidate is Maniple BGP32/scrapy/29/100110001/response_23.patch,
converted to a Git diff against the buggy revision. The original, candidate,
and developer-fixed code are used for local regression testing. The archived
results come from the team's Python 3.8.20 Docker midpoint run. The live
configuration pins the dependency versions recorded for that run.

## Black 10 starter case

Use the shared ZIP, select black10-response2, and run in live mode.
The adapter formats Python snippets using the formatter in each checkout.
It preserves input whitespace, including a normal trailing newline, and marks
invalid syntax as excluded. The sampler varies indentation and comment location.
The baseline for this case is the single BugsInPy comment-indentation test.
The candidate's label is uncertain until independently reviewed.

## Batch mode for teammates

Open the updated notebook and load the matching assets. Run sections 1 and 2,
then use section 7 with your assigned case IDs and a unique BATCH_NAME.
The batch runs live and reuses the existing experiment configuration. It saves
status and artifacts per case. Rerunning in the same Colab runtime with the
same name skips completed cases. Cases that already saved a valid provider
response reuse it. A rate limit pauses the batch. A malformed response stays
in the record. For a fresh pair on that case, use a new batch name containing
only that case and record the retry.

In section 8, inspect unresolved observations, add decisions if needed,
and download one batch ZIP. The coordinator can upload batch ZIPs and
single-case ZIPs together in section 6. Completed runs are included and
failed cases appear only in batch status. Avoid submitting two copies of
the same case and seed. Colab storage is tied to its runtime, so download
the archive before disconnecting.

## Run by final catalog patch ID

In the notebook's section 7, paste full IDs such as
BGP32/scrapy-29/cfg-100000001/response_30 into PATCH_IDS. Run with
PREPARE_ONLY=True first. This validates checkout, patch application, baseline,
and a candidate/reference smoke input without reading any provider key.
Switch PREPARE_ONLY to False to run the batch. Purdue RCAC is the default
provider, qwen3.8:27b is the default model, and the Colab secret is
GENAI_API_KEY. Use a fresh batch name for a new experiment.

The asset ZIP supports 772 Maniple patch IDs across 29 bugs.
The default smoke batch exercises the URL, Python formatter, multiple
regression files, and pytest paths. Use CLEAN_BUG_ID for the bundled
clean-catalog candidates for a specific bug.
Function-relative patches are applied only if every old hunk matches
uniquely. New imports start with an uncertain correctness label.
The archived patches are a pool for screening. Other bug IDs, other
Maniple archives, Defects4J and SWE-bench need additional recipes,
artifacts, or adapters.

### Luigi 22

Start with `BGP32/luigi-22/cfg-110110101/response_14` in Section 7.
The Python 3.8.20 preflight reproduced the original TypeError and
passed the benchmark test on both the candidate and developer fix, locally
and in a hosted Colab CPU session on December 2, 2026.
The separate smoke check uses an explicit last-active timestamp of zero
with a ten-second disconnect delay. The candidate substituted the current
time and kept the worker, while the developer fix preserved zero and
reported the worker eligible for pruning. Preflight records both values.
This hand-written check is setup evidence and is outside the generated
test results. Run preflight for each additional Luigi candidate you select.

RCAC qwen3.8:27b requests now include a JSON schema for the tests payload.
Use a fresh batch name with this schema and apply it to both conditions.
Previous free-form RCAC runs use different request settings and should
remain separate from the new batch. The runner saves raw responses and
logs the API finish reason when generation cannot be parsed.

## Validate a wave of new recipes

Register one representative candidate for each drafted bug and rebuild the
assets ZIP. With the official Colab CLI already signed in, run the helper
from the repository root:

```bash
python3 tools/preflight_recipes.py --assets dist/patchverifier_colab_assets.zip \
  --session recipe-wave-1 --out /tmp/patchverifier-recipe-wave-1 \
  'BGP32/luigi-22/cfg-110110101/response_14'
```

Add more patch IDs to check more recipes. Each gets the same setup, baseline,
and candidate/reference smoke check as Section 7. The helper uses one CPU
session, proceeds to the next case after a recipe failure, downloads
`evidence.zip` and stops the session. It records the assets ZIP checksum,
per-case status, and available baseline and smoke logs. Use a new session
name and output directory for a revised wave. Publish the validated assets
and update the tracker once the checks pass.

## Automatic confirmation and grouped review

The Scrapy rule scrapy-missing-https-host-v1 confirms a fault only when the
two versions return a representation for the same normalized HTTPS URL and
parsed hostname, and removing the single expected Host line from the fixed
output makes the outputs identical. The verdict records its rule ID and both
raw outcomes. Port differences still go to review. Missing parsed IPv6
hostnames remain ambiguous.

Section 8 groups identical candidate/reference evidence within each case.
Check the inputs listed in a group before giving one verdict to all members.
Individual row keys still work. The summary CSV reports auto_confirmed_inputs.
Older bundles retain their recorded verdicts and do not need new API calls.
