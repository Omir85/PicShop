#!/usr/bin/env python3
"""Create a smooth, corner-anchored looping zoom with an optional inset."""
import argparse
import math
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required. Install it with: python -m pip install Pillow")


def target_arg(value):
    try:
        x, y, w = map(float, value.split(","))
        if not all(math.isfinite(v) for v in (x, y, w)) or not (0 < w <= 1):
            raise ValueError
        return x, y, w
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected X,Y,W, e.g. 0.08,0.10,0.14") from exc


def size_arg(value):
    try:
        w, h = map(int, value.lower().split("x"))
        if w < 16 or h < 16:
            raise ValueError
        return w, h
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT, at least 16x16") from exc


def target_crop(image, target, output_size):
    """Return a target-aspect crop whose top-left is exactly the marked point."""
    out_w, out_h = output_size
    x, y, width = target
    width = min(width, 1.0 - x, (1.0 - y) * out_h / out_w * image.width / image.height)
    height = width * out_w / out_h * image.height / image.width
    if width <= 0 or height <= 0:
        raise ValueError("The target's top-left coordinate must be inside the image")
    return x * image.width, y * image.height, width * image.width, height * image.height


def zoom_frame(image, target, output_size, progress):
    """Interpolate crop linearly for constant-speed movement and scale."""
    iw, ih = image.size
    out_w, out_h = output_size
    fx, fy, fw, fh = target_crop(image, target, output_size)
    t = min(1.0, max(0.0, progress))
    # Linear interpolation keeps crop position and dimensions changing at a
    # constant rate from the first frame to the last.
    cw, ch = iw + (fw - iw) * t, ih + (fh - ih) * t
    left, top = fx * t, fy * t
    crop = image.crop((left, top, left + cw, top + ch))
    return crop.resize(output_size, Image.Resampling.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="source photo")
    p.add_argument("--target", type=target_arg, default=(0.5, 0.5, 0.25), metavar="X,Y,W")
    p.add_argument("--inset", help="optional nested image, such as a phone-screen crop")
    p.add_argument("--output", default="zoom.gif")
    p.add_argument("--frames", type=int, default=96, help="frames per zoom leg (default 96)")
    p.add_argument("--duration", type=int, default=25, help="milliseconds per frame (default 25)")
    p.add_argument("--size", type=size_arg, help="output dimensions, e.g. 480x640")
    p.add_argument("--colors", type=int, choices=range(2, 257), default=96,
                   help="GIF palette size (default 96; fewer colors make smaller files)")
    a = p.parse_args()
    if a.frames < 2 or a.duration < 10:
        p.error("--frames must be >= 2 and --duration >= 10")
    if not (0 <= a.target[0] < 1 and 0 <= a.target[1] < 1):
        p.error("target x and y must be in [0,1)")
    try:
        src = ImageOps.exif_transpose(Image.open(a.input)).convert("RGB")
        out_size = a.size or src.size
        frames = [zoom_frame(src, a.target, out_size, i / (a.frames - 1)) for i in range(a.frames)]
        if a.inset:
            inset = ImageOps.exif_transpose(Image.open(a.inset)).convert("RGB")
            inset = ImageOps.fit(inset, out_size, method=Image.Resampling.LANCZOS)
            boundary = frames[-1]
            fade = max(3, a.frames // 12)
            frames.extend(Image.blend(boundary, inset, i / fade) for i in range(1, fade + 1))
            frames.extend(zoom_frame(inset, (0.5, 0.5, 0.22), out_size, i / (a.frames - 1)) for i in range(1, a.frames))
            frames.extend(Image.blend(boundary, inset, i / fade) for i in range(fade - 1, -1, -1))
        # A shared, compact palette avoids a separate color table for every frame.
        palette = frames[0].quantize(colors=a.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        indexed[0].save(a.output, save_all=True, append_images=indexed[1:], duration=a.duration,
                        loop=0, optimize=True, disposal=1)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(f"Created {a.output}: {len(frames)} frames, {out_size[0]}x{out_size[1]}, up to {a.colors} colors")


if __name__ == "__main__":
    main()
