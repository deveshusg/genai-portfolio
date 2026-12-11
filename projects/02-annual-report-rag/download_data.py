"""Put the AWL Agri Business FY2024-25 annual report where the notebook expects it.

The 22 MB PDF is not committed. Get it one of two ways:

    python download_data.py --url <link to the PDF>
    python download_data.py --from "path/to/AWL Limited Annual Report for FY2024-25.pdf"

The file is checked against the SHA-256 of the copy used for the results in the README.
"""

import argparse
import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "data" / "awl_annual_report_fy2024_25.pdf"
EXPECTED_SHA256 = "00012d939f54595a6bf51b4161960e5211d0f212c21313cf9615d33af4083cc6"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url")
    source.add_argument("--from", dest="local")
    args = parser.parse_args()

    TARGET.parent.mkdir(exist_ok=True)
    if args.url:
        request = urllib.request.Request(args.url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as response, open(TARGET, "wb") as out:
            shutil.copyfileobj(response, out)
    else:
        shutil.copyfile(args.local, TARGET)

    actual = sha256(TARGET)
    if actual != EXPECTED_SHA256:
        print(
            "Warning: this file differs from the one used for the published results "
            f"(sha256 {actual}). The evaluation numbers may differ.",
            file=sys.stderr,
        )
    print(f"Saved {TARGET} ({TARGET.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
