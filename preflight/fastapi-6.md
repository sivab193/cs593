# PatchVerifier preflight: fastapi-6

- Patch ID: `BGP32/fastapi-6/cfg-100101001/response_14`
- Resolved case: `fastapi6-recipe`
- Generated: 2026-12-02 07:59:21 UTC
- Overall: **PASS**
- Total elapsed: 5.22 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 1.32 |
| Candidate passes benchmark test | PASS | exit 0 | 0.65 |
| Developer fix passes benchmark test | PASS | exit 0 | 0.66 |
| Candidate smoke input returns a result | PASS | returned | 0.40 |
| Developer-fix smoke input returns a result | PASS | returned | 0.41 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/buggy
collecting ... collected 3 items

tests/test_forms_from_non_typing_sequences.py::test_python_list_param_as_form FAILED [ 33%]
tests/test_forms_from_non_typing_sequences.py::test_python_set_param_as_form FAILED [ 66%]
tests/test_forms_from_non_typing_sequences.py::test_python_tuple_param_as_form FAILED [100%]

=================================== FAILURES ===================================
________________________ test_python_list_param_as_form ________________________

    def test_python_list_param_as_form():
        response = client.post(
            "/form/python-list", data={"items": ["first", "second", "third"]}
        )
>       assert response.status_code == 200
E       AssertionError

tests/test_forms_from_non_typing_sequences.py:29: AssertionError
________________________ test_python_set_param_as_form _________________________

    def test_python_set_param_as_form():
        response = client.post(
            "/form/python-set", data={"items": ["first", "second", "third"]}
        )
>       assert response.status_code == 200
E       AssertionError

tests/test_forms_from_non_typing_sequences.py:37: AssertionError
_______________________ test_python_tuple_param_as_form ________________________

    def test_python_tuple_param_as_form():
        response = client.post(
            "/form/python-tuple", data={"items": ["first", "second", "third"]}
        )
>       assert response.status_code == 200
E       AssertionError

tests/test_forms_from_non_typing_sequences.py:45: AssertionError
=========================== short test summary info ============================
FAILED tests/test_forms_from_non_typing_sequences.py::test_python_list_param_as_form
FAILED tests/test_forms_from_non_typing_sequences.py::test_python_set_param_as_form
FAILED tests/test_forms_from_non_typing_sequences.py::test_python_tuple_param_as_form
============================== 3 failed in 0.86s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/candidate
collecting ... collected 3 items

tests/test_forms_from_non_typing_sequences.py::test_python_list_param_as_form PASSED [ 33%]
tests/test_forms_from_non_typing_sequences.py::test_python_set_param_as_form PASSED [ 66%]
tests/test_forms_from_non_typing_sequences.py::test_python_tuple_param_as_form PASSED [100%]

============================== 3 passed in 0.33s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/fastapi-6/cache/fastapi6-recipe-ac7a4418f304/fixed
collecting ... collected 3 items

tests/test_forms_from_non_typing_sequences.py::test_python_list_param_as_form PASSED [ 33%]
tests/test_forms_from_non_typing_sequences.py::test_python_set_param_as_form PASSED [ 66%]
tests/test_forms_from_non_typing_sequences.py::test_python_tuple_param_as_form PASSED [100%]

============================== 3 passed in 0.33s ===============================
```
