#!/usr/bin/env python3
"""Render a whiteboard-doodle SVG to PNG.

Installs the bundled Patrick Hand font on first run so the hand-lettered
text renders correctly, then converts with cairosvg.

Usage:
    python render.py input.svg [output.png] [--width 1920] [--height 1080]
"""
import argparse
import os
import shutil
import subprocess
import sys

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
FONT_SRC = os.path.join(ASSETS, "PatrickHand.ttf")


def ensure_font():
    fonts_dir = os.path.expanduser("~/.fonts")
    dest = os.path.join(fonts_dir, "PatrickHand.ttf")
    if not os.path.exists(dest):
        os.makedirs(fonts_dir, exist_ok=True)
        shutil.copy(FONT_SRC, dest)
        subprocess.run(["fc-cache", "-f"], capture_output=True)
        print("Installed Patrick Hand font.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("svg")
    p.add_argument("png", nargs="?", default=None)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--height", type=int, default=1080)
    args = p.parse_args()

    out = args.png or os.path.splitext(args.svg)[0] + ".png"
    ensure_font()

    try:
        import cairosvg
    except ImportError:
        sys.exit("cairosvg missing — run: pip install cairosvg --break-system-packages")

    cairosvg.svg2png(
        url=args.svg, write_to=out,
        output_width=args.width, output_height=args.height,
    )
    print(f"Rendered {out} ({args.width}x{args.height})")


if __name__ == "__main__":
    main()
