# PatchVerifier preflight: thefuck-3

- Patch ID: `BGP32/thefuck-3/cfg-100010101/response_1`
- Resolved case: `thefuck3-recipe`
- Generated: 2026-12-02 07:59:12 UTC
- Overall: **PASS**
- Total elapsed: 3.01 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 0.74 |
| Candidate passes benchmark test | PASS | exit 0 | 0.42 |
| Developer fix passes benchmark test | PASS | exit 0 | 0.43 |
| Candidate smoke input returns a result | PASS | returned | 0.14 |
| Developer-fix smoke input returns a result | PASS | returned | 0.13 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-3.10.1, py-1.11.0, pluggy-0.8.1 -- /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/buggy, inifile:
plugins: mock-3.1.0
collecting ... collected 1 item

tests/shells/test_fish.py::TestFish::test_info FAILED                    [100%]

=================================== FAILURES ===================================
______________________________ TestFish.test_info ______________________________

self = <tests.shells.test_fish.TestFish object at 0x7def8f497ac0>
shell = <thefuck.shells.fish.Fish object at 0x7def8f6a0520>
Popen = <MagicMock name='Popen' id='138467859018128'>

    def test_info(self, shell, Popen):
        Popen.return_value.stdout.read.side_effect = [b'fish, version 3.5.9\n']
>       assert shell.info() == 'Fish Shell 3.5.9'
E       AssertionError

tests/shells/test_fish.py:118: AssertionError
=========================== 1 failed in 0.07 seconds ===========================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-3.10.1, py-1.11.0, pluggy-0.8.1 -- /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/candidate, inifile:
plugins: mock-3.1.0
collecting ... collected 1 item

tests/shells/test_fish.py::TestFish::test_info PASSED                    [100%]

=========================== 1 passed in 0.05 seconds ===========================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-3.10.1, py-1.11.0, pluggy-0.8.1 -- /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-wave-1/thefuck-3/cache/thefuck3-recipe-bc4e29666bd0/fixed, inifile:
plugins: mock-3.1.0
collecting ... collected 1 item

tests/shells/test_fish.py::TestFish::test_info PASSED                    [100%]

=========================== 1 passed in 0.05 seconds ===========================
```
