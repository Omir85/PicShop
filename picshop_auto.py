#!/usr/bin/env python3
"""Detect a filled red target and generate a zoom GIF.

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
from picshop import size_arg, zoom_frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", help="source photo, without the red rectangle")
    parser.add_argument("marked", help="same photo with a filled vivid-red target rectangle")
    parser.add_argument("--frames", type=int, default=48, help="frames per zoom leg (default: 48)")
    parser.add_argument("--colors", type=int, choices=range(2, 257), default=64,
                        help="GIF palette size (default: 64)")
    parser.add_argument("--size", type=size_arg, metavar="WIDTHxHEIGHT",
                        help="output dimensions (default: 480x640 portrait, 640x480 landscape)")
    parser.add_argument("--duration", type=int, default=25, help="milliseconds per frame (default: 25)")
    parser.add_argument("--output", help="output GIF (default: <original-stem>-zoom.gif)")
    args = parser.parse_args()
    if args.frames < 2:
        parser.error("--frames must be at least 2")
    if args.duration < 10:
        parser.error("--duration must be at least 10")

    try:
        with Image.open(args.original) as image:
            original = ImageOps.exif_transpose(image).convert("RGB")
        with Image.open(args.marked) as image:
            marked = ImageOps.exif_transpose(image).convert("RGB")
        if original.size != marked.size:
            raise ValueError(
                f"Image dimensions differ: original={original.size}, marked={marked.size}; "
                "the images must have identical dimensions and orientation."
            )
        x0, y0, x1, y1 = find_rectangle(original, marked)
        iw, ih = original.size
        target = (x0 / iw, y0 / ih, (x1 - x0) / iw)
        output_size = args.size or ((480, 640) if ih >= iw else (640, 480))
        output = args.output or f"{Path(args.original).stem}-zoom.gif"

        frames = [zoom_frame(original, target, output_size, i / (args.frames - 1))
                  for i in range(args.frames)]
        palette = frames[0].quantize(colors=args.colors, method=Image.Quantize.MEDIANCUT,
                                    dither=Image.Dither.NONE)
        indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        indexed[0].save(output, save_all=True, append_images=indexed[1:], duration=args.duration,
                        loop=0, optimize=True, disposal=1)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    print(f"Detected target: {target[0]:.6f},{target[1]:.6f},{target[2]:.6f}")
    print(f"Created {output}: {len(frames)} frames, {output_size[0]}x{output_size[1]}, up to {args.colors} colors")


if __name__ == "__main__":
    main()
