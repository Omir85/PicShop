#!/usr/bin/env python3
"""Find normalized zoom coordinates from an original and a marked-up copy.

Usage: python target_picker.py original.jpg marked.jpg
The marked image should contain one solid, vivid-red rectangular filled area.
Only the images are read; no image files are written or uploaded.
"""
import argparse
import sys
from collections import deque

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required. Install it with: python -m pip install Pillow")


def find_rectangle(marked):
    """Find the largest connected vivid-red filled component and return its bounds."""
    rgb = marked.convert("RGB")
    w, h = rgb.size
    pixels = rgb.load()
    mask = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            r, g, b = pixels[x, y]
            # Strong red, allowing moderate color variation from image compression.
            if r >= 150 and r >= g * 1.5 and r >= b * 1.5:
                mask[row + x] = 1

    seen = bytearray(w * h)
    best = None
    for start, active in enumerate(mask):
        if not active or seen[start]:
            continue
        queue = deque([start])
        seen[start] = 1
        x0 = x1 = start % w
        y0 = y1 = start // w
        count = 0
        while queue:
            pos = queue.popleft()
            x, y = pos % w, pos // w
            count += 1
            x0, x1 = min(x0, x), max(x1, x)
            y0, y1 = min(y0, y), max(y1, y)
            for ny in range(max(0, y - 1), min(h, y + 2)):
                for nx in range(max(0, x - 1), min(w, x + 2)):
                    nxt = ny * w + nx
                    if mask[nxt] and not seen[nxt]:
                        seen[nxt] = 1
                        queue.append(nxt)

        box_w, box_h = x1 - x0 + 1, y1 - y0 + 1
        if box_w < 8 or box_h < 8:
            continue
        fill_ratio = count / (box_w * box_h)
        aspect = min(box_w, box_h) / max(box_w, box_h)
        # A solid filled rectangle should occupy most of its bounding box;
        # reject thin outlines, scattered red pixels and excessively narrow marks.
        if fill_ratio < 0.70 or aspect < 0.025:
            continue
        candidate = (count, x0, y0, x1, y1)
        if best is None or candidate[0] > best[0]:
            best = candidate

    if best is None:
        raise ValueError(
            "No solid red rectangle found. Mark the target with a filled, vivid-red "
            "rectangle (not just an outline), and keep the marked photo unchanged in size/orientation."
        )
    _, x0, y0, x1, y1 = best
    return x0, y0, x1 + 1, y1 + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", help="source photo")
    parser.add_argument("marked", help="same photo with a solid red rectangle over the target")
    args = parser.parse_args()
    try:
        original = ImageOps.exif_transpose(Image.open(args.original))
        marked = ImageOps.exif_transpose(Image.open(args.marked))
        if original.size != marked.size:
            parser.error(f"Image dimensions differ: original={original.size}, marked={marked.size}. Keep dimensions and orientation unchanged.")
        x0, y0, x1, y1 = find_rectangle(marked)
        iw, ih = original.size
        x, y = x0 / iw, y0 / ih
        width, height = (x1 - x0) / iw, (y1 - y0) / ih
        print(f"Rectangle pixels: left={x0}, top={y0}, width={x1-x0}, height={y1-y0}")
        print(f"Normalized x,y,width: {x:.6f},{y:.6f},{width:.6f}")
        print(f"Use with picshop.py: --target {x:.6f},{y:.6f},{width:.6f}")
        print(f"Detected rectangle (x,y,width,height): {x:.6f},{y:.6f},{width:.6f},{height:.6f}")
        print("Note: picshop.py calculates target height from the output aspect ratio.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
