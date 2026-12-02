# PatchVerifier preflight: pandas-84

- Patch ID: `BGP32/pandas-84/cfg-100111111/response_29`
- Resolved case: `pandas84-recipe`
- Generated: 2026-12-02 09:42:02 UTC
- Overall: **PASS**
- Total elapsed: 909.55 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 3.00 |
| Candidate passes benchmark test | PASS | exit 0 | 1.52 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.46 |
| Candidate smoke input returns a result | PASS | returned | 0.48 |
| Developer-fix smoke input returns a result | PASS | returned | 0.45 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/buggy/.hypothesis/examples')
rootdir: /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/buggy, inifile: setup.cfg
plugins: hypothesis-5.16.0
collecting ... collected 1 item

pandas/tests/frame/test_reshape.py::TestDataFrameReshape::test_unstack_tuplename_in_multiindex FAILED [100%]

=================================== FAILURES ===================================
__________ TestDataFrameReshape.test_unstack_tuplename_in_multiindex ___________

self = MultiIndex([('a', 1),
            ('a', 2),
            ('a', 3),
            ('b', 1),
            ('b', 2),
        ...('b', 3),
            ('c', 1),
            ('c', 2),
            ('c', 3)],
           names=[('A', 'a'), ('B', 'b')])
level = 'A'

    def _get_level_number(self, level) -> int:
        count = self.names.count(level)
        if (count > 1) and not is_integer(level):
            raise ValueError(
                f"The name {level} occurs multiple times, use a level number"
            )
        try:
>           level = self.names.index(level)
E           ValueError: 'A' is not in list

pandas/core/indexes/multi.py:1286: ValueError

During handling of the above exception, another exception occurred:

self = <pandas.tests.frame.test_reshape.TestDataFrameReshape object at 0x7b80f09bcdf0>

    def test_unstack_tuplename_in_multiindex(self):
        # GH 19966
        idx = pd.MultiIndex.from_product(
            [["a", "b", "c"], [1, 2, 3]], names=[("A", "a"), ("B", "b")]
        )
        df = pd.DataFrame({"d": [1] * 9, "e": [2] * 9}, index=idx)
>       result = df.unstack(("A", "a"))

pandas/tests/frame/test_reshape.py:345: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
pandas/core/frame.py:6434: in unstack
    return unstack(self, level, fill_value)
pandas/core/reshape/reshape.py:398: in unstack
    return _unstack_multiple(obj, level, fill_value=fill_value)
pandas/core/reshape/reshape.py:320: in _unstack_multiple
    clocs = [index._get_level_number(i) for i in clocs]
pandas/core/reshape/reshape.py:320: in <listcomp>
    clocs = [index._get_level_number(i) for i in clocs]
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = MultiIndex([('a', 1),
            ('a', 2),
            ('a', 3),
            ('b', 1),
            ('b', 2),
        ...('b', 3),
            ('c', 1),
            ('c', 2),
            ('c', 3)],
           names=[('A', 'a'), ('B', 'b')])
level = 'A'

    def _get_level_number(self, level) -> int:
        count = self.names.count(level)
        if (count > 1) and not is_integer(level):
            raise ValueError(
                f"The name {level} occurs multiple times, use a level number"
            )
        try:
            level = self.names.index(level)
        except ValueError:
            if not is_integer(level):
>               raise KeyError(f"Level {level} not found")
E               KeyError: 'Level A not found'

pandas/core/indexes/multi.py:1289: KeyError
=========================== short test summary info ============================
FAILED pandas/tests/frame/test_reshape.py::TestDataFrameReshape::test_unstack_tuplename_in_multiindex
============================== 1 failed in 0.43s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/candidate, inifile: setup.cfg
plugins: hypothesis-5.16.0
collecting ... collected 1 item

pandas/tests/frame/test_reshape.py::TestDataFrameReshape::test_unstack_tuplename_in_multiindex PASSED [100%]

============================== 1 passed in 0.07s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-84-final/cache/pandas84-recipe-4b3bcdafc95e/fixed, inifile: setup.cfg
plugins: hypothesis-5.16.0
collecting ... collected 1 item

pandas/tests/frame/test_reshape.py::TestDataFrameReshape::test_unstack_tuplename_in_multiindex PASSED [100%]

============================== 1 passed in 0.07s ===============================
```
