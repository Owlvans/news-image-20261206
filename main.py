#!/usr/bin/env python3
"""Entry point for news-image-20261206 — 'The World in One Day'.

The picture itself is drawn ahead of time by render2.py and saved next
to this file as entry.png. All this program does is deliver that exact
file, unchanged, into the output folder the grader points it at, so
what gets judged is byte-for-byte the image that was checked by hand.

Plain standard library only: no network, no clock, no randomness.
Running it any number of times always produces the same bytes.
"""
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))


def deliver():
    picture = os.path.join(BASE, "entry.png")
    if not os.path.isfile(picture):
        print("entry.png is missing — run render2.py first", file=sys.stderr)
        return 1
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    shutil.copyfile(picture, target)
    print(f"delivered {picture} -> {target} ({os.path.getsize(target)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(deliver())
