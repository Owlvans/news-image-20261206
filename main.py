#!/usr/bin/env python3
"""news-image-20261206 — 'The World in One Day: Sunday 6 December 2026'.

Entry point for the make.fun bounty. The entry image is pre-rendered by
render.py (PIL) and stored as entry.png; this script copies it byte-for-byte
to the output directory the grader provides, so the submitted image is
exactly the one that was verified.

Stdlib only. No network, no randomness, no timestamps: running it twice
produces byte-identical outputs.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print("entry.png missing — run render.py first", file=sys.stderr)
        return 1
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"copied {src} -> {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
