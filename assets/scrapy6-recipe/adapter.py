"""Observe RGB output from Scrapy's in-memory image conversion."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path.cwd()))
from PIL import Image
from scrapy.pipelines.images import ImagesPipeline


def dimensions(value):
    if not isinstance(value, list) or len(value) != 2 or any(
        type(item) is not int or not 1 <= item <= 16 for item in value
    ):
        raise ValueError("dimensions must be two integers between 1 and 16")
    return tuple(value)


def evaluate(value):
    try:
        payload = json.loads(value)
        if not isinstance(payload, dict) or set(payload) - {"mode", "color", "size", "thumbnail"}:
            raise ValueError("expected mode, color, size, and optional thumbnail")
        mode = payload.get("mode")
        channels = {"RGB": 3, "RGBA": 4, "P": 4}
        color = payload.get("color")
        if mode not in channels or not isinstance(color, list) or len(color) != channels[mode] or any(
            type(item) is not int or not 0 <= item <= 255 for item in color
        ):
            raise ValueError("invalid mode or pixel color")
        size = dimensions(payload.get("size"))
        thumbnail = dimensions(payload["thumbnail"]) if "thumbnail" in payload else None
    except (TypeError, ValueError) as error:
        return {"stage": "input validation", "status": "raised", "exception": type(error).__name__, "message": str(error)}

    try:
        buffer = BytesIO()
        Image.new("RGBA" if mode == "P" else mode, size, tuple(color)).save(buffer, "PNG")
        buffer.seek(0)
        with Image.open(buffer) as source, TemporaryDirectory() as storage:
            input_image = source.convert("P") if mode == "P" else source
            output, jpeg = ImagesPipeline(storage).convert_image(input_image, thumbnail)
            with Image.open(jpeg) as encoded:
                outcome = {"mode": output.mode, "size": output.size,
                           "pixels": list(output.getdata()), "encoded_format": encoded.format}
        return {"stage": "convert image", "status": "returned", "value": outcome}
    except Exception as error:
        return {"stage": "convert image", "status": "raised", "exception": type(error).__name__, "message": str(error)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    inputs = json.loads(parser.parse_args().inputs.read_text())
    print(json.dumps({"rows": [{"input": value, **evaluate(value)} for value in inputs]}))
