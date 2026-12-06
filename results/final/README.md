# Final 115-patch evaluation

This archive contains the completed BugsInPy/Maniple cohort analyzed in the [final report](../../report/PatchVerifier_Final_Report.pdf). It includes 115 distinct candidate patch IDs across 26 BugsInPy bugs. Each candidate passed the configured original benchmark checks before the added-input evaluation.

| File | Contents |
| --- | --- |
| [cohort.csv](cohort.csv) | One row per candidate. `patch` is the exact Maniple ID, `bug` is the BugsInPy bug ID, `case` is the archive directory name, `dataset` records the run's cohort origin, and `batch` records the source export. |
| [patchverifier-reviewed-batches.zip](patchverifier-reviewed-batches.zip) | The 115 saved runs, with baseline results, condition prompts and inputs, candidate/reference outputs, runtime, token usage, and review verdicts. |
| [patchverifier-correctness-labels.csv](patchverifier-correctness-labels.csv) | The patch-level labels used for recall, precision, and false rejection, with evidence and patch hashes. This is separate from the input-level verdicts in the run archive. |

## Recompute the final results

From the repository root:

```sh
python3 tools/reproduce_final_report.py > reproduced-final-results.json
```

The script uses Python's standard library and reads the ZIP in place. It computes patch detection from the saved input verdicts and uses the separate correctness labels for label-dependent metrics. Each two-number metric is a numerator and denominator. Original-check precision has a zero denominator and is undefined. Ambiguous and invalid inputs do not count as detections. The bootstrap samples whole bugs with replacement, using 10,000 replicates and seed 42. The pairs in the JSON are ordered patch-blind then patch-aware.

Expected checks on the full cohort:

| Quantity | Expected |
| --- | ---: |
| Correctness labels | 82 incorrect, 32 correct, 1 uncertain |
| Detected by any added-input method | 30 |
| Detected by blind / aware / random | 15 / 16 / 17 |
| Blind / aware / random recall | 15/82, 16/82, 17/82 |
| Blind / aware / random usable inputs | 430/545, 435/570, 495/575 |
| Blind / aware model tokens | 167,242 / 231,807 |
| Paired aware-minus-blind detection rate | +0.9 percentage points |
| 95% bug-cluster bootstrap interval | −13.7 to +14.5 percentage points |

The original result is reproducible from saved runs without a Purdue API key. To generate fresh inputs, use the [Colab workflow](../../README.md#run-the-four-case-pilot-in-google-colab) with the cohort's full patch IDs, the Purdue GenAI Studio model ID `qwen3.8:27b`, and the five-input cap. Fresh inference can yield different inputs. The saved requests and per-case metadata document the exact archived configuration.
