"""Stage only the existing public web app from the tested distribution ZIP."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("archive", type=Path)
parser.add_argument("destination", type=Path)
args = parser.parse_args()

files = {
    "Start.html": "index.html",
    "VERSION.txt": "VERSION.txt",
    "LeafLighting.js": "LeafLighting.js",
    "LICENSE": "LICENSE",
    "RIGHTS.md": "RIGHTS.md",
    "Three-MIT.txt": "Three-MIT.txt",
    "notices/Earcut-ISC.txt": "notices/Earcut-ISC.txt",
    "notices/Hiro-MIT.txt": "notices/Hiro-MIT.txt",
}
with ZipFile(args.archive) as bundle:
    if len(bundle.namelist()) != len(set(bundle.namelist())):
        raise ValueError("Duplicate paths in the distribution ZIP")
    bad = bundle.testzip()
    if bad is not None:
        raise ValueError(f"Damaged ZIP entry: {bad}")
    html = bundle.read("Christmas-Live-Cue/Start.html")
    versions = re.findall(rb'<meta name="christmas-live-cue-version" content="([0-9]+\.[0-9]+\.[0-9]+)">', html)
    sidecar = bundle.read("Christmas-Live-Cue/VERSION.txt").strip()
    if versions != [sidecar]:
        raise ValueError("ZIP version must match the version in Start.html")
    for source, destination in files.items():
        target = args.destination / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(bundle.read(f"Christmas-Live-Cue/{source}"))
