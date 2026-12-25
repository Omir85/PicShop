#!/usr/bin/env python3
"""Create a zoom-in GIF with an optional nested-image transition."""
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


def zoom_frame(image, target, output_size, progress):
    ow, oh = output_size
    x, y, w = target
    h = w / (ow / oh)
    if h > 1:
        h, w = 1.0, ow / oh / image.width * image.height
    cx, cy = x + w / 2, y + h / 2
    w, h = min(w, 1.0), min(h, 1.0)
    cx = min(max(cx, w / 2), 1 - w / 2)
    cy = min(max(cy, h / 2), 1 - h / 2)
    t = progress * progress * (3 - 2 * progress)
    scale = math.exp(math.log(1 / w) * t)
    cw, ch = image.width / scale, image.height / scale
    left = min(max(cx * image.width - cw / 2, 0), image.width - cw)
    top = min(max(cy * image.height - ch / 2, 0), image.height - ch)
    box = (int(left), int(top), max(int(left) + 1, int(left + cw)), max(int(top) + 1, int(top + ch)))
    return image.crop(box).resize(output_size, Image.Resampling.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="source photo")
    p.add_argument("--target", type=target_arg, default=(0.5, 0.5, 0.25), metavar="X,Y,W")
    p.add_argument("--inset", help="optional nested image, such as a phone-screen crop")
    p.add_argument("--output", default="zoom.gif")
    p.add_argument("--frames", type=int, default=48)
    p.add_argument("--duration", type=int, default=35, help="milliseconds per frame")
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
