"""Run generated URLs through the real Scrapy Request and request_httprepr.

Run from one Scrapy checkout inside the Python 3.8 Docker container:
python /pilot/validate_real_scrapy_urls.py --inputs /pilot/blind_urls.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    urls = json.loads(args.inputs.read_text())
    if not isinstance(urls, list) or not all(isinstance(url, str) for url in urls):
        parser.error("--inputs must be a JSON array of URL strings")

    # Loading a script from /pilot should not make Python import a different
    # installed Scrapy version instead of the selected checkout in cwd.
    sys.path.insert(0, os.getcwd())
    from scrapy.http import Request
    from scrapy.utils import request as request_module
    from scrapy.utils.httpobj import urlparse_cached

    rows = []
    for url in urls:
        try:
            request = Request(url)
        except Exception as exc:
            rows.append({"input": url, "stage": "Request construction", "status": "raised", "exception": type(exc).__name__, "message": str(exc)})
            continue
        details = {"normalized_url": request.url, "parsed_hostname": urlparse_cached(request).hostname}
        try:
            result = request_module.request_httprepr(request)
            rows.append({"input": url, **details, "stage": "request_httprepr", "status": "returned", "value": result.decode("utf-8", errors="replace")})
        except Exception as exc:
            rows.append({"input": url, **details, "stage": "request_httprepr", "status": "raised", "exception": type(exc).__name__, "message": str(exc)})

    json.dump({"checkout": os.getcwd(), "source_file": request_module.__file__, "python": sys.version.split()[0], "rows": rows}, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
