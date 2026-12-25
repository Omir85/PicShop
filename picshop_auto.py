#!/usr/bin/env python3
"""Detect a filled red target in a marked photo and generate its zoom GIF.

Usage: python picshop_auto.py original.jpg marked.jpg [options]
"""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required. Install it with: python -m pip install Pillow")

from target_picker import find_rectangle
from picshop import main as _unused  # Keep the generator as a separate module.


def parse_size(value):
    try:
        width, height = map(int, value.lower().split("x"))
        if width < 16 or height < 16:
            raise ValueError
        return width, height
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT, at least 16x16") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", help="source photo, without the red rectangle")
    parser.add_argument("marked", help="same photo with a filled red target rectangle")
    parser.add_argument("--frames", type=int, default=48, help="frames per zoom leg (default: 48)")
    parser.add_argument("--colors", type=int, choices=range(2, 257), default=64,
                        help="GIF palette size (default: 64)")
    parser.add_argument("--size", type=parse_size,
                        help="output dimensions (default: 480x640 for portrait, 640x480 for landscape)")
    parser.add_argument("--duration", type=int, default=25, help="milliseconds per frame (default: 25)")
    parser.add_argument("--output", help="output GIF (default: <original-stem>-zoom.gif)")
    args = parser.parse_args()
    if args.frames < 2 or args.duration < 10:
        parser.error("--frames must be >= 2 and --duration >= 10")

    try:
        original = ImageOps.exif_transpose(Image.open(args.original)).convert("RGB")
        marked = ImageOps.exif_transpose(Image.open(args.marked)).convert("RGB")
        if original.size != marked.size:
            parser.error(f"Image dimensions differ: original={original.size}, marked={marked.size}; keep dimensions and orientation unchanged.")
        x0, y0, x1, y1 = find_rectangle(original, marked)
        image_width, image_height = original.size
        target = (x0 / image_width, y0 / image_height, (x1 - x0) / image_width)
        output_size = args.size or ((480, 640) if image_height >= image_width else (640, 480))
        output = args.output or f"{Path(args.original).stem}-zoom.gif"

        # Reuse the generator's public CLI rather than duplicating its GIF logic.
        from picshop import generate_gif
        generate_gif(args.original, target, output, output_size, args.frames, args.duration,
                     args.colors)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
