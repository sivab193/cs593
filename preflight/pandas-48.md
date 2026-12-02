# PatchVerifier preflight: pandas-48

- Patch ID: `BGP32/pandas-48/cfg-110010011/response_14`
- Resolved case: `pandas48-recipe`
- Generated: 2026-12-02 10:20:44 UTC
- Overall: **PASS**
- Total elapsed: 8.14 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 3.69 |
| Candidate passes benchmark test | PASS | exit 0 | 2.11 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.38 |
| Candidate smoke input returns a result | PASS | returned | 0.50 |
| Developer-fix smoke input returns a result | PASS | returned | 0.46 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
rror
__________ test_apply_to_nullable_integer_returns_float[var-values1] ___________

values = array([0.5, 0.5, 0.5]), dtype = <class 'numpy.int64'>, copy = False

    def safe_cast(values, dtype, copy: bool):
        """
        Safely cast the values to the dtype if they
        are equivalent, meaning floats must be equivalent to the
        ints.
    
        """
        try:
>           return values.astype(dtype, casting="safe", copy=copy)
E           TypeError: Cannot cast array from dtype('float64') to dtype('int64') according to the rule 'safe'

pandas/core/arrays/integer.py:156: TypeError

The above exception was the direct cause of the following exception:

values = {'a': [1, 1, 2, 2, 3, 3], 'b': [1, 2, 1, 2, 1, 2]}, function = 'var'

    @pytest.mark.parametrize(
        "values",
        [
            {
                "a": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "b": [1, pd.NA, 2, 1, pd.NA, 2, 1, pd.NA, 2],
            },
            {"a": [1, 1, 2, 2, 3, 3], "b": [1, 2, 1, 2, 1, 2]},
        ],
    )
    @pytest.mark.parametrize("function", ["mean", "median", "var"])
    def test_apply_to_nullable_integer_returns_float(values, function):
        # https://github.com/pandas-dev/pandas/issues/32219
        output = 0.5 if function == "var" else 1.5
        arr = np.array([output] * 3, dtype=float)
        idx = pd.Index([1, 2, 3], dtype=object, name="a")
        expected = pd.DataFrame({"b": arr}, index=idx)
    
        groups = pd.DataFrame(values, dtype="Int64").groupby("a")
    
>       result = getattr(groups, function)()

pandas/tests/groupby/test_function.py:1630: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
pandas/core/groupby/groupby.py:1294: in var
    return self._cython_agg_general(
pandas/core/groupby/generic.py:994: in _cython_agg_general
    agg_blocks, agg_items = self._cython_agg_blocks(
pandas/core/groupby/generic.py:1083: in _cython_agg_blocks
    result = type(block.values)._from_sequence(
pandas/core/arrays/integer.py:358: in _from_sequence
    return integer_array(scalars, dtype=dtype, copy=copy)
pandas/core/arrays/integer.py:144: in integer_array
    values, mask = coerce_to_array(values, dtype=dtype, copy=copy)
pandas/core/arrays/integer.py:261: in coerce_to_array
    values = safe_cast(values, dtype, copy=False)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

values = array([0.5, 0.5, 0.5]), dtype = <class 'numpy.int64'>, copy = False

    def safe_cast(values, dtype, copy: bool):
        """
        Safely cast the values to the dtype if they
        are equivalent, meaning floats must be equivalent to the
        ints.
    
        """
        try:
            return values.astype(dtype, casting="safe", copy=copy)
        except TypeError as err:
    
            casted = values.astype(dtype, copy=copy)
            if (casted == values).all():
                return casted
    
>           raise TypeError(
                f"cannot safely cast non-equivalent {values.dtype} to {np.dtype(dtype)}"
            ) from err
E           TypeError: cannot safely cast non-equivalent float64 to int64

pandas/core/arrays/integer.py:163: TypeError
=========================== short test summary info ============================
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values0]
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values1]
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values0]
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values1]
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values0]
FAILED pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values1]
============================== 6 failed in 2.01s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/candidate, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 6 items

pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values0] PASSED [ 16%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values1] PASSED [ 33%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values0] PASSED [ 50%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values1] PASSED [ 66%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values0] PASSED [ 83%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values1] PASSED [100%]

============================== 6 passed in 0.31s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-48-final/cache/pandas48-recipe-07ebfc094eba/fixed, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 6 items

pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values0] PASSED [ 16%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[mean-values1] PASSED [ 33%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values0] PASSED [ 50%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[median-values1] PASSED [ 66%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values0] PASSED [ 83%]
pandas/tests/groupby/test_function.py::test_apply_to_nullable_integer_returns_float[var-values1] PASSED [100%]

============================== 6 passed in 0.19s ===============================
```
