"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'periods': ['2020-01', '2020-03', '2020-02'], 'freq': 'M'}, {'periods': ['2022Q1', '2022Q2'], 'freq': 'Q'}, {'periods': ['2020-04'], 'freq': 'M'}, {'periods': ['2023-01', '2023-01'], 'freq': 'M'}, {'periods': ['2021-01', '2021-02', '2021-03'], 'freq': 'M'}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
