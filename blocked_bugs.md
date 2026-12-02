# Blocked Teammate bugs (35 of 50)

Status as of 2026-12-02. Every bug below has an evidence report committed on `main` at `preflight/<bug>.md`.
Ready recipes are listed in `tracker_updates.csv`.

## 1. No candidate patch exists (34 bugs)

Maniple's BGP32 bundle was only run on 32 bugs; none of these is in it (0 Maniple records, 0 bundled patch IDs,
0 clean candidates). Each has a BugsInPy developer reference fix but no generated candidate to evaluate.
Tracker intake stage: Candidate sourcing.

To unblock: run a patch generator (Maniple or another tool) on these bugs, then the recipe only needs a
`candidate.patch` that passes the bug test plus a Colab validation.

| Bug | Project | Python | Benchmark test |
| --- | --- | --- | --- |
| black-2 | black | 3.8.3 | `python -m unittest -q tests.test_black.BlackTestCase.test_fmtonoff4` |
| black-4 | black | 3.8.3 | `python -m unittest -q tests.test_black.BlackTestCase.test_beginning_backslash` |
| black-5 | black | 3.8.3 | `python -m unittest -q tests.test_black.BlackTestCase.test_function_trailing_comma` |
| black-8 | black | 3.8.3 | `python -m unittest -q tests.test_black.BlackTestCase.test_comments7` |
| cookiecutter-2 | cookiecutter | 3.6.9 | `tox tests/test_hooks.py::TestFindHooks::test_find_hook  |  tox tests/test_hooks.py::TestExternalHooks::test_run_hook` |
| cookiecutter-3 | cookiecutter | 3.6.9 | `tox tests/test_read_user_choice.py::test_click_invocation` |
| fastapi-2 | fastapi | 3.8.3 | `pytest tests/test_ws_router.py::test_router_ws_depends_with_override` |
| fastapi-5 | fastapi | 3.8.3 | `pytest tests/test_filter_pydantic_sub_model.py::test_filter_sub_model` |
| fastapi-7 | fastapi | 3.8.3 | `pytest tests/test_multi_body_errors.py::test_jsonable_encoder_requiring_error` |
| fastapi-9 | fastapi | 3.8.3 | `pytest tests/test_request_body_parameters_media_type.py::test_openapi_schema` |
| httpie-2 | httpie | 3.7.3 | `pytest tests/test_redirects.py::TestRedirects::test_max_redirects` |
| httpie-4 | httpie | 3.7.3 | `pytest tests/test_regressions.py::test_Host_header_overwrite` |
| httpie-5 | httpie | 3.7.3 | `pytest tests/tests.py::TestItemParsing::test_escape_longsep` |
| luigi-1 | luigi | 3.8.3 | `pytest test/server_test.py::MetricsHandlerTest::test_get` |
| luigi-7 | luigi | 3.8.3 | `pytest test/scheduler_api_test.py::SchedulerApiTest::test_status_wont_override` |
| luigi-10 | luigi | 3.8.3 | `pytest test/scheduler_test.py::SchedulerWorkerTest::test_get_pending_tasks_with_many_done_tasks` |
| PySnooper-1 | PySnooper | 3.8.1 | `pytest -q -s tests/test_chinese.py::test_chinese` |
| PySnooper-3 | PySnooper | 3.8.1 | `pytest -q -s tests/test_pysnooper.py::test_file_output` |
| sanic-2 | sanic | 3.8.3 | `pytest tests/test_app.py::test_asyncio_server_start_serving` |
| sanic-5 | sanic | 3.8.3 | `pytest tests/test_logging.py::test_logging_modified_root_logger_config` |
| scrapy-2 | scrapy | 3.8.3 | `python -m unittest -q tests.test_utils_datatypes.LocalCacheTest.test_cache_without_limit` |
| scrapy-4 | scrapy | 3.8.3 | `python -m unittest -q tests.test_contracts.ContractsManagerTest.test_errback` |
| scrapy-9 | scrapy | 3.8.3 | `python -m unittest -q tests.test_mail.MailSenderTest.test_send_single_values_to_and_cc` |
| scrapy-12 | scrapy | 3.8.3 | `python -m unittest -q tests.test_selector.SelectorTestCase.test_selector_bad_args` |
| thefuck-2 | thefuck | 3.7.0 | `pytest tests/test_utils.py::test_get_all_executables_pathsep` |
| thefuck-5 | thefuck | 3.7.0 | `pytest tests/rules/test_git_push.py::test_match_bitbucket` |
| thefuck-6 | thefuck | 3.7.0 | `pytest tests/rules/test_git_branch_exists.py::test_get_new_command` |
| thefuck-10 | thefuck | 3.7.0 | `pytest tests/rules/test_man.py::test_get_new_command` |
| tornado-1 | tornado | 3.7.0 | `python -m unittest -q tornado.test.websocket_test.WebSocketTest.test_nodelay` |
| tornado-5 | tornado | 3.7.0 | `python -m unittest -q tornado.test.ioloop_test.TestPeriodicCallbackMath.test_clock_backwards` |
| tornado-9 | tornado | 3.7.0 | `python -m unittest -q tornado.test.httputil_test.TestUrlConcat.test_url_concat_none_params` |
| tqdm-1 | tqdm | 3.6.9 | `python3 -m pytest tqdm/tests/tests_contrib.py::test_enumerate` |
| tqdm-3 | tqdm | 3.6.9 | `python3 -m pytest tqdm/tests/tests_tqdm.py::test_bool` |
| tqdm-7 | tqdm | 3.6.9 | `python3 -m pytest tqdm/tests/tests_main.py::test_main` |

## 2. Candidates exist but none is correct (1 bug)

| Bug | Project | Python | Benchmark test | Reason | To unblock |
| --- | --- | --- | --- | --- | --- |
| pandas-168 | pandas | 3.8.3 | `pytest pandas/tests/groupby/test_groupby.py::test_groupby_axis_1` | 1,920 Maniple candidates, 0 pass the bug test: 1,514 still fail the test (exit 1), 405 error during pytest collection (exit 6), 1 usage error (exit 4) | A candidate that passes the bug test |
