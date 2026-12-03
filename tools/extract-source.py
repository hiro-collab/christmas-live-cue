#!/usr/bin/env python3
"""Extract source modules from the actual distribution without running its JavaScript."""
import argparse
import json
import re
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive', type=Path)
parser.add_argument('output', type=Path, help='New directory for the extracted module sources')
args = parser.parse_args()
with ZipFile(args.archive) as archive:
    page = archive.read('Christmas-Live-Cue/Start.html').decode('utf-8')
marker = 'window.__pack=createPack('
assets, _ = json.JSONDecoder().raw_decode(page.split(marker, 1)[1])
operator = re.search(r'<script\b[^>]*\bid=["\']consoleSource["\'][^>]*>(.*?)</script>', page, re.S)
if not operator:
    raise SystemExit('operator script not found in bundle')
assets['operator-window.js'] = operator[1]
source = {}
for name, content in assets.items():
    target = PurePosixPath(name)
    if target.is_absolute() or '..' in target.parts or ':' in name or '\\' in name or not target.name:
        raise SystemExit(f'unsafe embedded name: {name}')
    if target.suffix.lower() in {'.html', '.css', '.js', '.mjs', '.md', '.txt'}:
        source[target] = content
args.output.mkdir(parents=True)
for target, content in sorted(source.items()):
    path = args.output.joinpath(*target.parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
print(f'Extracted {len(source)} text files to {args.output}')
