#!/usr/bin/env python3
"""news-image-20261125 entry point (b102 NUMBERS variant).

Stdlib only: the grader image has no third-party packages, so this file
imports nothing but os and shutil. The front page itself is rendered at
build time by gen.py (PIL) into entry.png; this script only copies that
file to the grader's output directory. No image is generated here, so the
entry works even where Pillow is absent.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    print("copied entry.png to", dst, "(%d bytes)" % size)


if __name__ == "__main__":
    main()
