"""Manual regression check for Scrapy 29 Maniple response_23.

Run from one Scrapy checkout inside the Python 3.8 Docker container:
python /pilot/check_https_host.py
"""

import os
import sys


sys.path.insert(0, os.getcwd())

from scrapy.http import Request
from scrapy.utils.request import request_httprepr


url = "https://example.com/path"
actual = request_httprepr(Request(url))
expected_header = b"Host: example.com\r\n"
print("checkout:", os.getcwd())
print("url:", url)
print("actual:", repr(actual))
assert expected_header in actual, "HTTPS request representation is missing the Host header"
print("PASS: HTTPS Host header present")
