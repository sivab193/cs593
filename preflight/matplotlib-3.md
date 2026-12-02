# PatchVerifier preflight: matplotlib-3

- Patch ID: `BGP32/matplotlib-3/cfg-110111111/response_2`
- Resolved case: `matplotlib3-recipe`
- Generated: 2026-12-02 09:20:55 UTC
- Overall: **PASS**
- Total elapsed: 123.23 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 2.75 |
| Candidate passes benchmark test | PASS | exit 0 | 1.86 |
| Developer fix passes benchmark test | PASS | exit 0 | 1.25 |
| Candidate smoke input returns a result | PASS | returned | 0.27 |
| Developer-fix smoke input returns a result | PASS | returned | 0.26 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/buggy, inifile: pytest.ini
collecting ... collected 1 item

lib/matplotlib/tests/test_marker.py::test_marker_fillstyle FAILED        [100%]

=================================== FAILURES ===================================
____________________________ test_marker_fillstyle _____________________________

    def test_marker_fillstyle():
        marker_style = markers.MarkerStyle(marker='o', fillstyle='none')
        assert marker_style.get_fillstyle() == 'none'
>       assert not marker_style.is_filled()
E       AssertionError

lib/matplotlib/tests/test_marker.py:13: AssertionError
=========================== short test summary info ============================
FAILED lib/matplotlib/tests/test_marker.py::test_marker_fillstyle - Assertion...
============================== 1 failed in 1.33s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/candidate, inifile: pytest.ini
collecting ... collected 1 item

lib/matplotlib/tests/test_marker.py::test_marker_fillstyle PASSED        [100%]

============================== 1 passed in 0.71s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.2, py-1.8.1, pluggy-0.13.1 -- /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-matplotlib-3-final/cache/matplotlib3-recipe-cc64607fa997/fixed, inifile: pytest.ini
collecting ... collected 1 item

lib/matplotlib/tests/test_marker.py::test_marker_fillstyle PASSED        [100%]

============================== 1 passed in 0.72s ===============================
```
