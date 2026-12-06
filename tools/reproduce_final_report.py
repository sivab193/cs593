#!/usr/bin/env python3
"""Recompute the final-report statistics from the archived runs and verdicts."""

import argparse
import csv
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ("original", "blind", "aware", "random")
USABLE = {"agreement", "allowed", "confirmed_fault"}


def read_json(archive, name):
    return json.loads(archive.read(name))


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def load_runs(data):
    cohort = csv_rows(data / "cohort.csv")
    label_rows = csv_rows(data / "patchverifier-correctness-labels.csv")
    labels = {row["Full patch ID"]: row["Label"] for row in label_rows}
    if len(cohort) != len(labels) or len(labels) != len(label_rows):
        raise ValueError("The cohort and labels must contain one row per patch.")
    with ZipFile(data / "patchverifier-reviewed-batches.zip") as archive:
        members = set(archive.namelist())
        batch = read_json(archive, "batch.json")
        case_ids = {row["case"] for row in cohort}
        if len(case_ids) != len(cohort) or case_ids != set(batch["cases"]):
            raise ValueError("The archive and cohort must contain the same unique cases.")
        for row in cohort:
            patch, case = row["patch"], row["case"]
            prefix = f"runs/{case}/"
            meta = read_json(archive, prefix + "metadata.json")
            baseline = read_json(archive, prefix + "baseline.json")
            if batch["cases"][case]["status"] != "complete" or not baseline["passed"]:
                raise ValueError(f"{case} did not complete baseline and live execution.")
            archived_id = meta["case_spec"].get("catalog_patch_id")
            if meta["case_id"] != case or archived_id not in (None, patch):
                raise ValueError(f"Case metadata disagrees with the cohort for {patch}.")
            arms = {"original": {"detected": False}}
            observations = read_json(archive, prefix + "observations.json")
            review_path = prefix + "reviews.json"
            reviews = read_json(archive, review_path) if review_path in members else {}
            for arm in CONDITIONS[1:]:
                summary = read_json(archive, prefix + f"{arm}.summary.json")
                statuses = [
                    reviews.get(obs["key"], obs)["status"]
                    for obs in observations
                    if obs["condition"] == arm
                ]
                if set(statuses) - (USABLE | {"ambiguous", "excluded"}):
                    raise ValueError(f"Unresolved verdict for {case}, {arm}.")
                counts = Counter(statuses)
                screened = len(summary["screened_out"])
                if len(statuses) + screened != summary["proposed"]:
                    raise ValueError(f"Inconsistent input count for {case}, {arm}.")
                seconds = sum(
                    read_json(archive, prefix + f"{arm}.{side}.json")["seconds"]
                    for side in ("candidate", "reference")
                )
                generation = (
                    read_json(archive, prefix + f"{arm}.generation.json")
                    if arm != "random" else None
                )
                usage = generation["response"]["usage"] if generation else {}
                arms[arm] = {
                    "detected": counts["confirmed_fault"] > 0,
                    "proposed": summary["proposed"],
                    "executed": len(statuses),
                    "usable": sum(counts[status] for status in USABLE),
                    "invalid": counts["excluded"],
                    "ambiguous": counts["ambiguous"],
                    "screened": screened,
                    "execution_seconds": seconds,
                    "generation_seconds": generation["seconds"] if generation else None,
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                }
            yield {**row, "label": labels[patch], "arms": arms}


def summarize(runs):
    labels = Counter(run["label"] for run in runs)
    summary = {"patches": len(runs), "labels": dict(labels), "methods": {}}
    summary["any_detected"] = sum(
        any(arm["detected"] for arm in run["arms"].values()) for run in runs
    )
    for arm in CONDITIONS:
        records = [run["arms"][arm] for run in runs]
        flags = Counter(
            run["label"] for run in runs if run["arms"][arm]["detected"]
        )
        tp, fp = flags["Incorrect"], flags["Correct"]
        result = {
            "detected": sum(flags.values()),
            "recall": [tp, labels["Incorrect"]],
            "precision": [tp, tp + fp],
            "false_rejection": [fp, labels["Correct"]],
        }
        if arm != "original":
            result.update({
                field: sum(row[field] for row in records)
                for field in (
                    "proposed", "executed", "usable", "invalid", "ambiguous",
                    "screened", "prompt_tokens", "completion_tokens",
                )
            })
            result["model_tokens"] = result["prompt_tokens"] + result["completion_tokens"]
            result["median_execution_seconds"] = statistics.median(
                row["execution_seconds"] for row in records
            )
            result["median_generation_seconds"] = (
                None if arm == "random"
                else statistics.median(row["generation_seconds"] for row in records)
            )
        summary["methods"][arm] = result
    return summary


def paired_bootstrap(runs):
    differences = defaultdict(list)
    pairs = Counter()
    for run in runs:
        blind = int(run["arms"]["blind"]["detected"])
        aware = int(run["arms"]["aware"]["detected"])
        pairs[f"{blind}{aware}"] += 1
        differences[run["bug"]].append(aware - blind)
    sizes_and_sums = [
        (len(differences[bug]), sum(differences[bug])) for bug in sorted(differences)
    ]
    rng = random.Random(42)
    draws = []
    for _ in range(10_000):
        sample = rng.choices(sizes_and_sums, k=len(sizes_and_sums))
        draws.append(sum(total for _, total in sample) / sum(n for n, _ in sample))
    draws.sort()
    # Zero-based index at each empirical percentile, as in the final analysis.
    bounds = [draws[int(p * len(draws))] * 100 for p in (0.025, 0.975)]
    return {
        "patches": len(runs),
        "bugs": len(differences),
        "counts": dict(sorted(pairs.items())),
        "difference_pp": (pairs["01"] - pairs["10"]) / len(runs) * 100,
        "interval_pp": bounds,
        "resamples": len(draws),
        "seed": 42,
    }


def coverage(run):
    if run["dataset"] == "Pilot only":
        return "Pilot only"
    added = [run["arms"][arm] for arm in CONDITIONS[1:]]
    if all(row["usable"] for row in added):
        return "All methods usable"
    if any(not row["executed"] for row in added):
        return "At least one method executed zero"
    return "Executed in all methods; zero usable in at least one"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "results" / "final")
    args = parser.parse_args()
    runs = list(load_runs(args.data))
    strata = defaultdict(list)
    for run in runs:
        strata[coverage(run)].append(run)
    results = {
        "full": summarize(runs),
        "strata": {group: summarize(rows) for group, rows in sorted(strata.items())},
        "paired": paired_bootstrap(runs),
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
