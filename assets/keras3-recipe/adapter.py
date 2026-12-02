"""Observe functional-model cloning for layers with and without mask support.

The input selects a small deterministic functional model to build and clone with
`keras.models.clone_model`. The `swap` scenario reproduces GH keras-3: a custom
multi-input/multi-output layer that does not support masking. The buggy
`_clone_functional_model` unconditionally calls `layer.compute_mask(...)` on that
layer and raises, while the candidate and developer-fixed versions guard or skip
the mask computation and return a cloned model. The adapter reports whether the
clone succeeded and the output shapes, so the behavior is comparable across the
buggy, candidate, and developer-fixed checkouts.
"""
import argparse
import contextlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "tensorflow")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
sys.path.insert(0, str(Path.cwd()))

_SCENARIOS = {"swap", "single", "identity_multi"}


def _build(scenario, keras):
    layers = keras.layers
    input_layer = keras.Input(shape=(4,))
    if scenario == "single":
        out = layers.Dense(3, kernel_initializer="ones", use_bias=False)(input_layer)
        return keras.Model(inputs=[input_layer], outputs=[out])

    # Layer with single input and two outputs, no masking support.
    split = layers.Lambda(lambda x: [x + 1, x],
                          lambda shapes: [shapes, shapes])
    x_a, x_b = split(input_layer)

    if scenario == "identity_multi":
        return keras.Model(inputs=[input_layer], outputs=[x_a, x_b])

    # scenario == "swap": custom multi-input/multi-output layer without masking.
    class SwapLayer(keras.layers.Layer):
        def call(self, inputs, **kwargs):
            return [inputs[1], inputs[0]]

        def compute_output_shape(self, input_shape):
            return [input_shape[1], input_shape[0]]

    x_a, x_b = SwapLayer()([x_a, x_b])
    return keras.Model(inputs=[input_layer], outputs=[x_a, x_b])


@contextlib.contextmanager
def _quiet():
    """Silence every library write to stdout and stderr.

    The runner merges the adapter's stderr into its stdout and parses the whole
    stream as JSON, while keras prints an import banner and TensorFlow emits
    native log lines from C++. Both file descriptors are pointed at
    ``os.devnull`` for the computation; the caller writes the JSON result on
    the saved copy of the original stdout that this yields.
    """
    sys.stdout.flush()
    sys.stderr.flush()
    saved_out, saved_err = os.dup(1), os.dup(2)
    sink = os.open(os.devnull, os.O_WRONLY)
    with open(os.devnull, "w") as text_sink:
        try:
            os.dup2(sink, 1)
            os.dup2(sink, 2)
            with contextlib.redirect_stdout(text_sink), contextlib.redirect_stderr(text_sink):
                yield saved_out
        finally:
            # Push any Python-buffered chatter into the sink before the real
            # descriptors come back, so only the JSON reaches the runner.
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved_out, 1)
            os.dup2(saved_err, 2)
            os.close(sink)
            os.close(saved_out)
            os.close(saved_err)


def evaluate_input(value, keras, K):
    if not isinstance(value, str) or value not in _SCENARIOS:
        return {"stage": "input validation", "status": "raised",
                "exception": "ValueError",
                "message": "expected one of the supported model scenarios"}
    try:
        K.clear_session()
        model = _build(value, keras)
        cloned = keras.models.clone_model(model)
        shapes = [list(map(lambda d: None if d is None else int(d), out.shape.as_list()))
                  for out in cloned.outputs]
        return {"stage": "clone_model", "status": "returned",
                "value": {"num_outputs": len(cloned.outputs), "output_shapes": shapes}}
    except Exception as error:  # noqa: BLE001 - record every failure mode
        return {"stage": "clone_model", "status": "raised",
                "exception": type(error).__name__, "message": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    inputs = json.loads(args.inputs.read_text())
    with _quiet() as out:
        try:
            import keras
            import keras.backend as K
        except Exception as error:  # noqa: BLE001
            import_error = {"stage": "import", "status": "raised",
                            "exception": type(error).__name__, "message": str(error)}
            rows = [{"input": value, **import_error} for value in inputs]
        else:
            rows = [{"input": value, **evaluate_input(value, keras, K)} for value in inputs]
        # Written on the saved descriptor: the live stdout is still silenced.
        os.write(out, json.dumps({"rows": rows}).encode() + b"\n")


if __name__ == "__main__":
    main()
