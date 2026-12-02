# PatchVerifier preflight: pandas-101

- Patch ID: `BGP32/pandas-101/cfg-100010001/response_16`
- Resolved case: `pandas-101-recipe`
- Generated: 2026-12-02 10:18:50 UTC
- Overall: **PASS**
- Total elapsed: 1009.40 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 4.05 |
| Candidate passes benchmark test | PASS | exit 0 | 1.96 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.85 |
| Candidate smoke input returns a result | PASS | returned | 0.47 |
| Developer-fix smoke input returns a result | PASS | returned | 0.47 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/buggy/.hypothesis/examples')
rootdir: /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/buggy, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 2 items

pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val0] FAILED [ 50%]
pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val1] FAILED [100%]

=================================== FAILURES ===================================
_______________________ test_astype_nansafe[int64-val0] ________________________

val = numpy.datetime64('NaT'), typ = <class 'numpy.int64'>

    @pytest.mark.parametrize("val", [np.datetime64("NaT"), np.timedelta64("NaT")])
    @pytest.mark.parametrize("typ", [np.int64])
    def test_astype_nansafe(val, typ):
        arr = np.array([val])
    
        msg = "Cannot convert NaT values to integer"
        with pytest.raises(ValueError, match=msg):
>           astype_nansafe(arr, dtype=typ)
E           Failed: DID NOT RAISE <class 'ValueError'>

pandas/tests/dtypes/test_common.py:723: Failed
_______________________ test_astype_nansafe[int64-val1] ________________________

val = numpy.timedelta64('NaT'), typ = <class 'numpy.int64'>

    @pytest.mark.parametrize("val", [np.datetime64("NaT"), np.timedelta64("NaT")])
    @pytest.mark.parametrize("typ", [np.int64])
    def test_astype_nansafe(val, typ):
        arr = np.array([val])
    
        msg = "Cannot convert NaT values to integer"
        with pytest.raises(ValueError, match=msg):
>           astype_nansafe(arr, dtype=typ)
E           Failed: DID NOT RAISE <class 'ValueError'>

pandas/tests/dtypes/test_common.py:723: Failed
=========================== short test summary info ============================
FAILED pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val0] - ...
FAILED pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val1] - ...
============================== 2 failed in 0.29s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/candidate, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 2 items

pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val0] PASSED [ 50%]
pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val1] PASSED [100%]

============================== 2 passed in 0.14s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-101-final/cache/pandas-101-recipe-280f060d4c10/fixed, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 2 items

pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val0] PASSED [ 50%]
pandas/tests/dtypes/test_common.py::test_astype_nansafe[int64-val1] PASSED [100%]

============================== 2 passed in 0.14s ===============================
```
