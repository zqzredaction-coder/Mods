#!/usr/bin/env python3
"""Apply Russian translations to City of Cinders.html (Twine/SugarCube).

Usage:
    python3 tools/tw_apply.py [--dry-run]

Reads translation/translations.json  ->  { "<pid>": "<decoded passage body>" }
and replaces the bodies of the corresponding <tw-passagedata> blocks in
"City of Cinders.html".

Safety: before writing, every replacement is verified against the current body:
  - link/wikilink targets ([[a->b]], [[a]]) must be identical (as multiset)
  - <<goto "x">> / <<jump "x">> targets must be identical
  - <<either(...)>> arguments must be identical
  - comparison literals (`is "x"`, `ne "x"`, ...) must be a superset of the old
  - `$variable` names must be an identical set
  - `img src` paths must be identical
  - `<<widget "name">>` definitions must be identical
  - macro names must be a superset of the old ones (translations may add
    display-only <<if>> chains, but may never remove code)
The script refuses to write anything if a check fails.

Escaping: passage bodies are stored HTML-escaped in the file
(& < > " ' -> &amp; &lt; &gt; &quot; &#39;). translations.json holds the
decoded (human-readable) form; this script re-escapes on write. Round-trip
was verified lossless for the original file.
"""
import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "City of Cinders.html"
TRANSLATIONS = ROOT / "translation" / "translations.json"

PASSAGE_RE = re.compile(
    r'<tw-passagedata pid="(\d+)" name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', re.S
)
LINK_RE = re.compile(r"\[\[([^\[\]]+)\]\]")
MACRO_RE = re.compile(r"<<\s*(/?)\s*([A-Za-z_]\w*)")
GOTO_RE = re.compile(r'<<(?:goto|jump)\s+"([^"]*)"')
EITHER_RE = re.compile(r"either\(([^)]*)\)")
CMP_RE = re.compile(r'(?:\bis\b|\bne\b|===|==|!==|!=)\s+"([^"]*)"')
SETSTR_RE = re.compile(r"<<set\s+[$@_]\w+\s+(?:to|=)\s+\"([^\"]*)\"")
VAR_RE = re.compile(r"[$@][_A-Za-z][_A-Za-z0-9]*")
IMG_RE = re.compile(r'src="([^"]*)"')
WIDGET_RE = re.compile(r'<<widget\s+"([^"]*)"')
LABEL_MACRO = re.compile(r'<<(?:link|linkreplace|button|textbox)\b')


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def link_targets(body: str) -> Counter:
    out = Counter()
    for m in LINK_RE.finditer(body):
        content = m.group(1).strip()
        if "->" in content:
            target = content.rsplit("->", 1)[1].strip()
        else:
            target = content
        out[target] += 1
    return out


def macro_names(body: str) -> Counter:
    return Counter(("/" if slash else "") + name for slash, name in MACRO_RE.findall(body))


def var_names(body: str) -> set:
    return set(VAR_RE.findall(body))


def verify(old: str, new: str, label: str) -> list:
    problems = []
    # link targets
    if link_targets(old) != link_targets(new):
        problems.append(
            f"{label}: link targets differ\n  old={dict(link_targets(old))}\n  new={dict(link_targets(new))}"
        )
    # goto targets
    if GOTO_RE.findall(old) != GOTO_RE.findall(new):
        problems.append(f"{label}: goto targets differ")
    # either() args (passage names)
    if EITHER_RE.findall(old) != EITHER_RE.findall(new):
        problems.append(f"{label}: either() args differ")
    # comparison literals: old must be contained in new (display if-chains may add)
    old_cmp, new_cmp = Counter(CMP_RE.findall(old)), Counter(CMP_RE.findall(new))
    if old_cmp - new_cmp:
        problems.append(f"{label}: comparison literals lost: {dict(old_cmp - new_cmp)}")
    # set-to-string assignments must not be lost
    old_set = Counter(SETSTR_RE.findall(old))
    new_set = Counter(SETSTR_RE.findall(new))
    if old_set - new_set:
        problems.append(f"{label}: set-assignments lost: {dict(old_set - new_set)}")
    # variables: identical sets
    if var_names(old) != var_names(new):
        problems.append(
            f"{label}: variable set changed\n  lost={var_names(old) - var_names(new)}\n  added={var_names(new) - var_names(old)}"
        )
    # img srcs
    if IMG_RE.findall(old) != IMG_RE.findall(new):
        problems.append(f"{label}: img src list changed")
    # widget definitions
    if WIDGET_RE.findall(old) != WIDGET_RE.findall(new):
        problems.append(f"{label}: widget definitions changed")
    # macro names: superset allowed
    old_mac, new_mac = macro_names(old), macro_names(new)
    if old_mac - new_mac:
        problems.append(f"{label}: macros removed: {dict(old_mac - new_mac)}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = HTML_FILE.read_text(encoding="utf-8")
    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))

    matches = list(PASSAGE_RE.finditer(data))
    by_pid = {m.group(1): m for m in matches}
    names = {m.group(1): m.group(2) for m in matches}

    problems = []
    edits = []  # (start, end, replacement)
    for pid, new_body in translations.items():
        m = by_pid.get(str(pid))
        if m is None:
            problems.append(f"pid {pid}: not found in {HTML_FILE.name}")
            continue
        old_body = m.group(3)
        if old_body == esc(new_body) or html.unescape(old_body) == new_body:
            continue
        problems += verify(html.unescape(old_body), new_body, f"pid {pid} '{names[str(pid)]}'")
        body_start = m.start(3)
        body_end = m.end(3)
        edits.append((body_start, body_end, esc(new_body), pid))

    if problems:
        print("VERIFICATION FAILED — nothing written:")
        for p in problems:
            print(" -", p)
        return 1

    if args.dry_run:
        print(f"dry-run: {len(edits)} passages would be updated")
        for _, _, _, pid in edits:
            print(f"  pid {pid} '{names[str(pid)]}'")
        return 0

    for start, end, repl, pid in sorted(edits, reverse=True):
        data = data[:start] + repl + data[end:]

    HTML_FILE.write_text(data, encoding="utf-8")

    # post-check: file still parses, passage count unchanged, bodies applied
    after = PASSAGE_RE.findall(HTML_FILE.read_text(encoding="utf-8"))
    if len(after) != len(matches):
        print(f"ERROR: passage count changed {len(matches)} -> {len(after)}")
        return 1
    after_map = {p: b for p, _, b in after}
    for pid, new_body in translations.items():
        if after_map[str(pid)] != esc(new_body):
            print(f"ERROR: pid {pid} not applied correctly")
            return 1
    print(f"OK: updated {len(edits)} passages in {HTML_FILE.name}")
    for _, _, _, pid in edits:
        print(f"  pid {pid} '{names[str(pid)]}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
