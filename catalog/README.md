# Patch catalog

The raw catalog has 113,797 rows. The clean catalog has 52,534 rows,
including 50,869 Maniple candidate IDs.

The notebook resolves 772 bundled Maniple IDs through the catalog index
and registered cases. The clean sweep lists 711 IDs
that match the clean catalog. Additional candidates need patch files, recipe
support, or preflight before use.

The [additional candidates manifest](additional_candidates.csv) records the
75 additional candidates and how each archived patch was materialized.
Candidates were screened for applicability, valid Python, and distinct
code within each bug. Run Section 7 with PREPARE_ONLY enabled before using
any newly bundled patch in the study.
