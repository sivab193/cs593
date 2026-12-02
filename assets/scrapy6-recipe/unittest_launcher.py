"""Run the historical image test with its original skip=False semantics."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path.cwd()))
from tests.test_pipeline_images import ImagesPipelineTestCase

# Modern Trial treats any skip value other than None as a skip reason.
# Keep actual skip reasons, such as missing JPEG support, intact.
if ImagesPipelineTestCase.skip is False:
    ImagesPipelineTestCase.skip = None

unittest.main(module=None, argv=[sys.argv[0], "-v", sys.argv[1]])
