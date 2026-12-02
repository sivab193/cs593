"""Create the Python 3.7.3 interpreter required by the historical Keras test."""

import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen

target = Path(sys.argv[1])
if sys.platform != "linux" or os.uname().machine != "x86_64":
    raise RuntimeError("This Keras recipe requires a Linux x86-64 runtime.")
url = "https://micro.mamba.pm/api/micromamba/linux-64/2.3.2"
with TemporaryDirectory() as scratch:
    scratch = Path(scratch)
    with urlopen(url, timeout=45) as response:
        archive_path = scratch / "micromamba.tar.bz2"
        archive_path.write_bytes(response.read())
    tool = scratch / "micromamba"
    with tarfile.open(archive_path) as archive:
        tool.write_bytes(archive.extractfile("bin/micromamba").read())
    tool.chmod(0o700)
    subprocess.run([tool, "create", "--yes", "--no-rc", "--override-channels",
                    "-r", scratch / "mamba", "-c", "conda-forge",
                    "-p", target, "python=3.7.3"], check=True)
    version = subprocess.check_output([target / "bin/python", "--version"], text=True).strip()
    if version != "Python 3.7.3":
        raise RuntimeError(f"Unexpected interpreter: {version}")
