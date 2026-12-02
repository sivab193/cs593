# PatchVerifier preflight: pandas-34

- Patch ID: `BGP32/pandas-34/cfg-111110101/response_10`
- Resolved case: `pandas34-recipe`
- Generated: 2026-12-02 10:20:41 UTC
- Overall: **PASS**
- Total elapsed: 5.97 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 1.89 |
| Candidate passes benchmark test | PASS | exit 0 | 1.24 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.34 |
| Candidate smoke input returns a result | PASS | returned | 0.76 |
| Developer-fix smoke input returns a result | PASS | returned | 0.74 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/buggy/.hypothesis/examples')
rootdir: /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/buggy, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 1 item

pandas/tests/resample/test_datetime_index.py::test_downsample_dst_at_midnight FAILED [100%]

=================================== FAILURES ===================================
_______________________ test_downsample_dst_at_midnight ________________________

    def test_downsample_dst_at_midnight():
        # GH 25758
        start = datetime(2018, 11, 3, 12)
        end = datetime(2018, 11, 5, 12)
        index = pd.date_range(start, end, freq="1H")
        index = index.tz_localize("UTC").tz_convert("America/Havana")
        data = list(range(len(index)))
        dataframe = pd.DataFrame(data, index=index)
>       result = dataframe.groupby(pd.Grouper(freq="1D")).mean()

pandas/tests/resample/test_datetime_index.py:1451: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
pandas/core/frame.py:5828: in groupby
    return DataFrameGroupBy(
pandas/core/groupby/groupby.py:401: in __init__
    grouper, exclusions, obj = get_grouper(
pandas/core/groupby/grouper.py:508: in get_grouper
    binner, grouper, obj = key._get_grouper(obj, validate=False)
pandas/core/resample.py:1403: in _get_grouper
    r._set_binner()
pandas/core/resample.py:179: in _set_binner
    self.binner, self.grouper = self._get_binner()
pandas/core/resample.py:186: in _get_binner
    binner, bins, binlabels = self._get_binner_for_time()
pandas/core/resample.py:1003: in _get_binner_for_time
    return self.groupby._get_time_bins(self.ax)
pandas/core/resample.py:1425: in _get_time_bins
    binner = labels = date_range(
pandas/core/indexes/datetimes.py:966: in date_range
    dtarr = DatetimeArray._generate_range(
pandas/core/arrays/datetimes.py:411: in _generate_range
    arr = conversion.tz_localize_to_utc(
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

>   raise pytz.AmbiguousTimeError(
E   pytz.exceptions.AmbiguousTimeError: Cannot infer dst time from 2018-11-04 00:00:00 as there are no repeated times

pandas/_libs/tslibs/tzconversion.pyx:177: AmbiguousTimeError
=========================== short test summary info ============================
FAILED pandas/tests/resample/test_datetime_index.py::test_downsample_dst_at_midnight
============================== 1 failed in 0.68s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/candidate/.hypothesis/examples')
rootdir: /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/candidate, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 1 item

pandas/tests/resample/test_datetime_index.py::test_downsample_dst_at_midnight PASSED [100%]

============================== 1 passed in 0.08s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/venv/bin/python
cachedir: .pytest_cache
hypothesis profile 'ci' -> deadline=timedelta(milliseconds=500), suppress_health_check=[HealthCheck.too_slow], database=DirectoryBasedExampleDatabase('/content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/fixed/.hypothesis/examples')
rootdir: /content/pv-pandas-34-final/cache/pandas34-recipe-5cc017b32579/fixed, inifile: setup.cfg
plugins: hypothesis-5.15.1
collecting ... collected 1 item

pandas/tests/resample/test_datetime_index.py::test_downsample_dst_at_midnight PASSED [100%]

============================== 1 passed in 0.09s ===============================
```
