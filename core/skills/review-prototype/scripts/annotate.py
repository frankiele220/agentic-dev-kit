#!/usr/bin/env python3
"""
annotate.py — Draw red boxes and numbered badges on screenshots.

Usage:
    python annotate.py \
        --input screenshots/02-onboarding.png \
        --output screenshots-annotated/02-onboarding.png \
        --bbox 420,680,140,40 --label 3

Multiple annotations on one image:
    python annotate.py \
        --input screenshots/05-list.png \
        --output screenshots-annotated/05-list.png \
        --bbox 100,80,200,40 --label 1 \
        --bbox 800,80,160,40 --label 2

The bbox format is `x,y,width,height` in pixels, top-left origin.

If Pillow isn't installed, this script auto-installs it on first run.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def ensure_pillow():
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow not found. Installing...", file=sys.stderr)
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--break-system-packages", "--quiet", "Pillow"]
        )


ensure_pillow()
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


# Visual constants — calibrated for typical 1280px-wide screenshots.
BOX_COLOR = (220, 38, 38, 255)         # tailwind red-600
BOX_WIDTH = 4
BADGE_COLOR = (220, 38, 38, 255)
BADGE_TEXT_COLOR = (255, 255, 255, 255)
BADGE_RADIUS = 18                       # circle radius in px
BADGE_FONT_SIZE = 22


def load_font(size: int) -> ImageFont.FreeTypeFont:
    """Try a few common fonts; fall back to Pillow's default."""
    candidates = [
        # macOS
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        # Windows
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def parse_bbox(s: str) -> tuple[int, int, int, int]:
    parts = [int(p.strip()) for p in s.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError(f"bbox must be x,y,width,height — got {s!r}")
    return tuple(parts)  # type: ignore[return-value]


def draw_annotation(
    draw: ImageDraw.ImageDraw,
    bbox: tuple[int, int, int, int],
    label: str,
    font: ImageFont.FreeTypeFont,
) -> None:
    x, y, w, h = bbox

    # 1. Red rectangle around the element.
    draw.rectangle(
        [x, y, x + w, y + h],
        outline=BOX_COLOR,
        width=BOX_WIDTH,
    )

    # 2. Numbered badge — circle placed at top-right of the box, slightly outside.
    bx = x + w - BADGE_RADIUS
    by = y - BADGE_RADIUS
    draw.ellipse(
        [bx - BADGE_RADIUS, by - BADGE_RADIUS, bx + BADGE_RADIUS, by + BADGE_RADIUS],
        fill=BADGE_COLOR,
        outline=(255, 255, 255, 255),
        width=2,
    )

    # 3. Label text centered in the badge.
    # Use textbbox to measure for accurate centering across Pillow versions.
    try:
        l, t, r, b = draw.textbbox((0, 0), label, font=font)
        tw, th = r - l, b - t
    except AttributeError:
        # Older Pillow
        tw, th = draw.textsize(label, font=font)
    draw.text(
        (bx - tw / 2, by - th / 2 - 2),  # -2 for visual centering
        label,
        fill=BADGE_TEXT_COLOR,
        font=font,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True, help="Path to source screenshot")
    parser.add_argument("--output", required=True, help="Path to write annotated screenshot")
    parser.add_argument(
        "--bbox",
        action="append",
        required=True,
        type=parse_bbox,
        help="Bounding box as x,y,width,height (in pixels). Repeat for multiple boxes.",
    )
    parser.add_argument(
        "--label",
        action="append",
        required=True,
        help="Label for the corresponding --bbox (e.g., 1, 2, 3). Must match --bbox count.",
    )
    args = parser.parse_args()

    if len(args.bbox) != len(args.label):
        print(
            f"Error: --bbox count ({len(args.bbox)}) must match --label count ({len(args.label)}).",
            file=sys.stderr,
        )
        return 2

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 2

    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(input_path).convert("RGBA")
    # Draw on an overlay so we don't permanently modify pixels until composite.
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = load_font(BADGE_FONT_SIZE)

    for bbox, label in zip(args.bbox, args.label):
        draw_annotation(draw, bbox, str(label), font)

    composited = Image.alpha_composite(img, overlay).convert("RGB")
    composited.save(output_path, format="PNG", optimize=True)
    print(f"Annotated screenshot written to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
