# PatchVerifier preflight: pandas-88

- Patch ID: `BGP32/pandas-88/cfg-101000111/response_6`
- Resolved case: `pandas-88-recipe`
- Generated: 2026-12-02 09:47:07 UTC
- Overall: **PASS**
- Total elapsed: 26.41 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 12.57 |
| Candidate passes benchmark test | PASS | exit 0 | 3.45 |
| Developer fix passes benchmark test | PASS | exit 0 | 4.24 |
| Candidate smoke input returns a result | PASS | returned | 3.79 |
| Developer-fix smoke input returns a result | PASS | returned | 2.34 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
 # calling obj.__getattr__('x').
    
        if (
            name in self._internal_names_set
            or name in self._metadata
            or name in self._accessors
        ):
>           return object.__getattribute__(self, name)
E           AttributeError: 'Series' object has no attribute 'columns'

pandas/core/generic.py:5160: AttributeError
____________ TestPivotTable.test_pivot_table_multiindex_only[cols2] ____________

self = <pandas.tests.reshape.test_pivot.TestPivotTable object at 0x7c00f1529790>
cols = (1, 'b')

    @pytest.mark.parametrize("cols", [(1, 2), ("a", "b"), (1, "b"), ("a", 1)])
    def test_pivot_table_multiindex_only(self, cols):
        # GH 17038
        df2 = DataFrame({cols[0]: [1, 2, 3], cols[1]: [1, 2, 3], "v": [4, 5, 6]})
    
>       result = df2.pivot_table(values="v", columns=cols)

pandas/tests/reshape/test_pivot.py:953: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
pandas/core/frame.py:6101: in pivot_table
    return pivot_table(
pandas/core/reshape/pivot.py:173: in pivot_table
    and (table.columns.nlevels > 1)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self =    1  b
v  1  1    4
   2  2    5
   3  3    6
dtype: int64
name = 'columns'

    def __getattr__(self, name: str):
        """After regular attribute access, try looking up the name
        This allows simpler access to columns for interactive use.
        """
    
        # Note: obj.x will always call obj.__getattribute__('x') prior to
        # calling obj.__getattr__('x').
    
        if (
            name in self._internal_names_set
            or name in self._metadata
            or name in self._accessors
        ):
>           return object.__getattribute__(self, name)
E           AttributeError: 'Series' object has no attribute 'columns'

pandas/core/generic.py:5160: AttributeError
____________ TestPivotTable.test_pivot_table_multiindex_only[cols3] ____________

self = <pandas.tests.reshape.test_pivot.TestPivotTable object at 0x7c00f1630a00>
cols = ('a', 1)

    @pytest.mark.parametrize("cols", [(1, 2), ("a", "b"), (1, "b"), ("a", 1)])
    def test_pivot_table_multiindex_only(self, cols):
        # GH 17038
        df2 = DataFrame({cols[0]: [1, 2, 3], cols[1]: [1, 2, 3], "v": [4, 5, 6]})
    
>       result = df2.pivot_table(values="v", columns=cols)

pandas/tests/reshape/test_pivot.py:953: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
pandas/core/frame.py:6101: in pivot_table
    return pivot_table(
pandas/core/reshape/pivot.py:173: in pivot_table
    and (table.columns.nlevels > 1)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self =    a  1
v  1  1    4
   2  2    5
   3  3    6
dtype: int64
name = 'columns'

    def __getattr__(self, name: str):
        """After regular attribute access, try looking up the name
        This allows simpler access to columns for interactive use.
        """
    
        # Note: obj.x will always call obj.__getattribute__('x') prior to
        # calling obj.__getattr__('x').
    
        if (
            name in self._internal_names_set
            or name in self._metadata
            or name in self._accessors
        ):
>           return object.__getattribute__(self, name)
E           AttributeError: 'Series' object has no attribute 'columns'

pandas/core/generic.py:5160: AttributeError
=========================== short test summary info ============================
FAILED pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols0]
FAILED pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols1]
FAILED pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols2]
FAILED pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols3]
============================== 4 failed in 8.11s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/candidate, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 4 items

pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols0] PASSED [ 25%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols1] PASSED [ 50%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols2] PASSED [ 75%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols3] PASSED [100%]

============================== 4 passed in 0.44s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-88-final/cache/pandas-88-recipe-3d2441487265/fixed, inifile: setup.cfg
plugins: hypothesis-5.5.4
collecting ... collected 4 items

pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols0] PASSED [ 25%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols1] PASSED [ 50%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols2] PASSED [ 75%]
pandas/tests/reshape/test_pivot.py::TestPivotTable::test_pivot_table_multiindex_only[cols3] PASSED [100%]

============================== 4 passed in 0.58s ===============================
```
