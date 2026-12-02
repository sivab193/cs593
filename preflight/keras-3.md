# PatchVerifier preflight: keras-3

- Generated: 2026-12-02
- Overall: **BLOCKED (historical Python 3.7 environment cannot be provisioned on Colab)**
- Intake stage: Maniple screening

## Reason

The benchmark environment for this bug is Python 3.7.3 with TensorFlow 1.15.0
(BugsInPy `projects/keras/bugs/3`). TensorFlow 1.15.0 publishes wheels only for
Python 2.7 and 3.5-3.7, so the recipe pins `python: 3.7.3`. Colab's preinstalled
`uv` (0.13.5) no longer offers any CPython 3.7 download:

```text
$ uv --no-config python list --all-versions 3.7
(no output)
$ uv --no-config venv --managed-python --python 3.7.9 venv
error: No interpreter found for Python 3.7.9 in managed installations
```

The notebook's frozen setup relies on `uv` for interpreter provisioning, so the
recipe cannot be prepared on Colab as pinned. No Colab preflight was run.

## Benchmark reference

- Benchmark Python: 3.7.3
- Benchmark test: `pytest tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs`
- Benchmark source: https://github.com/soarsmu/BugsInPy/tree/master/projects/keras/bugs/3
- Candidate (uncommitted draft): Maniple `BGP32/keras-3/cfg-100000011/response_15`

## Next step

Verify the recipe in a local Linux x86_64 environment (Docker with
`python:3.7.3` and the pinned `requirements.lock`), then record that run as the
preflight evidence.
