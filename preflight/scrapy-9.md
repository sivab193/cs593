# PatchVerifier preflight: scrapy-9

- Generated: 2026-12-02
- Overall: **BLOCKED (no catalog candidate)**
- Intake stage: Candidate sourcing

## Reason

The bug has no Maniple candidate to evaluate. The full patch catalog
(`patch_dataset_catalog_final.zip`, 113,797 rows, 52,800 of them Maniple records) contains **0** records for
`scrapy` bug 9, and the clean catalog (52,534 records) also contains none.
No `candidate.patch` can be bundled without generating a new patch, which is
outside this recipe-intake step.

## Benchmark reference

- Benchmark Python: 3.8.3
- Benchmark test: `python -m unittest -q tests.test_mail.MailSenderTest.test_send_single_values_to_and_cc`
- Benchmark source: https://github.com/soarsmu/BugsInPy/tree/master/projects/scrapy/bugs/9
- Tracker note: Developer reference available. Source a candidate before evaluation.

## Next step

Source a candidate patch for the developer fix above (LLM patch generation or a
hand-written patch), then add a recipe and run the Colab preflight.
