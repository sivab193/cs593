# PatchVerifier preflight: pandas-168

- Generated: 2026-12-02
- Overall: **BLOCKED (no passing Maniple candidate)**
- Intake stage: Maniple screening

## Reason

Every Maniple candidate for this bug fails the benchmark test, so no
`candidate.patch` can be bundled. The Maniple bundle (`BGP32.zip`,
`BGP32/pandas/168/*/result_N.json`) holds 1,920 candidates; their recorded
result codes are:

| Result code | Candidates |
| --- | ---: |
| 0 (passes the bug test) | 0 |
| 1 | 1,514 |
| 6 | 405 |
| 4 | 1 |

The clean catalog (52,534 records) lists no candidate for `pandas` bug 168
either. A usable candidate would have to be generated, which is outside this
recipe-intake step.

## Benchmark reference

- Benchmark Python: 3.8.3
- Benchmark test: `pytest pandas/tests/groupby/test_groupby.py::test_groupby_axis_1`
- Benchmark source: https://github.com/soarsmu/BugsInPy/tree/master/projects/pandas/bugs/168
