# PatchVerifier preflight: keras-3

- Patch ID: `BGP32/keras-3/cfg-100000011/response_15`
- Resolved case: `keras3-recipe`
- Generated: 2026-12-02 10:39:56 UTC
- Overall: **PASS**
- Total elapsed: 94.17 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 22.77 |
| Candidate passes benchmark test | PASS | exit 0 | 8.45 |
| Developer fix passes benchmark test | PASS | exit 0 | 8.79 |
| Candidate smoke input returns a result | PASS | returned | 3.05 |
| Developer-fix smoke input returns a result | PASS | returned | 2.93 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
date tensor_map.
                    for x, y, mask in zip(reference_output_tensors,
                                          output_tensors,
                                          output_masks):
                        tensor_map[x] = (y, mask)
    
        # Check that we did compute the model outputs,
        # then instantiate a new model from inputs and outputs.
        output_tensors = []
        for x in model.outputs:
>           assert x in tensor_map, 'Could not compute output ' + str(x)
E           AssertionError: Could not compute output Tensor("swap_layer_1/Identity:0", shape=(?, 4), dtype=float32)

keras/models.py:166: AssertionError
----------------------------- Captured stderr call -----------------------------
WARNING:tensorflow:From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:74: The name tf.get_default_graph is deprecated. Please use tf.compat.v1.get_default_graph instead.

WARNING:tensorflow:From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:528: The name tf.placeholder is deprecated. Please use tf.compat.v1.placeholder instead.

------------------------------ Captured log call -------------------------------
WARNING  tensorflow:module_wrapper.py:139 From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:74: The name tf.get_default_graph is deprecated. Please use tf.compat.v1.get_default_graph instead.

WARNING  tensorflow:module_wrapper.py:139 From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:528: The name tf.placeholder is deprecated. Please use tf.compat.v1.placeholder instead.
--------------------------- Captured stderr teardown ---------------------------
WARNING:tensorflow:From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:95: The name tf.reset_default_graph is deprecated. Please use tf.compat.v1.reset_default_graph instead.

WARNING:tensorflow:From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:99: The name tf.placeholder_with_default is deprecated. Please use tf.compat.v1.placeholder_with_default instead.

---------------------------- Captured log teardown -----------------------------
WARNING  tensorflow:module_wrapper.py:139 From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:95: The name tf.reset_default_graph is deprecated. Please use tf.compat.v1.reset_default_graph instead.

WARNING  tensorflow:module_wrapper.py:139 From /out/cache/keras3-recipe-fba795f05b83/buggy/keras/backend/tensorflow_backend.py:99: The name tf.placeholder_with_default is deprecated. Please use tf.compat.v1.placeholder_with_default instead.
=============================== warnings summary ===============================
/out/cache/keras3-recipe-fba795f05b83/venv/lib/python3.7/site-packages/tensorflow_core/contrib/learn/python/learn/learn_io/generator_io.py:26
  /out/cache/keras3-recipe-fba795f05b83/venv/lib/python3.7/site-packages/tensorflow_core/contrib/learn/python/learn/learn_io/generator_io.py:26: DeprecationWarning: Using or importing the ABCs from 'collections' instead of from 'collections.abc' is deprecated, and in 3.8 it will stop working
    from collections import Container

-- Docs: https://docs.pytest.org/en/latest/warnings.html
========================== slowest 20 test durations ===========================
0.02s call     tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s teardown tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s setup    tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
=========================== short test summary info ============================
FAILED tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
========================= 1 failed, 1 warning in 9.31s =========================
Using TensorFlow backend.
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.7.3, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /out/cache/keras3-recipe-fba795f05b83/venv/bin/python
cachedir: .pytest_cache
rootdir: /out/cache/keras3-recipe-fba795f05b83/candidate, inifile: pytest.ini
plugins: flaky-3.6.1, forked-1.1.3, xdist-1.32.0
gw0 I / gw1 I

[gw0] linux Python 3.7.3 cwd: /out/cache/keras3-recipe-fba795f05b83/candidate

[gw1] linux Python 3.7.3 cwd: /out/cache/keras3-recipe-fba795f05b83/candidate

[gw0] Python 3.7.3 (default, Dec  2 2026, 10:23:49)  -- [GCC 12.2.0]

[gw1] Python 3.7.3 (default, Dec  2 2026, 10:23:49)  -- [GCC 12.2.0]
gw0 [1] / gw1 [1]

scheduling tests via LoadScheduling

tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs 
[gw0] [100%] PASSED tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs 

========================== slowest 20 test durations ===========================
0.22s call     tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s teardown tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s setup    tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
============================== 1 passed in 4.79s ===============================
Using TensorFlow backend.
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.7.3, pytest-5.4.3, py-1.8.1, pluggy-0.13.1 -- /out/cache/keras3-recipe-fba795f05b83/venv/bin/python
cachedir: .pytest_cache
rootdir: /out/cache/keras3-recipe-fba795f05b83/fixed, inifile: pytest.ini
plugins: flaky-3.6.1, forked-1.1.3, xdist-1.32.0
gw0 I / gw1 I

[gw0] linux Python 3.7.3 cwd: /out/cache/keras3-recipe-fba795f05b83/fixed

[gw1] linux Python 3.7.3 cwd: /out/cache/keras3-recipe-fba795f05b83/fixed

[gw0] Python 3.7.3 (default, Dec  2 2026, 10:23:49)  -- [GCC 12.2.0]

[gw1] Python 3.7.3 (default, Dec  2 2026, 10:23:49)  -- [GCC 12.2.0]
gw0 [1] / gw1 [1]

scheduling tests via LoadScheduling

tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs 
[gw0] [100%] PASSED tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs 

========================== slowest 20 test durations ===========================
0.17s call     tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s teardown tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
0.00s setup    tests/keras/test_sequential_model.py::test_clone_functional_model_with_multi_outputs
============================== 1 passed in 5.25s ===============================
Using TensorFlow backend.
```
