#!/usr/bin/env python3
"""Check a repository's architecture diagrams against the marker convention.

Usage: check_docs.py [repo_root]

Convention: the nearest non-blank line before every ```mermaid fence is a
Markdown heading or a bold line containing the word Current or Target (not
both). A Target marker also contains an issue reference: #123 or a URL with
/issues/<n>. The repository must have a mermaid block in README.md or
docs/architecture/README.md.

Exit 0 when all checks pass, 1 otherwise. Stdlib only, no network.
"""
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", "vendor", "third_party", "dist", "build",
             ".venv", "venv", "site-packages", "__pycache__"}
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([^`\s]*)")
HEADING = re.compile(r"^ {0,3}#{1,6}\s")
BOLD = re.compile(r"^ {0,3}(\*\*|__)")
CURRENT = re.compile(r"\bCurrent\b")
TARGET = re.compile(r"\bTarget\b")
ISSUE = re.compile(r"(?<![\w&])#\d+\b|/issues/\d+")


def markdown_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.lower().endswith((".md", ".markdown")):
                yield os.path.join(dirpath, name)


def mermaid_blocks(path):
    """Return (line_number, preceding_marker_line_or_None) per mermaid fence."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    blocks, open_fence = [], None
    for i, line in enumerate(lines):
        m = FENCE.match(line)
        if open_fence:
            if m and m.group(1)[0] == open_fence[0] and len(m.group(1)) >= len(open_fence) and not m.group(2):
                open_fence = None
            continue
        if not m:
            continue
        open_fence = m.group(1)
        if m.group(2).lower() == "mermaid":
            j = i - 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            blocks.append((i + 1, lines[j] if j >= 0 else None))
    return blocks


def problems_for(marker):
    if marker is None or not (HEADING.match(marker) or BOLD.match(marker)):
        return "mermaid block has no heading or bold marker line (Current or Target) directly before it"
    cur, tgt = bool(CURRENT.search(marker)), bool(TARGET.search(marker))
    if cur and tgt:
        return "marker says both Current and Target"
    if not cur and not tgt:
        return "marker line contains neither Current nor Target"
    if tgt and not ISSUE.search(marker):
        return "Target marker has no issue reference (#123 or an issues URL)"
    return None


def main(argv):
    root = argv[1] if len(argv) > 1 else "."
    errors, total, in_required = [], 0, False
    required = {os.path.normpath(os.path.join(root, p))
                for p in ("README.md", os.path.join("docs", "architecture", "README.md"))}
    for path in markdown_files(root):
        blocks = mermaid_blocks(path)
        rel = os.path.relpath(path, root)
        if blocks and os.path.normpath(path) in required:
            in_required = True
        for line_no, marker in blocks:
            total += 1
            msg = problems_for(marker)
            if msg:
                errors.append(f"{rel}:{line_no}: {msg}")
    if not in_required:
        errors.append("no mermaid block in README.md or docs/architecture/README.md")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"ok: {total} mermaid block(s) marked correctly")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
