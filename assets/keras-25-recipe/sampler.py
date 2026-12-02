"""Sample from valid input variations for this recipe."""
import json

INPUTS = [{'rgb': [12, 100, 240], 'dtype': 'int32', 'mode': 'tf', 'format': 'channels_first'}, {'rgb': [0, 255, 128], 'dtype': 'int32', 'mode': 'caffe', 'format': 'channels_last'}, {'rgb': [255, 255, 255], 'dtype': 'int32', 'mode': 'torch', 'format': 'channels_last'}, {'rgb': [40, 50, 60], 'dtype': 'float32', 'mode': 'tf', 'format': 'channels_last'}, {'rgb': [1, 2, 3], 'dtype': 'int32', 'mode': 'torch', 'format': 'channels_first'}]

def sample(rng, budget):
    return [json.dumps(item) for item in rng.sample(INPUTS, min(len(INPUTS), budget))]
