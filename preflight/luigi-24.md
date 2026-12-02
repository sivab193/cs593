# PatchVerifier preflight: luigi-24

- Patch ID: `BGP32/luigi-24/cfg-110111001/response_15`
- Resolved case: `luigi24-recipe`
- Generated: 2026-12-02 09:16:25 UTC
- Overall: **PASS**
- Total elapsed: 5.79 seconds

## Required checks

| Check | Outcome | Exit/status | Seconds |
| --- | --- | --- | ---: |
| Buggy version fails benchmark test | PASS | exit 1 | 1.22 |
| Candidate passes benchmark test | PASS | exit 0 | 0.38 |
| Developer fix passes benchmark test | PASS | exit 0 | 0.37 |
| Candidate smoke input returns a result | PASS | returned | 0.11 |
| Developer-fix smoke input returns a result | PASS | returned | 0.12 |

Notebook prepare-only baseline gate: **PASS**

## Buggy benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-8.3.5, pluggy-1.5.0 -- /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/buggy
collecting ... collected 1 item

test/contrib/spark_test.py::SparkSubmitTaskTest::test_run FAILED         [100%]

=================================== FAILURES ===================================
_________________________ SparkSubmitTaskTest.test_run _________________________

self = <contrib.spark_test.SparkSubmitTaskTest testMethod=test_run>
proc = <MagicMock name='Popen' id='134110488503824'>

    @with_config({'spark': {'spark-submit': ss, 'master': "yarn-client", 'hadoop-conf-dir': 'path'}})
    @patch('luigi.contrib.spark.subprocess.Popen')
    def test_run(self, proc):
        setup_run_process(proc)
        job = TestSparkSubmitTask()
        job.run()
    
>       self.assertEqual(proc.call_args[0][0],
                         ['ss-stub', '--master', 'yarn-client', '--deploy-mode', 'client', '--name', 'AppName',
                          '--class', 'org.test.MyClass', '--jars', 'jars/my.jar', '--py-files', 'file1.py,file2.py',
                          '--files', 'file1,file2', '--archives', 'archive1,archive2', '--conf', 'Prop=Value',
                          '--properties-file', 'conf/spark-defaults.conf', '--driver-memory', '4G', '--driver-java-options', '-Xopt',
                          '--driver-library-path', 'library/path', '--driver-class-path', 'class/path', '--executor-memory', '8G',
                          '--driver-cores', '8', '--supervise', '--total-executor-cores', '150', '--executor-cores', '10',
                          '--queue', 'queue', '--num-executors', '2', 'file', 'arg1', 'arg2'])
E       AssertionError: Lists differ: ['ss-[240 chars]f', '"Prop=Value"', '--properties-file', 'conf[346 chars]rg2'] != ['ss-[240 chars]f', 'Prop=Value', '--properties-file', 'conf/s[344 chars]rg2']
E       
E       First differing element 18:
E       '"Prop=Value"'
E       'Prop=Value'
E       
E       Diff is 812 characters long. Set self.maxDiff to None to see it.

test/contrib/spark_test.py:149: AssertionError
=========================== short test summary info ============================
FAILED test/contrib/spark_test.py::SparkSubmitTaskTest::test_run - AssertionE...
============================== 1 failed in 0.29s ===============================
```

## Candidate benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-8.3.5, pluggy-1.5.0 -- /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/candidate
collecting ... collected 1 item

test/contrib/spark_test.py::SparkSubmitTaskTest::test_run PASSED         [100%]

============================== 1 passed in 0.13s ===============================
```

## Fixed benchmark log (tail)

```text
============================= test session starts ==============================
platform linux -- Python 3.8.20, pytest-8.3.5, pluggy-1.5.0 -- /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/venv/bin/python
cachedir: .pytest_cache
rootdir: /content/pv-luigi-24-final/cache/luigi24-recipe-cb2075db8c04/fixed
collecting ... collected 1 item

test/contrib/spark_test.py::SparkSubmitTaskTest::test_run PASSED         [100%]

============================== 1 passed in 0.13s ===============================
```
