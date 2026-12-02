# PatchVerifier preflight: pandas-122

- Patch ID: `BGP32/pandas-122/cfg-101111001/response_28`
- Resolved case: `pandas-122-recipe`
- Generated: 2026-12-02 10:19:24 UTC
- Overall: **PASS**
- Total elapsed: 1038.55 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 3.24 |
| Candidate passes benchmark test | PASS | exit 0 | 2.04 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.75 |
| Candidate smoke input returns a result | PASS | returned | 0.71 |
| Developer-fix smoke input returns a result | PASS | returned | 0.61 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/buggy/.hypothesis/examples')
rootdir: /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/buggy, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 1 item

pandas/tests/internals/test_internals.py::test_dataframe_not_equal FAILED [100%]

=================================== FAILURES ===================================
___________________________ test_dataframe_not_equal ___________________________

    def test_dataframe_not_equal():
        # see GH28839
        df1 = pd.DataFrame({"a": [1, 2], "b": ["s", "d"]})
        df2 = pd.DataFrame({"a": ["s", "d"], "b": [1, 2]})
>       assert df1.equals(df2) is False
E       AssertionError

pandas/tests/internals/test_internals.py:1306: AssertionError
=========================== short test summary info ============================
FAILED pandas/tests/internals/test_internals.py::test_dataframe_not_equal - A...
============================== 1 failed in 0.22s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/candidate, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 1 item

pandas/tests/internals/test_internals.py::test_dataframe_not_equal PASSED [100%]

============================== 1 passed in 0.05s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-122-final/cache/pandas-122-recipe-85db0e7bd4fb/fixed, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 1 item

pandas/tests/internals/test_internals.py::test_dataframe_not_equal PASSED [100%]

============================== 1 passed in 0.05s ===============================
```
