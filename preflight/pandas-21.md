# PatchVerifier preflight: pandas-21

- Patch ID: `BGP32/pandas-21/cfg-101110111/response_16`
- Resolved case: `pandas21-recipe`
- Generated: 2026-12-02 09:42:44 UTC
- Overall: **PASS**
- Total elapsed: 954.21 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 2.77 |
| Candidate passes benchmark test | PASS | exit 0 | 2.63 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.81 |
| Candidate smoke input returns a result | PASS | returned | 0.49 |
| Developer-fix smoke input returns a result | PASS | returned | 0.47 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
orm linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/buggy/.hypothesis/examples')
rootdir: /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/buggy, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 4 items

pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[list] PASSED [ 25%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[array] FAILED [ 50%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Index] FAILED [ 75%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Series] FAILED [100%]

=================================== FAILURES ===================================
___________ TestSeriesGetitemListLike.test_getitem_no_matches[array] ___________

self = <pandas.tests.series.indexing.test_getitem.TestSeriesGetitemListLike object at 0x7c8315388250>
box = <built-in function array>

    @pytest.mark.parametrize("box", [list, np.array, pd.Index, pd.Series])
    def test_getitem_no_matches(self, box):
        # GH#33462 we expect the same behavior for list/ndarray/Index/Series
        ser = Series(["A", "B"])
    
        key = Series(["C"], dtype=object)
        key = box(key)
    
        msg = r"None of \[Index\(\['C'\], dtype='object'\)\] are in the \[index\]"
        with pytest.raises(KeyError, match=msg):
>           ser[key]
E           Failed: DID NOT RAISE <class 'KeyError'>

pandas/tests/series/indexing/test_getitem.py:91: Failed
___________ TestSeriesGetitemListLike.test_getitem_no_matches[Index] ___________

self = <pandas.tests.series.indexing.test_getitem.TestSeriesGetitemListLike object at 0x7c8315788310>
box = <class 'pandas.core.indexes.base.Index'>

    @pytest.mark.parametrize("box", [list, np.array, pd.Index, pd.Series])
    def test_getitem_no_matches(self, box):
        # GH#33462 we expect the same behavior for list/ndarray/Index/Series
        ser = Series(["A", "B"])
    
        key = Series(["C"], dtype=object)
        key = box(key)
    
        msg = r"None of \[Index\(\['C'\], dtype='object'\)\] are in the \[index\]"
        with pytest.raises(KeyError, match=msg):
>           ser[key]
E           Failed: DID NOT RAISE <class 'KeyError'>

pandas/tests/series/indexing/test_getitem.py:91: Failed
__________ TestSeriesGetitemListLike.test_getitem_no_matches[Series] ___________

self = <pandas.tests.series.indexing.test_getitem.TestSeriesGetitemListLike object at 0x7c8315fc5cd0>
box = <class 'pandas.core.series.Series'>

    @pytest.mark.parametrize("box", [list, np.array, pd.Index, pd.Series])
    def test_getitem_no_matches(self, box):
        # GH#33462 we expect the same behavior for list/ndarray/Index/Series
        ser = Series(["A", "B"])
    
        key = Series(["C"], dtype=object)
        key = box(key)
    
        msg = r"None of \[Index\(\['C'\], dtype='object'\)\] are in the \[index\]"
        with pytest.raises(KeyError, match=msg):
>           ser[key]
E           Failed: DID NOT RAISE <class 'KeyError'>

pandas/tests/series/indexing/test_getitem.py:91: Failed
=========================== short test summary info ============================
FAILED pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[array]
FAILED pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Index]
FAILED pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Series]
========================= 3 failed, 1 passed in 0.11s ==========================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/candidate, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 4 items

pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[list] PASSED [ 25%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[array] PASSED [ 50%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Index] PASSED [ 75%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Series] PASSED [100%]

============================== 4 passed in 0.05s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-21-final/cache/pandas21-recipe-cde0f2d971e3/fixed, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 4 items

pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[list] PASSED [ 25%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[array] PASSED [ 50%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Index] PASSED [ 75%]
pandas/tests/series/indexing/test_getitem.py::TestSeriesGetitemListLike::test_getitem_no_matches[Series] PASSED [100%]

============================== 4 passed in 0.04s ===============================
```
