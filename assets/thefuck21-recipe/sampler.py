"""Generate short invocations with and without a usage diagnostic."""

import json


def sample(rng, budget):
    invocations = ("git stash oops", "hub stash oops", "git status", "hub", "git store oops", "git")
    diagnostics = ("", "usage: git stash", "fatal: unknown command",
                   "trace: alias expansion: store => 'stash'\nusage: git stash")
    pairs = [(command, error) for command in invocations for error in diagnostics
             if command != "git" or "usage:" not in error]
    return [json.dumps(pair) for pair in rng.sample(pairs, budget)]
