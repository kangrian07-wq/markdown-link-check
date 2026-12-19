#!/usr/bin/env python3
"""Find broken relative links and images in Markdown files, offline.

External URLs are skipped (no network, no flaky CI); relative targets are
resolved against the file that references them, anchors and titles handled,
code blocks and inline code ignored. Exit code 1 when anything is broken,
so it drops straight into CI. Standard library only.
"""
import argparse, os, re, sys
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "#", "data:", "ftp://")

def extract_links(text):
    """Yield (line_number, target) for links outside code."""
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = re.sub(r"`[^`]*`", "", line)  # inline code
        for m in LINK.finditer(line):
            yield lineno, m.group(1)

def check_file(path):
    broken = []
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    for lineno, target in extract_links(text):
        if target.startswith(SKIP_PREFIXES):
            continue
        clean = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not clean:
            continue
        resolved = (Path(path).parent / clean)
        if not resolved.exists():
            broken.append((str(path), lineno, target))
    return broken

def collect(paths):
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files += sorted(p.rglob("*.md"))
        elif p.suffix == ".md":
            files.append(p)
    return files

def main(argv=None):
    ap = argparse.ArgumentParser(description="Check relative Markdown links offline.")
    ap.add_argument("paths", nargs="+", help="Markdown files or folders to scan")
    a = ap.parse_args(argv)
    files = collect(a.paths)
    broken = [b for f in files for b in check_file(f)]
    for path, lineno, target in broken:
        print(f"{path}:{lineno}: broken link -> {target}")
    print(f"checked {len(files)} files, {len(broken)} broken links", file=sys.stderr)
    return 1 if broken else 0

if __name__ == "__main__":
    raise SystemExit(main())
