#!/usr/bin/env python3
"""Dump all passages of City of Cinders.html to translation/_passages.json.

The dump is decoded (human readable) and meant for translation reference only;
it is regenerated from the HTML and should not be committed (see .gitignore).

Usage: python3 tools/tw_extract.py
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "City of Cinders.html"
OUT = ROOT / "translation" / "_passages.json"

PASSAGE_RE = re.compile(
    r'<tw-passagedata pid="(\d+)" name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', re.S
)


def main() -> int:
    data = HTML_FILE.read_text(encoding="utf-8")
    out = {}
    for pid, name, body in PASSAGE_RE.findall(data):
        out[pid] = {"name": name, "body": html.unescape(body)}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"dumped {len(out)} passages to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
