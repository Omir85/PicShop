# PicShop

A lightweight Python command-line tool to create a zoom-in animation from a photo, optionally continuing into an inset image (for example, a phone visible in a reflection) and exporting a looping GIF.

## Requirements

- Python 3.9+
- Pillow (`pip install Pillow`)

## Quick start

```bash
python -m pip install Pillow
python picshop.py photo.jpg --target 0.08,0.10,0.14 --size 480x640 --output zoom.gif
```

Target is normalized `x,y,width`; `x,y` are the exact upper-left corner of the final crop, while its height is inferred from the image and output aspect ratios. Default target is centered. The final crop stays inside the source image, so a target close to the right or bottom edge may be narrowed to fit.

The zoom interpolates crop position and size evenly over time. Defaults are 96 frames at 25 ms per frame for smoother playback. You can increase `--frames` to add intermediate frames. GIF playback smoothness also depends on the viewer and output dimensions.

## Keep the GIF small

GIF size depends mainly on output pixel dimensions, number of frames, and palette size; the input JPEG's file size does not determine the output GIF size. Reduce the output dimensions and/or frame count, or use fewer colors. For example:

```bash
python picshop.py photo.jpg --target 0.08,0.10,0.14 --size 480x640 --frames 48 --colors 64 --output zoom.gif
```

Defaults are 96 colors, 96 frames per zoom leg, and the source image's dimensions. The GIF uses one shared palette and frame-difference encoding to limit file size. Lower color counts may make gradients or fine details look less smooth. Try `--size 480x640`, `--frames 48`, and `--colors 64` as a starting point, adjusting the aspect ratio to your photo.

For a nested zoom, crop the image shown on the phone screen into a separate image, then run:

```bash
python picshop.py photo.jpg --target 0.08,0.10,0.14 --inset phone-screen.jpg --size 480x640 --output zoom.gif
```

This zooms to the selected region, crossfades to the inset, and zooms through the inset. Without `--inset`, it zooms into the target and loops back to the beginning.

## Determine zoom coordinates from two photos

Make a copy of the original and cover the desired zoom area with a solid, vivid-red rectangle. Use a filled rectangle, not an outline. Keep the marked image's dimensions and orientation unchanged. The photos are inputs only and must not be placed in the repository.

Run the picker with the original first and marked copy second:

```bash
python target_picker.py original.jpg marked.jpg
```

The picker compares the two images, then finds the largest changed area that is vivid red and substantially filled/rectangular. This means existing red objects that are unchanged in the original are ignored. It prints normalized `x,y,width` values and a ready-to-copy `--target` argument. For example:

```bash
python picshop.py original.jpg --target 0.08,0.10,0.14 --output zoom.gif
```

Use a solid red mark with strong contrast from the original image. The height reported by the picker is informational; `picshop.py` calculates the actual zoom height from the output aspect ratio. Processing is local: the tool reads the image files and does not upload or store them.

## Cygwin setup

Install Python and pip for Cygwin, then:

```bash
python -m pip install Pillow
python picshop.py photo.jpg --target 0.08,0.10,0.14 --size 480x640 --output zoom.gif
```

## Options

```text
--target X,Y,W       normalized upper-left and width of zoom region
--inset PATH          optional nested image, e.g. a crop of a phone screen
--output PATH         output GIF (default zoom.gif)
--frames N            frames per zoom leg (default 96)
--duration MS         duration per frame (default 25)
--size WIDTHxHEIGHT   output size (default source dimensions)
--colors N            maximum GIF palette colors, 2-256 (default 96)
```

Only Python and Pillow are needed. Processing is local; no image is uploaded. Large photos can make large GIFs; resize the output with `--size`, use fewer frames, or lower `--colors`.
