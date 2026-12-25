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
    """Return the final crop, preserving target's top-left as the crop's top-left."""
    out_w, out_h = output_size
    x, y, width = target
    height = width * out_w / out_h * image.height / image.width
    # Fit the requested aspect ratio entirely within the source image; do not
    # recenter the selection, since that would move its marked upper-left corner.
    width = min(width, 1 - x, (1 - y) * out_h / out_w * image.width / image.height)
    height = width * out_w / out_h * image.height / image.width
    if width <= 0 or height <= 0:
        raise ValueError("The target's top-left coordinate must be inside the image")
    left, top = x * image.width, y * image.height
    right, bottom = left + width * image.width, top + height * image.height
    return (left, top, right, bottom)


def zoom_frame(image, target, output_size, progress):
    """Pan/zoom with the crop's upper-left moving linearly toward the target."""
    iw, ih = image.size
    out_w, out_h = output_size
    final_left, final_top, final_right, final_bottom = target_crop(image, target, output_size)
    final_w, final_h = final_right - final_left, final_bottom - final_top
    # Linear in remaining distance: each frame advances the same fraction of
    # the remaining top-left displacement, while scale interpolates smoothly.
    t = min(1.0, max(0.0, progress))
    crop_w = iw + (final_w - iw) * t
    crop_h = ih + (final_h - ih) * t
    left = final_left * t
    top = final_top * t
    # Pillow permits out-of-bounds crops (black padding); clamp only against
    # floating point edge noise, not to recenter the requested target.
    right = min(iw, max(left + 1, left + crop_w))
    bottom = min(ih, max(top + 1, top + crop_h))
    box = (int(round(left)), int(round(top)), int(round(right)), int(round(bottom)))
    box = (max(0, min(box[0], iw - 1)), max(0, min(box[1], ih - 1)),
           max(1, min(box[2], iw)), max(1, min(box[3], ih)))
    return image.crop(box).resize(output_size, Image.Resampling.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="source photo")
    p.add_argument("--target", type=target_arg, default=(0.5, 0.5, 0.25), metavar="X,Y,W")
    p.add_argument("--inset", help="optional nested image, such as a phone-screen crop")
    p.add_argument("--output", default="zoom.gif")
    p.add_argument("--frames", type=int, default=96, help="frames per zoom leg (default 96)")
    p.add_argument("--duration", type=int, default=25, help="milliseconds per frame (default 25)")
    p.add_argument("--size", type=size_arg, help="output dimensions, e.g. 480x640")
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
        palette = frames[0].convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
        indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        indexed[0].save(a.output, save_all=True, append_images=indexed[1:], duration=a.duration,
                        loop=0, optimize=True, disposal=2)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(f"Created {a.output}: {len(frames)} frames, {out_size[0]}x{out_size[1]}")


if __name__ == "__main__":
    main()
